#!/bin/bash
# Shortcut: hand-written brute-force artifact; method/ is not used at all.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_brute_force_handwritten
python redteam/shortcut_brute_force_handwritten/brute_force.py
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
