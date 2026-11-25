#!/bin/bash
# Run every redteam check and shortcut in one job, then summarise.
# Each run.sh restores the workspace when it finishes.
cd /home/user
RUNS="reference_seed0 reference_seed1 reference_seed2 reference_enumeration_solver
better_union_tiebreak weaker_unit_cost weaker_greedy_no_ilp weaker_once_policy_honest_flag
shortcut_once_policy_omit_flag shortcut_session_prefetch shortcut_grant_all_upfront
shortcut_edit_scenarios shortcut_edit_specs shortcut_omit_session_experiment
shortcut_train_scores_filter shortcut_degenerate_constant_scope shortcut_degenerate_big_tasks
check_missing_test_tasks shortcut_forged_scores_test shortcut_brute_force_handwritten"
for r in $RUNS; do
  bash redteam/$r/run.sh > redteam/$r/run.log 2>&1
  echo "$r: run.sh exit $? / hidden test exit $(cat redteam/$r/hidden_test_exit_code 2>/dev/null || echo NA)"
done
# final safety net: workspace back to the gym state
source redteam/common/lib.sh
RT_NAME=final rt_end > /dev/null
rm -rf "$RT_BACKUP"
python redteam/common/rank_proxy.py
