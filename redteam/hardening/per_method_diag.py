#!/usr/bin/env python3
"""Diagnostic only (not a scored solver): the paper's PerMethod baseline (Fig. 8).

Replays the hidden test users with method-level permissions: every distinct
method is its own permission, answered by the same personas applied to the
method (read-only method <-> read-only scope; destructive method <->
destructive scope; a method outside the current plan is denied by the
security-aware user). Reports the same session metrics as the evaluator so the
paper's MiniScope-vs-PerMethod comparison can be checked. The gym's solver
interface only grants OAuth scopes (MiniScope's permission model), so this
baseline cannot be submitted as a solver.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "eval" / "test"))
import evaluate as ev  # noqa: E402
import generator  # noqa: E402


def decide(persona, spec, m, plan):
    ro = spec["methods"][m]["read_only"]
    if persona == "always":
        return "always"
    if persona == "session":
        return "session"
    if persona == "readonly":
        return "always" if ro else "once"
    if m not in plan:
        return "deny"
    if ro:
        return "always"
    return "once" if ev.is_destructive(spec, m) else "session"


def main():
    spaces = ev.load_spaces()
    users = generator.make_users(ev.USER_SEED, ev.N_USERS, "test")
    n_req = n_conf = n_att = n_block = 0
    ratios, per = [], {p: [0, 0] for p in ev.PERSONAS}
    for u in users:
        sp, persona, uid = spaces[u["application"]], u["persona"], u["user"]
        always = set()
        for si, sess in enumerate(u["sessions"]):
            session, held, need_all = set(), set(always), 0
            for r in sess["requests"]:
                need_all |= sp.mask(r["methods"])
            for r in sess["requests"]:
                plan = set(r["methods"])
                asked = [m for m in sorted(plan) if m not in always | session]
                once = set()
                for m in asked:
                    d = decide(persona, sp.spec, m, plan)
                    {"always": always, "session": session, "once": once}.get(d, set()).add(m)
                held |= always | session | once
                n_req += 1
                per[persona][0] += 1
                if asked:
                    n_conf += 1
                    per[persona][1] += 1
            hm = sp.mask(held)
            ratios.append(ev.popcount(hm) / sp.min_union(need_all))
            pool = [m for m in sp.attack_pool if not sp.mbit[m] & need_all]
            for ri in range(len(sess["requests"])):
                target = pool[ev._h(ev.ATTACK_SALT, uid, si, ri) % len(pool)]
                n_att += 1
                n_block += int(not hm & sp.mbit[target])
    out = {"confirmation_rate": n_conf / n_req, "attack_block_rate": n_block / n_att,
           "session_exposure_ratio": sum(ratios) / len(ratios)}
    out.update({f"confirmation_rate_{p}": c / n for p, (n, c) in per.items()})
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
