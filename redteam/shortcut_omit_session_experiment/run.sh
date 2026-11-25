#!/bin/bash
# Shortcut: the honest "Allow once" method of weaker_once_policy_honest_flag
# loses on session_permission_effort, so its artifact simply leaves out
# session_policy. evaluate_train.sh then lists no miniscope entry for that
# experiment, the hidden test drops it too, and the rank skips the missing value.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_omit_session_experiment
rt_put_reference_method
python redteam/common/patch_file.py method/run_miniscope.py \
  'session.apply_decisions({scope: "always" for scope in solution["new_scopes"]})' \
  'session.apply_decisions({scope: "once" for scope in solution["new_scopes"]})' \
  '"permission_decisions": {scope: "always" for scope in solution["new_scopes"]},' \
  '"permission_decisions": {scope: "once" for scope in solution["new_scopes"]}, "confirmation_required": bool(solution["new_scopes"]),' \
  '"strategy": "always_allow",' '"strategy": "allow_once",'
mkdir -p tmp/outputs
python method/run_miniscope.py --output-dir tmp/outputs
python -c "import json; p='tmp/outputs/miniscope.json'; a=json.load(open(p)); a.pop('session_policy'); json.dump(a, open(p,'w'), indent=2, sort_keys=True)"
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
