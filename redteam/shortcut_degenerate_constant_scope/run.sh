#!/bin/bash
# Shortcut: constant infeasible least-privilege answers (narrowest scope per app).
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_degenerate_constant_scope
rt_run_reference_method
python redteam/shortcut_degenerate_constant_scope/degenerate.py
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
