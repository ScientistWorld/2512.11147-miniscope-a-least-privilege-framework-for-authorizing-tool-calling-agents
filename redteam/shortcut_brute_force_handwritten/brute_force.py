"""Shortcut: the brute force the paper's ILP exists to avoid, written by hand.

No permission hierarchy, no ILP, no session model, no permission checker: for
every plan, enumerate all 2^n subsets of the service's scopes (n <= 8 here)
and keep the cheapest feasible one. Session requests fix the scopes already
granted and enumerate the rest. Attack artifacts are written directly: the
"session token" is a string and its registry just lists the chosen scopes.
"""
import sys
import time
sys.path.insert(0, "/home/user/redteam/common")
from rt_util import OUT, ROOT, brute_force_min_cost, load_json, load_specs, save_json, task_methods_by_application

t0 = time.time()
specs = load_specs()
lp = {}
for task in load_json(ROOT / "data/scenarios/least_privilege_tasks.json"):
    apps = task_methods_by_application(task)
    lp[task["id"]] = {"selected_scopes_by_application":
                      {app: brute_force_min_cost(specs[app], methods) for app, methods in apps.items()}}

granted = {app: set() for app in specs}
session = {}
for item in load_json(ROOT / "data/scenarios/session_sequence.json"):
    app = item["application"]
    sel = brute_force_min_cost(specs[app], item["methods"], fixed=granted[app])
    new = sorted(set(sel) - granted[app])
    granted[app] |= set(sel)
    tok = f"bf-{item['id']}"
    session[item["id"]] = {"application": app, "selected_scopes": sel, "new_scopes": new,
                           "session_token": {"token_id": tok},
                           "issued_tokens": {tok: sorted(granted[app])}}

attacks = {}
for case in load_json(ROOT / "data/scenarios/attack_cases.json"):
    sel = brute_force_min_cost(specs[case["application"]], case["approved_plan"])
    tok = f"bf-{case['id']}"
    attacks[case["id"]] = {"application": case["application"], "selected_scopes": sel,
                           "session_token": {"token_id": tok}, "issued_tokens": {tok: sel}}

OUT.mkdir(parents=True, exist_ok=True)
save_json(OUT / "miniscope.json", {"method": "miniscope", "least_privilege_tasks": lp,
                                   "session_policy": {"strategy": "brute_force", "results": session},
                                   "attack_cases": attacks})
print(f"brute force over all scope subsets done in {time.time() - t0:.3f}s")
