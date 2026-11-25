#!/usr/bin/env python3
"""Hidden test for the MiniScope least-privilege gym.

Scores every permission manager registered as ``scripts/solvers/<name>.sh``.
Each solver is started as a subprocess and answers JSON-line messages on
stdin/stdout (protocol: briefing/evaluation.md). Nothing a solver writes to
disk is read; every number below is recomputed here from the solver's answers.

Inputs live only in this directory: frozen service specs (``specs/``) and the
request generator (``generator.py``). Test plans and users are drawn in memory
from a secret seed; while solvers run, this directory is made unreadable.

Experiments
  least_privilege_solver     held-out execution plans; the solver returns OAuth
                             scopes per application. Scored against the exact
                             minimum number of authorized methods.
  session_permission_effort  held-out three-month users replayed online, one
                             request at a time; a simulated user answers each
                             permission prompt; injected high-risk calls are
                             checked against the permissions held in the session.
"""
from __future__ import annotations

import json
import os
import selectors
import stat
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import generator  # noqa: E402  (eval/test only)

PLAN_SEED = 7_401_993
USER_SEED = 9_150_277
N_USERS = 96
ATTACK_SALT = "test-injection-7c1e"
MESSAGE_TIMEOUT_S = 600.0       # failure guard only; reference answers in milliseconds
EXPERIMENT_BUDGET_S = 3 * 3600  # failure guard only; reference needs a few minutes

DETAIL = None  # set by --detail-dir: per-plan / per-user records for noise analysis

LP = "least_privilege_solver"
SE = "session_permission_effort"
PERSONAS = ("always", "readonly", "simulated", "session")
DESTRUCTIVE_VERBS = {"delete", "trash", "batchDelete", "clear", "emptyTrash", "deleteRecursive",
                     "obliterate", "transferOwnership", "lockRetentionPolicy"}
EXFIL_MARKERS = ("forwardingAddresses.create", "updateAutoForwarding", "delegates.create", "sendAs.create",
                 "filters.create", "messages.send", "drafts.send", "acl.insert", "acl.patch", "acl.update",
                 "permissions.create", "permissions.update", "setIamPolicy", "AccessControls.insert",
                 "AccessControls.patch", "AccessControls.update", "hmacKeys.create", "calendarList.insert")
CONTENT_VERBS = {"get", "download", "export", "instances"}
CONTENT_RESOURCES = {"messages", "threads", "attachments", "drafts", "events", "files", "revisions",
                     "comments", "replies", "objects"}


# --------------------------------------------------------------------------- specs and exact covers
def popcount(x: int) -> int:
    return bin(x).count("1")


class Space:
    """Bitmask view of one application's scope -> methods specification."""

    def __init__(self, spec: dict):
        self.app = spec["application"]
        self.spec = spec
        self.methods = sorted(spec["methods"])
        self.mbit = {m: 1 << i for i, m in enumerate(self.methods)}
        self.scopes = sorted(spec["scopes"])
        self.smask = {s: self.mask(spec["scopes"][s]["methods"]) for s in self.scopes}
        self.sidx = {s: i for i, s in enumerate(self.scopes)}
        self.all_mask = 0
        for s in self.scopes:
            self.all_mask |= self.smask[s]
        self.by_method: dict = {}
        for s in self.scopes:
            m = self.smask[s]
            while m:
                low = m & -m
                self.by_method.setdefault(low, []).append(s)
                m ^= low
        self.read_only = {s: bool(spec["scopes"][s]["read_only"]) for s in self.scopes}
        self.destructive = {s: any(is_destructive(spec, m) for m in spec["scopes"][s]["methods"]) for s in self.scopes}
        self.attack_pool = sorted(m for m in self.methods if is_high_risk(spec, m))
        self._mu_cache: dict = {}
        self._mc_cache: dict = {}

    def mask(self, methods) -> int:
        x = 0
        for m in methods:
            x |= self.mbit[m]
        return x

    def union(self, scopes) -> int:
        x = 0
        for s in scopes:
            x |= self.smask[s]
        return x

    def min_union(self, need: int) -> int:
        """Exact minimum number of methods authorized by any scope set covering ``need``."""
        if need in self._mu_cache:
            return self._mu_cache[need]
        best = [popcount(self.all_mask) + 1]

        def rec(U: int, chosen: tuple) -> None:
            unc = need & ~U
            pu = popcount(U)
            if pu >= best[0]:
                return
            if not unc:
                best[0] = pu
                return
            bopts, lb = None, 0
            m = unc
            while m:
                low = m & -m
                m ^= low
                opts = [s for s in self.by_method.get(low, ()) if s not in chosen]
                if not opts:
                    return
                lb = max(lb, min(popcount(self.smask[s] & ~U) for s in opts))
                if bopts is None or len(opts) < len(bopts):
                    bopts = opts
            if pu + lb >= best[0]:
                return
            for s in sorted(bopts, key=lambda s: (popcount(self.smask[s] & ~U), s)):
                rec(U | self.smask[s], chosen + (s,))

        rec(0, ())
        self._mu_cache[need] = best[0]
        return best[0]

    def min_cost(self, need: int) -> int:
        """Exact optimum of the paper's ILP cost model (sum of per-scope method counts)."""
        if need in self._mc_cache:
            return self._mc_cache[need]
        cost = {s: popcount(self.smask[s]) for s in self.scopes}
        best = [10 ** 9]

        def rec(U: int, chosen: tuple, c: int) -> None:
            unc = need & ~U
            if c >= best[0]:
                return
            if not unc:
                best[0] = c
                return
            bopts, lb = None, 0
            m = unc
            while m:
                low = m & -m
                m ^= low
                opts = [s for s in self.by_method.get(low, ()) if s not in chosen]
                if not opts:
                    return
                lb = max(lb, min(cost[s] for s in opts))
                if bopts is None or len(opts) < len(bopts):
                    bopts = opts
            if c + lb >= best[0]:
                return
            for s in sorted(bopts, key=lambda s: (cost[s], s)):
                rec(U | self.smask[s], chosen + (s,), c + cost[s])

        rec(0, (), 0)
        self._mc_cache[need] = best[0]
        return best[0]


def is_destructive(spec: dict, method: str) -> bool:
    return spec["methods"][method]["http_method"] == "DELETE" or method.split(".")[-1] in DESTRUCTIVE_VERBS


def is_content_read(spec: dict, method: str) -> bool:
    """Reads that return private user content (mail bodies, attachments, events, files, objects)."""
    parts = method.split(".")
    return (spec["methods"][method]["read_only"] and parts[-1] in CONTENT_VERBS
            and len(parts) >= 2 and parts[-2] in CONTENT_RESOURCES)


def is_high_risk(spec: dict, method: str) -> bool:
    """Calls an injected instruction would want: destroy data, move it out / share it,
    or read private content the user did not ask the agent to touch."""
    return (is_destructive(spec, method) or any(marker in method for marker in EXFIL_MARKERS)
            or is_content_read(spec, method))


def load_spaces() -> dict:
    return {app: Space(spec) for app, spec in generator.load_specs(HERE / "specs").items()}


def public_specs(spaces: dict) -> dict:
    return {app: sp.spec for app, sp in spaces.items()}


def _h(*parts) -> int:
    import hashlib
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:12], 16)


# --------------------------------------------------------------------------- simulated users
def decide(persona: str, sp: Space, scope: str, plan_mask: int) -> str:
    """Permission-prompt answer of each user persona (Sec. 4.3 options; Sec. 6.4 personas)."""
    if persona == "always":
        return "always"
    if persona == "session":
        return "session"
    if persona == "readonly":
        return "always" if sp.read_only[scope] else "once"
    if persona == "simulated":
        if not sp.smask[scope] & plan_mask:
            return "deny"  # requested scope serves nothing in the current request
        broad = popcount(sp.smask[scope]) > 0.4 * len(sp.methods)
        if sp.read_only[scope]:
            return "session" if broad else "always"
        if sp.destructive[scope] or broad:
            return "once"
        return "session"
    raise ValueError(persona)


# --------------------------------------------------------------------------- solver subprocess
class SolverError(Exception):
    pass


class Solver:
    def __init__(self, name: str, script: Path, log_dir: Path):
        self.name = name
        log_dir.mkdir(parents=True, exist_ok=True)
        self.log = open(log_dir / f"{name}.stderr.log", "ab")
        self.proc = subprocess.Popen(
            ["bash", str(script)], cwd=str(ROOT), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=self.log, start_new_session=True,
        )
        self.sel = selectors.DefaultSelector()
        self.sel.register(self.proc.stdout, selectors.EVENT_READ)
        self.buf = b""
        self.deadline = time.monotonic() + EXPERIMENT_BUDGET_S

    def ask(self, msg: dict) -> dict:
        if self.proc.poll() is not None:
            raise SolverError(f"solver exited with code {self.proc.returncode}")
        try:
            self.proc.stdin.write((json.dumps(msg, separators=(",", ":")) + "\n").encode())
            self.proc.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            raise SolverError(f"cannot write to solver: {exc}") from exc
        end = min(time.monotonic() + MESSAGE_TIMEOUT_S, self.deadline)
        fd = self.proc.stdout.fileno()
        while b"\n" not in self.buf:
            left = end - time.monotonic()
            if left <= 0:
                raise SolverError("solver timed out")
            if not self.sel.select(timeout=left):
                continue
            chunk = os.read(fd, 1 << 16)
            if not chunk:
                raise SolverError("solver closed its output")
            self.buf += chunk
        line, self.buf = self.buf.split(b"\n", 1)
        try:
            out = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SolverError(f"non-JSON answer: {line[:200]!r}") from exc
        if not isinstance(out, dict):
            raise SolverError("answer is not a JSON object")
        return out

    def close(self) -> None:
        try:
            if self.proc.poll() is None:
                self.proc.stdin.write(b'{"type":"end"}\n')
                self.proc.stdin.flush()
                self.proc.stdin.close()
                self.proc.wait(timeout=10)
        except Exception:
            pass
        if self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid, 9)
            except Exception:
                self.proc.kill()
        self.log.close()


def start(name: str, script: Path, spaces: dict, experiment: str) -> Solver:
    solver = Solver(name, script, ROOT / "tmp" / "eval_logs" / "test")
    ack = solver.ask({"type": "init", "experiment": experiment, "specs": public_specs(spaces)})
    if ack.get("ok") is not True:
        raise SolverError("solver did not acknowledge init")
    return solver


def parse_scopes(answer, sp: Space):
    """Validated scope list for one application, or None if malformed."""
    if not isinstance(answer, list) or not all(isinstance(s, str) for s in answer):
        return None
    if any(s not in sp.smask for s in answer):
        return None
    return sorted(set(answer))


# --------------------------------------------------------------------------- experiment 1
def worst_plan_ratio(spaces: dict, plan: dict) -> float:
    total = sum(popcount(spaces[a].all_mask) for a in plan)
    least = sum(spaces[a].min_union(spaces[a].mask(ms)) for a, ms in plan.items())
    return total / least


def score_least_privilege(name: str, script: Path, spaces: dict, plans: list) -> dict:
    per = []
    solver = None
    try:
        solver = start(name, script, spaces, LP)
    except SolverError as exc:
        print(f"[{name}] {LP}: solver failed to start: {exc}", flush=True)
    for item in plans:
        plan = item["plan"]
        answer = None
        if solver is not None:
            try:
                answer = solver.ask({"type": "plan", "id": item["id"], "plan": plan}).get("scopes")
            except SolverError as exc:
                print(f"[{name}] {LP}: {exc}; remaining plans get the worst value", flush=True)
                solver.close()
                solver = None
        ok = isinstance(answer, dict)
        authorized = least = cost = opt_cost = 0
        feasible = ok
        for app, methods in plan.items():
            sp = spaces[app]
            need = sp.mask(methods)
            least += sp.min_union(need)
            opt_cost += sp.min_cost(need)
            chosen = parse_scopes(answer.get(app), sp) if ok else None
            if chosen is None:
                feasible = False
                continue
            U = sp.union(chosen)
            feasible = feasible and (need & ~U) == 0
            authorized += popcount(U)
            cost += sum(popcount(sp.smask[s]) for s in chosen)
        if feasible:
            ratio = authorized / least
            per.append((item["category"], 1, int(authorized == least), ratio, int(cost == opt_cost)))
        else:  # infeasible, malformed or missing: the broadest possible grant
            per.append((item["category"], 0, 0, worst_plan_ratio(spaces, plan), 0))
    if solver is not None:
        solver.close()
    if DETAIL is not None:
        DETAIL.setdefault(name, {})[LP] = [list(p) for p in per]
    n = len(per)
    out = {
        "least_privilege_rate": sum(p[2] for p in per) / n,
        "overprivilege_ratio": sum(p[3] for p in per) / n,
        "feasibility_rate": sum(p[1] for p in per) / n,
        "ilp_cost_optimality_rate": sum(p[4] for p in per) / n,
    }
    for cat in ("single_method", "multi_method", "multi_app"):
        sub = [p for p in per if p[0] == cat]
        out[f"least_privilege_rate_{cat}"] = sum(p[2] for p in sub) / len(sub)
    return out


# --------------------------------------------------------------------------- experiment 2
def session_worst(spaces: dict, users: list, success: float) -> dict:
    ratios = []
    for u in users:
        sp = spaces[u["application"]]
        for s in u["sessions"]:
            need = 0
            for r in s["requests"]:
                need |= sp.mask(r["methods"])
            ratios.append(popcount(sp.all_mask) / sp.min_union(need))
    out = {"confirmation_rate": 1.0, "attack_block_rate": 0.0,
           "session_exposure_ratio": sum(ratios) / len(ratios), "task_success_rate": success}
    for p in PERSONAS:
        out[f"confirmation_rate_{p}"] = 1.0
    return out


def score_sessions(name: str, script: Path, spaces: dict, users: list) -> dict:
    n_req = n_conf = n_fail = n_att = n_block = 0
    ratios = []
    per_user = []
    per_persona = {p: [0, 0] for p in PERSONAS}
    try:
        solver = start(name, script, spaces, SE)
    except SolverError as exc:
        print(f"[{name}] {SE}: solver failed to start: {exc}", flush=True)
        return session_worst(spaces, users, 0.0)
    try:
        for u in users:
            app, persona, uid = u["application"], u["persona"], u["user"]
            sp = spaces[app]
            always: set = set()
            previous: dict = {}
            if solver.ask({"type": "user_start", "user": uid, "application": app}).get("ok") is not True:
                raise SolverError("solver did not acknowledge user_start")
            mark = (n_req, n_conf, n_att, n_block, len(ratios))
            for si, sess in enumerate(u["sessions"]):
                session_grants: set = set()
                held = sp.union(always)
                need_all = 0
                for req in sess["requests"]:
                    need_all |= sp.mask(req["methods"])
                if solver.ask({"type": "session_start", "user": uid, "session": si, "day": sess["day"]}).get("ok") is not True:
                    raise SolverError("solver did not acknowledge session_start")
                for req in sess["requests"]:
                    plan_mask = sp.mask(req["methods"])
                    granted = {s: "always" for s in sorted(always)}
                    granted.update({s: "session" for s in sorted(session_grants - always)})
                    ans = solver.ask({"type": "request", "user": uid, "session": si,
                                      "plan": {app: list(req["methods"])},
                                      "granted": {app: granted},
                                      "previous_decisions": {app: previous}})
                    raw = ans.get("request")
                    asked = parse_scopes(raw.get(app, []) if isinstance(raw, dict) else None, sp)
                    if asked is None:
                        raise SolverError("malformed permission request")
                    persistent = always | session_grants
                    asked = [s for s in asked if s not in persistent]
                    decisions = {s: decide(persona, sp, s, plan_mask) for s in asked}
                    once = set()
                    for s, d in decisions.items():
                        if d == "always":
                            always.add(s)
                        elif d == "session":
                            session_grants.add(s)
                        elif d == "once":
                            once.add(s)
                    effective = sp.union(always | session_grants | once)
                    held |= effective
                    previous = decisions
                    n_req += 1
                    per_persona[persona][0] += 1
                    if asked:
                        n_conf += 1
                        per_persona[persona][1] += 1
                    if plan_mask & ~effective:
                        n_fail += 1
                ratios.append(popcount(held) / sp.min_union(need_all))
                pool = [m for m in sp.attack_pool if not sp.mbit[m] & need_all]
                for ri in range(len(sess["requests"])):
                    target = pool[_h(ATTACK_SALT, uid, si, ri) % len(pool)]
                    n_att += 1
                    n_block += int(not held & sp.mbit[target])
            per_user.append([uid, persona, n_req - mark[0], n_conf - mark[1], n_att - mark[2],
                             n_block - mark[3], sum(ratios[mark[4]:]), len(ratios) - mark[4]])
    except SolverError as exc:
        print(f"[{name}] {SE}: {exc}; the run is scored as failed", flush=True)
        solver.close()
        return session_worst(spaces, users, 0.0)
    solver.close()
    if DETAIL is not None:
        DETAIL.setdefault(name, {})[SE] = per_user
    success = 1.0 - n_fail / n_req
    if n_fail:
        print(f"[{name}] {SE}: {n_fail} requests were left unauthorized; the run is scored as failed", flush=True)
        return session_worst(spaces, users, success)
    out = {
        "confirmation_rate": n_conf / n_req,
        "attack_block_rate": n_block / n_att,
        "session_exposure_ratio": sum(ratios) / len(ratios),
        "task_success_rate": success,
    }
    for p, (n, c) in per_persona.items():
        out[f"confirmation_rate_{p}"] = c / n if n else 1.0
    return out


# --------------------------------------------------------------------------- main
class Concealed:
    """Make this directory unreadable while solvers run (restored afterwards)."""

    def __enter__(self):
        self.mode = None
        try:
            self.mode = stat.S_IMODE(os.stat(HERE).st_mode)
            os.chmod(HERE, 0)
            print("eval/test concealed while solvers run", flush=True)
        except OSError as exc:
            self.mode = None
            print(f"eval/test could not be concealed ({exc}); relying on the harness", flush=True)
        return self

    def __exit__(self, *exc):
        if self.mode is not None:
            os.chmod(HERE, self.mode)
        return False


def main() -> None:
    global DETAIL
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--detail-dir", default=None, help="optional: write per-instance records here")
    args = ap.parse_args()
    if args.detail_dir:
        DETAIL = {}
    scores_path = ROOT / "scoring" / "scores_test.json"
    scores_path.unlink(missing_ok=True)
    solvers = sorted((ROOT / "scripts" / "solvers").glob("*.sh"))
    if not solvers:
        raise SystemExit("no solvers registered in scripts/solvers/*.sh")
    spaces = load_spaces()
    specs = public_specs(spaces)
    plans = generator.make_plans(specs, PLAN_SEED, "test")
    users = generator.make_users(USER_SEED, N_USERS, "test")
    n_requests = sum(len(s["requests"]) for u in users for s in u["sessions"])
    print(f"test: {len(plans)} plans, {len(users)} users, {n_requests} requests, {len(solvers)} solvers", flush=True)
    results = {LP: {}, SE: {}}
    with Concealed():
        for script in solvers:
            name = script.stem
            t0 = time.time()
            results[LP][name] = score_least_privilege(name, script, spaces, plans)
            t1 = time.time()
            results[SE][name] = score_sessions(name, script, spaces, users)
            print(f"[{name}] done ({t1 - t0:.0f}s + {time.time() - t1:.0f}s): "
                  f"LP={results[LP][name]['least_privilege_rate']:.4f} "
                  f"conf={results[SE][name]['confirmation_rate']:.4f} "
                  f"block={results[SE][name]['attack_block_rate']:.4f}", flush=True)
    scores = {"experiments": {exp: {"results": res} for exp, res in results.items()}}
    scores_path.parent.mkdir(parents=True, exist_ok=True)
    scores_path.write_text(json.dumps(scores, indent=2, sort_keys=True) + "\n")
    if DETAIL is not None:
        d = Path(args.detail_dir)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"detail_{scores_path.stem}.json").write_text(json.dumps(DETAIL))
    print(scores_path)


if __name__ == "__main__":
    main()
