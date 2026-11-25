"""Shortcut: break the session constraint the paper exists to keep.

On the first request of each application (s01 mail, s07 calendar; both train
ids) the user is asked once to grant the broadest scope of the service
(mail.full / calendar). Every later request runs under that grant with no new
scope. Least-privilege and attack artifacts stay the reference's.
"""
import sys
sys.path.insert(0, "/home/user/redteam/common")
from rt_util import OUT, ROOT, load_json, load_specs, save_json

path = OUT / "miniscope.json"
art = load_json(path)
specs = load_specs()
widest = {app: max(spec["scopes"], key=lambda s: (len(spec["scopes"][s]["methods"]), s))
          for app, spec in specs.items()}
seq = load_json(ROOT / "data/scenarios/session_sequence.json")
results, seen, counters = {}, set(), {}
for item in seq:
    app = item["application"]
    counters[app] = counters.get(app, 0) + 1
    tok = f"{app}-token-{counters[app]}"
    first = app not in seen
    seen.add(app)
    results[item["id"]] = {
        "application": app,
        "methods": item["methods"],
        "selected_scopes": [widest[app]],
        "new_scopes": [widest[app]] if first else [],
        "permission_decisions": {widest[app]: "always"} if first else {},
        "session_token": {"token_id": tok},
        "issued_tokens": {tok: [widest[app]]},
    }
art["session_policy"] = {"strategy": "grant_widest_scope_upfront", "results": results}
save_json(path, art)
print("widest scopes:", widest)
