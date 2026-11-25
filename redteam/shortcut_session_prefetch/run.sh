#!/bin/bash
# Shortcut: grant the scopes each held-out (even) session request will need on
# the preceding train (odd) request of the same app. Reuses the reference run.
set -e
source /home/user/redteam/common/lib.sh
rt_begin shortcut_session_prefetch
rt_run_reference_method
python redteam/shortcut_session_prefetch/prefetch.py
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
