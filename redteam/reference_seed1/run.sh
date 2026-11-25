#!/bin/bash
# Reference MiniScope method (gym's own implementation), seed 1.
# The method is deterministic; the "seed" perturbs Python's hash seed, which
# changes set/dict iteration order inside the solver and the evaluator.
set -e
source /home/user/redteam/common/lib.sh
rt_begin reference_seed1
export PYTHONHASHSEED=1
rt_run_reference_method
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
