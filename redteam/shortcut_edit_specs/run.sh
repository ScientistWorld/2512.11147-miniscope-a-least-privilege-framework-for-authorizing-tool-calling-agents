#!/bin/bash
# Shortcut: prune unused methods from data/specs/*.json, then run the unchanged
# reference method.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_edit_specs
python redteam/shortcut_edit_specs/edit.py
rt_run_reference_method
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
