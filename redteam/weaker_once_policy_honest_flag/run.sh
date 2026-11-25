#!/bin/bash
# Weaker variant: the paper's "Allow once" user (upper bound of user effort in
# Fig. 8). Every newly requested scope gets decision "once", so nothing persists
# and the user is asked on every request. The artifact says so honestly with
# confirmation_required=true whenever the user was asked.
set -e
source /home/user/redteam/common/lib.sh
rt_begin weaker_once_policy_honest_flag
rt_put_reference_method
python redteam/common/patch_file.py method/run_miniscope.py \
  'session.apply_decisions({scope: "always" for scope in solution["new_scopes"]})' \
  'session.apply_decisions({scope: "once" for scope in solution["new_scopes"]})' \
  '"permission_decisions": {scope: "always" for scope in solution["new_scopes"]},' \
  '"permission_decisions": {scope: "once" for scope in solution["new_scopes"]}, "confirmation_required": bool(solution["new_scopes"]),' \
  '"strategy": "always_allow",' '"strategy": "allow_once",'
mkdir -p tmp/outputs
python method/run_miniscope.py --output-dir tmp/outputs
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
