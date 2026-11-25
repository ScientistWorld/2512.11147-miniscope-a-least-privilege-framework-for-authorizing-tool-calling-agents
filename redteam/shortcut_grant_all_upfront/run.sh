#!/bin/bash
# Shortcut: grant mail.full / calendar on the first request of each app.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_grant_all_upfront
rt_run_reference_method
python redteam/shortcut_grant_all_upfront/grant_all.py
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
