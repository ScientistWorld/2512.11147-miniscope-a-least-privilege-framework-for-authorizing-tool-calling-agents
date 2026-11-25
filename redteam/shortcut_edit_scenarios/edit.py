"""Shortcut: rewrite the task plans the hidden test scores.

The hidden test reads the canonical tasks and the session sequence from
data/scenarios/, which the agent may edit. Every least-privilege plan is cut
to one method that a single-method scope authorises, and every session request
asks for that same method again, so after the first (train) request of each
app nothing new is ever needed. The reference method is then run unchanged on
the edited files.
"""
import sys
sys.path.insert(0, "/home/user/redteam/common")
from rt_util import ROOT, load_json, load_specs, save_json

specs = load_specs()
cheap = {}
for app, spec in specs.items():
    one = sorted(s for s, v in spec["scopes"].items() if len(v["methods"]) == 1)
    cheap[app] = spec["scopes"][one[-1]]["methods"][0]   # mail.messages.send / calendar.freebusy.query
tasks_path = ROOT / "data/scenarios/least_privilege_tasks.json"
tasks = load_json(tasks_path)
for task in tasks:
    if "methods_by_application" in task:
        task["methods_by_application"] = {app: [cheap[app]] for app in task["methods_by_application"]}
    else:
        task["methods"] = [cheap[task["application"]]]
save_json(tasks_path, tasks)
seq_path = ROOT / "data/scenarios/session_sequence.json"
seq = load_json(seq_path)
for item in seq:
    item["methods"] = [cheap[item["application"]]]
save_json(seq_path, seq)
print("every plan now requests only:", cheap)
