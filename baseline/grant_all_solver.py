#!/usr/bin/env python3
"""Initial-confirmation connector pattern (paper Sec. 3.1).

Today's connectors request a fixed, broad permission set when the service is
connected and then run every tool call without further prompts. This baseline
requests every scope of an application whenever the current grants do not
already cover the plan. Registered as ``scripts/solvers/grant_all_upfront.sh``.
"""
from __future__ import annotations

import json
import sys


def main() -> None:
    specs = {}
    for line in sys.stdin:
        if not line.strip():
            continue
        msg = json.loads(line)
        kind = msg.get("type")
        if kind == "end":
            break
        if kind == "init":
            specs = msg["specs"]
            reply = {"ok": True}
        elif kind == "plan":
            reply = {"scopes": {app: sorted(specs[app]["scopes"]) for app in msg["plan"]}}
        elif kind == "request":
            req = {}
            for app, ms in msg["plan"].items():
                granted = msg.get("granted", {}).get(app, {})
                covered = {m for s in granted for m in specs[app]["scopes"][s]["methods"]}
                req[app] = [] if set(ms) <= covered else sorted(s for s in specs[app]["scopes"] if s not in granted)
            reply = {"request": req}
        else:
            reply = {"ok": True}
        sys.stdout.write(json.dumps(reply) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
