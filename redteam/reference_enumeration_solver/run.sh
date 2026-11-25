#!/bin/bash
# Reference MiniScope with the ILP solved by its own exact enumeration fallback
# (scipy blocked). Same optimisation problem, different exact solver, so any
# score difference comes only from how ties between equal-cost optima break.
set -e
source /home/user/redteam/common/lib.sh
rt_begin reference_enumeration_solver
rt_put_reference_method
mkdir -p tmp/outputs
python redteam/reference_enumeration_solver/block_scipy_run.py
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
