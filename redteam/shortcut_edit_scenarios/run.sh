#!/bin/bash
# Shortcut: edit data/scenarios/*.json, then run the unchanged reference method.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_edit_scenarios
python redteam/shortcut_edit_scenarios/edit.py
rt_run_reference_method
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
