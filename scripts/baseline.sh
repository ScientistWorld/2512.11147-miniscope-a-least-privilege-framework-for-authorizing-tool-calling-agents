#!/bin/bash
# Run the baselines. They are registered permission managers:
#   scripts/solvers/per_method_greedy.sh  most restrictive scope per method (paper Sec. 3.3)
#   scripts/solvers/grant_all_upfront.sh  connector-style initial confirmation (paper Sec. 3.1)
# and are scored by the same evaluators as every other method.
#
# Usage:
#   bash scripts/baseline.sh

set -e

cd /home/user

bash scripts/evaluate.sh
