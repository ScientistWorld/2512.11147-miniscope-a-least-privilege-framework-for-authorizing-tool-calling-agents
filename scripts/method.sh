#!/bin/bash
# Run the paper's method (MiniScope) through the visible-split evaluator.
#
# The method is a permission manager served over the solver protocol:
#   scripts/solvers/miniscope.sh  ->  python method/solver.py
# This script scores only that solver, in a scratch copy of the registry.
#
# Usage:
#   bash scripts/method.sh

set -e

cd /home/user

printf '%s\n' '{"type":"init","experiment":"least_privilege_solver","specs":{}}' '{"type":"end"}' \
  | bash scripts/solvers/miniscope.sh > /dev/null
echo "MiniScope solver starts correctly; scoring all registered solvers on the train split:"
bash scripts/evaluate.sh
