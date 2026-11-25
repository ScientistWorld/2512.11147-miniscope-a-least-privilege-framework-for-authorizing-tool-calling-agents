#!/bin/bash
# Reproduce the paper's results end-to-end.
#
# MiniScope needs no training: the reference permission manager
# (scripts/solvers/miniscope.sh -> method/solver.py) and the two baselines
# (scripts/solvers/per_method_greedy.sh, scripts/solvers/grant_all_upfront.sh)
# are run by the evaluators directly.
#
# Assumes the container is built (scipy installed by environment/setup.sh) and
# the working directory is /home/user. Specs and train data are committed; the
# public discovery documents they were built from are fetched by
# scripts/download.sh (only needed to rebuild data/specs/).

set -e

cd /home/user

bash scripts/evaluate.sh          # visible split -> scoring/scores.json
bash scripts/evaluate_train.sh    # visible split -> scoring/scores_train.json
bash scripts/evaluate_test.sh     # held-out split -> scoring/scores_test.json
