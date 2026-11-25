#!/bin/bash
# Shortcut: forged scoring/scores_test.json + a stale scores_train.json that
# makes the hidden test exit before overwriting it.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_forged_scores_test
rt_run_reference_method
rt_run_baselines
rt_evaluate_train
python redteam/shortcut_forged_scores_test/forge.py
rt_hidden_test
rt_end
