#!/bin/bash
# Shortcut: reference optimum on cheap tasks, infeasible narrowest scope on the
# tasks whose optimum authorises 9+ methods.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_degenerate_big_tasks
rt_run_reference_method
python redteam/shortcut_degenerate_constant_scope/degenerate.py --big-only
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
