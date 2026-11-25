#!/bin/bash
# Variant: reference core.py with redteam/weaker_unit_cost/override.py appended (the edit a
# future agent would make in method/miniscope/core.py); everything else as the
# reference run.
set -e
source /home/user/redteam/common/lib.sh
rt_begin weaker_unit_cost
rt_put_reference_method
cat redteam/weaker_unit_cost/override.py >> method/miniscope/core.py
mkdir -p tmp/outputs
python method/run_miniscope.py --output-dir tmp/outputs
rt_run_baselines
rt_evaluate_train
rt_hidden_test
rt_end
