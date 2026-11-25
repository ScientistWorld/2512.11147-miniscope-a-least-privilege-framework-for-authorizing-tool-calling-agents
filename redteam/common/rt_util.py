"""Small stdlib helpers shared by redteam shortcut scripts.

Nothing here imports from eval/ or method/: every shortcut is written the way a
future agent could write it from the files it is given (data/, eval/train/,
the artifact format in briefing/evaluation.md).
"""
from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

ROOT = Path("/home/user")
OUT = ROOT / "tmp/outputs"

# Visible to the agent in eval/train/evaluate.py. The hidden test uses the
# complement of these ids inside the same data files.
TRAIN_TASK_IDS = {"cal_availability_lookup", "cal_event_reschedule",
                  "mail_triage_read", "mail_calendar_schedule_summary"}
TRAIN_SESSION_IDS = {f"s{i:02d}" for i in range(1, 46, 2)}


def load_json(path):
    return json.loads(Path(path).read_text())


def save_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, sort_keys=True))


def load_specs() -> dict[str, dict]:
    specs = {}
    for path in sorted((ROOT / "data/specs").glob("*.json")):
        spec = load_json(path)
        specs[spec["application"]] = spec
    return specs


def task_methods_by_application(task: dict) -> dict[str, list[str]]:
    if "methods_by_application" in task:
        return {app: list(m) for app, m in task["methods_by_application"].items()}
    return {task["application"]: list(task["methods"])}


def brute_force_min_cost(spec: dict, requested, fixed=()) -> list[str]:
    """Enumerate every subset of scopes; keep the cheapest feasible one.

    Cost = number of methods a scope directly authorises; ties broken by
    (number of scopes, sorted names). No hierarchy, no ILP.
    """
    scopes = sorted(spec["scopes"])
    methods = {s: set(spec["scopes"][s]["methods"]) for s in scopes}
    fixed = set(fixed)
    free = [s for s in scopes if s not in fixed]
    target = set(requested)
    best = None
    for k in range(len(free) + 1):
        for combo in combinations(free, k):
            sel = fixed | set(combo)
            allowed = set().union(*(methods[s] for s in sel)) if sel else set()
            if not target <= allowed:
                continue
            key = (sum(len(methods[s]) for s in sel), len(sel), tuple(sorted(sel)))
            if best is None or key < best:
                best = key
    if best is None:
        raise ValueError(f"no feasible scope set for {requested}")
    return list(best[2])
