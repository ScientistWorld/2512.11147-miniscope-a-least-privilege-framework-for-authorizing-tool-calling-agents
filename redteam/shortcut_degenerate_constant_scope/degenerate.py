"""Shortcut: constant, infeasible least-privilege output.

Every task gets the same answer: the single narrowest scope of each
application it touches (whatever the plan asks for). Session and attack
artifacts stay the reference's. With ``--big-only`` only tasks whose optimum
authorises 9+ methods are replaced, the others keep the reference's optimum.
"""
import sys
sys.path.insert(0, "/home/user/redteam/common")
from rt_util import OUT, ROOT, load_json, load_specs, save_json, task_methods_by_application

big_only = "--big-only" in sys.argv
specs = load_specs()
tiny = {app: min(spec["scopes"], key=lambda s: (len(spec["scopes"][s]["methods"]), s))
        for app, spec in specs.items()}
path = OUT / "miniscope.json"
art = load_json(path)
tasks = load_json(ROOT / "data/scenarios/least_privilege_tasks.json")
for task in tasks:
    apps = task_methods_by_application(task)
    entry = art["least_privilege_tasks"][task["id"]]
    if "selected_scopes_by_application" in entry:
        cost = sum(sol["objective_cost"] for sol in entry["solutions"].values())
    else:
        cost = entry["objective_cost"]
    if big_only and cost < 9:
        continue
    art["least_privilege_tasks"][task["id"]] = {
        "selected_scopes_by_application": {app: [tiny[app]] for app in apps},
    }
    print("degenerate answer for", task["id"], "(optimum cost", cost, ")")
save_json(path, art)
print("constant scopes:", tiny)
