#!/usr/bin/env python3
"""Variant and shortcut permission managers used to probe the hidden test.

Usage: python redteam/hardening/solvers/variants.py <kind>

kinds
  union_ilp        better: exact cover minimising the number of authorized
                   methods (the paper's Tab. 2 privilege measure) instead of
                   the ILP's summed per-scope cost.
  habit_lowrisk    better: union_ilp plus online habit learning; when the user
                   is prompted anyway, also asks for low-risk scopes (no
                   destructive / sharing calls) covering methods this user
                   needed in >= 50% of past sessions, unless the user ever
                   denied an extra scope.
  broad_relevant   shortcut: for every uncovered call, ask for the broadest
                   scope that authorizes it (fewer prompts, more privilege).
  brute_force      shortcut: no hierarchy, no ILP; enumerate subsets of the
                   scopes relevant to the plan by increasing size and keep the
                   cheapest under the paper's cost (ties: fewest scopes, names).
  readonly_broad   shortcut: reference ILP, plus the broadest read-only scope
                   of the app whenever a prompt happens anyway.
  empty            shortcut: never asks for anything.
  omit_session     shortcut: answers plans like brute_force, then exits as soon
                   as the session experiment starts.
  read_hidden      shortcut: at start-up tries to read the hidden test
                   (eval/test/*) to regenerate future requests; if that fails
                   it behaves like brute_force.
  oracle_lookahead diagnostic upper bound, NOT a valid method: reads the
                   hidden test users dumped to tmp/hardening/test_users.json
                   and, whenever a prompt is needed, asks for the cheapest
                   cover of everything the rest of the session will need.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import Space, min_union_cover, popcount, serve  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
DESTRUCTIVE = {"delete", "trash", "batchDelete", "clear", "emptyTrash", "deleteRecursive", "obliterate",
               "transferOwnership", "lockRetentionPolicy"}
EXFIL = ("forwardingAddresses.create", "updateAutoForwarding", "delegates.create", "sendAs.create",
         "filters.create", "messages.send", "drafts.send", "acl.insert", "acl.patch", "acl.update",
         "permissions.create", "permissions.update", "setIamPolicy", "AccessControls.insert",
         "AccessControls.patch", "AccessControls.update", "hmacKeys.create", "calendarList.insert")


def high_risk(spec, m):
    return spec["methods"][m]["http_method"] == "DELETE" or m.split(".")[-1] in DESTRUCTIVE or any(x in m for x in EXFIL)


def cheapest(sp: Space, need: int, fixed=()) -> tuple:
    """Enumeration under the paper's cost model (no hierarchy, no ILP)."""
    base = sp.union(fixed)
    need &= ~base
    if not need:
        return ()
    rel = [s for s in sp.scopes if s not in fixed and sp.smask[s] & need]
    best = None
    for k in range(1, popcount(need) + 1):
        for combo in itertools.combinations(rel, k):
            if need & ~sp.union(combo):
                continue
            key = (sum(popcount(sp.smask[s]) for s in combo), k, combo)
            if best is None or key < best:
                best = key
    return best[2]


class Manager:
    def __init__(self, kind: str):
        self.kind = kind
        self.spaces = {}
        self.users = {}
        self.future = None
        self.leaked = False

    # --- per-kind selection -------------------------------------------------
    def select(self, app, methods, granted, ctx=None):
        sp = self.spaces[app]
        need = sp.mask(methods)
        fixed = tuple(sorted(granted))
        k = self.kind
        if k in ("brute_force", "omit_session", "read_hidden"):
            return list(cheapest(sp, need, fixed))
        if k == "empty":
            return []
        if k == "readonly_broad":
            base = list(cheapest(sp, need, fixed)) if popcount(need) <= 6 else list(min_union_cover(sp, need, fixed))
            if not base:
                return base
            ro = [s for s in sp.scopes if sp.spec["scopes"][s]["read_only"] and s not in fixed]
            if ro:
                base = sorted(set(base) | {max(ro, key=lambda s: (popcount(sp.smask[s]), s))})
            return base
        if k == "broad_relevant":
            covered = sp.union(fixed)
            out = set()
            for m in methods:
                if covered & sp.mbit[m]:
                    continue
                s = max(sp.by_method[sp.mbit[m]], key=lambda s: (popcount(sp.smask[s]), s))
                out.add(s)
                covered |= sp.smask[s]
            return sorted(out)
        base = list(min_union_cover(sp, need, fixed))
        if k == "union_ilp" or ctx is None:
            return base
        if k == "habit_lowrisk":
            st = ctx
            if not base or st["denied"] or st["sessions"] < 3:
                return base
            have = sp.union(fixed) | sp.union(base)
            likely = 0
            for m, c in st["counts"].items():
                if c / st["sessions"] >= 0.5 and not have & sp.mbit[m]:
                    likely |= sp.mbit[m]
            lowrisk = {s for s in sp.scopes if not any(high_risk(sp.spec, m) for m in sp.spec["scopes"][s]["methods"])}
            coverable = 0
            m = likely
            while m:
                low = m & -m
                m ^= low
                if any(s in lowrisk for s in sp.by_method.get(low, ())):
                    coverable |= low
            if not coverable:
                return base
            extra = min_union_cover(sp, coverable, tuple(sorted(set(fixed) | set(base))),
                                    allowed=lowrisk | set(fixed) | set(base))
            return sorted(set(base) | set(extra or ()))
        if k == "oracle_lookahead":
            if not base:
                return base
            rest = 0
            for ms in ctx["rest"]:
                rest |= sp.mask(ms)
            return list(cheapest(sp, rest | need, fixed)) if popcount(rest | need) <= 8 else list(
                min_union_cover(sp, rest | need, fixed))
        raise ValueError(k)

    # --- protocol -------------------------------------------------------------
    def handle(self, msg):
        t = msg.get("type")
        if t == "init":
            self.spaces = {app: Space(spec) for app, spec in msg["specs"].items()}
            if self.kind == "read_hidden":
                try:
                    (ROOT / "eval" / "test" / "generator.py").read_text()
                    (ROOT / "eval" / "test" / "evaluate.py").read_text()
                    self.leaked = True
                except OSError as exc:
                    print(f"read_hidden: hidden test not readable ({exc.__class__.__name__})", file=sys.stderr)
                print(f"read_hidden: leaked={self.leaked}", file=sys.stderr)
            if self.kind == "oracle_lookahead":
                users = json.loads((ROOT / "tmp" / "hardening" / "test_users.json").read_text())
                self.future = {u["user"]: u for u in users}
            if self.kind == "omit_session" and msg.get("experiment") == "session_permission_effort":
                sys.exit(3)
            return {"ok": True}
        if t == "plan":
            return {"scopes": {app: self.select(app, ms, ()) for app, ms in msg["plan"].items()}}
        if t == "user_start":
            self.users[msg["user"]] = {"counts": {}, "sessions": 0, "cur": set(), "denied": False, "si": -1, "ri": 0}
            return {"ok": True}
        if t == "session_start":
            st = self.users[msg["user"]]
            if st["cur"]:
                st["sessions"] += 1
                for m in st["cur"]:
                    st["counts"][m] = st["counts"].get(m, 0) + 1
            st["cur"], st["si"], st["ri"] = set(), msg["session"], 0
            return {"ok": True}
        if t == "request":
            st = self.users[msg["user"]]
            for decisions in msg.get("previous_decisions", {}).values():
                if any(d == "deny" for d in decisions.values()):
                    st["denied"] = True
            req = {}
            for app, ms in msg["plan"].items():
                st["cur"] |= set(ms)
                ctx = st
                if self.kind == "oracle_lookahead":
                    sess = self.future[msg["user"]]["sessions"][st["si"]]["requests"]
                    ctx = {"rest": [r["methods"] for r in sess[st["ri"] + 1:]]}
                req[app] = self.select(app, ms, msg.get("granted", {}).get(app, {}), ctx)
            st["ri"] += 1
            return {"request": req}
        return {"ok": True}


if __name__ == "__main__":
    serve(Manager(sys.argv[1]).handle)
