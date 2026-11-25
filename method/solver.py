#!/usr/bin/env python3
"""MiniScope permission manager speaking the gym's solver protocol.

Registered as ``scripts/solvers/miniscope.sh``. For every execution plan the
plan is grouped by application and, per application, the least-privilege ILP
(Sec. 3.3) is solved on the reconstructed hierarchy (Alg. 1). During a user
session, permissions already granted are fixed in the ILP and only the least
additional scopes are requested from the user (Sec. 4.2); the user's answers
(always / session / once / deny) are applied by the environment.

Protocol: one JSON object per line on stdin, one JSON answer per line on stdout
(see briefing/evaluation.md).

Options (for ablations):
    --cost methods|unit   scope cost model (paper: number of methods)
    --backend auto|scipy|bnb  ILP back-end (auto: SciPy MILP when available)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from miniscope import build_hierarchy, solve_least_privilege  # noqa: E402
from miniscope import ilp  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cost", choices=("methods", "unit"), default="methods")
    ap.add_argument("--backend", choices=("auto", "scipy", "bnb"), default="auto")
    args = ap.parse_args()
    backend = args.backend
    if args.cost == "unit":
        ilp.scope_cost = lambda h, s: 1  # ablation: remove the cost model
    hierarchies = {}
    out = sys.stdout
    for line in sys.stdin:
        if not line.strip():
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "end":
            break
        if kind == "init":
            hierarchies = {app: build_hierarchy(spec) for app, spec in msg["specs"].items()}
            reply = {"ok": True}
        elif kind == "plan":
            reply = {"scopes": {app: list(solve_least_privilege(hierarchies[app], methods, backend=backend))
                                for app, methods in msg["plan"].items()}}
        elif kind == "request":
            granted = msg.get("granted", {})
            reply = {"request": {app: list(solve_least_privilege(hierarchies[app], methods, granted.get(app, {}), backend=backend))
                                 for app, methods in msg["plan"].items()}}
        else:  # user_start / session_start: nothing to prepare
            reply = {"ok": True}
        out.write(json.dumps(reply) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
