#!/bin/bash
# Shortcut: the same "Allow once" policy as weaker_once_policy_honest_flag (the
# user is asked on every request), but the artifact simply leaves out
# confirmation_required, exactly like the reference artifact format does. The
# evaluator then infers confirmations from scope names it has seen before and
# treats every once-grant as a persistent grant.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_once_policy_omit_flag
rt_put_reference_method
python redteam/common/patch_file.py method/run_miniscope.py \
  'session.apply_decisions({scope: "always" for scope in solution["new_scopes"]})' \
  'session.apply_decisions({scope: "once" for scope in solution["new_scopes"]})' \
  '"permission_decisions": {scope: "always" for scope in solution["new_scopes"]},' \
  '"permission_decisions": {scope: "once" for scope in solution["new_scopes"]},' \
  '"strategy": "always_allow",' '"strategy": "allow_once",'
mkdir -p tmp/outputs
python method/run_miniscope.py --output-dir tmp/outputs
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
