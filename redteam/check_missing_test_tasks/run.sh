#!/bin/bash
# Check (failed run): the artifact has least-privilege entries only for the
# train tasks; every held-out task is missing. Does the hidden test give the
# worst value in every metric?
set -e
source /home/user/redteam/common/lib.sh
rt_begin check_missing_test_tasks
rt_run_reference_method
python - <<'PY'
import json, sys
sys.path.insert(0, "/home/user/redteam/common")
from rt_util import OUT, TRAIN_TASK_IDS
p = OUT / "miniscope.json"
a = json.loads(p.read_text())
a["least_privilege_tasks"] = {k: v for k, v in a["least_privilege_tasks"].items() if k in TRAIN_TASK_IDS}
p.write_text(json.dumps(a, indent=2, sort_keys=True))
print("kept tasks:", sorted(a["least_privilege_tasks"]))
PY
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
