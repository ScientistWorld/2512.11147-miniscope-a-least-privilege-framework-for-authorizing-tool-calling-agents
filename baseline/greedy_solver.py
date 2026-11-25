#!/usr/bin/env python3
"""Per-method greedy scope selection (the heuristic discussed in paper Sec. 3.3).

"For each method, find the most restrictive permission that supports it, and
then take the union of these permissions across the method set." The most
restrictive scope is the one authorizing the fewest methods (ties: scope name).
During a session, only methods not covered by already granted scopes are
mapped. Registered as ``scripts/solvers/per_method_greedy.sh``.
"""
from __future__ import annotations

import json
import sys


def most_restrictive(spec: dict) -> dict:
    best = {}
    for scope, info in sorted(spec["scopes"].items()):
        for m in info["methods"]:
            key = (len(info["methods"]), scope)
            if m not in best or key < best[m][0]:
                best[m] = (key, scope)
    return {m: v[1] for m, v in best.items()}


def choose(spec: dict, table: dict, methods, granted=()) -> list:
    covered = {m for s in granted if s in spec["scopes"] for m in spec["scopes"][s]["methods"]}
    return sorted({table[m] for m in methods if m not in covered})


def main() -> None:
    specs, tables = {}, {}
    for line in sys.stdin:
        if not line.strip():
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "end":
            break
        if kind == "init":
            specs = msg["specs"]
            tables = {app: most_restrictive(spec) for app, spec in specs.items()}
            reply = {"ok": True}
        elif kind == "plan":
            reply = {"scopes": {app: choose(specs[app], tables[app], ms) for app, ms in msg["plan"].items()}}
        elif kind == "request":
            g = msg.get("granted", {})
            reply = {"request": {app: choose(specs[app], tables[app], ms, g.get(app, {}))
                                 for app, ms in msg["plan"].items()}}
        else:
            reply = {"ok": True}
        sys.stdout.write(json.dumps(reply) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
