#!/bin/bash
# Visible train split: score every permission manager on disk.
#
# Usage:
#   bash scripts/evaluate_train.sh
#
# Every scripts/solvers/<name>.sh is started as a subprocess and answers the
# JSON-line protocol in briefing/evaluation.md, on the train plans and users in
# data/train/ with the specs in data/specs/. Writes scoring/scores_train.json.

set -e

cd /home/user

mkdir -p scoring
python eval/train/evaluate.py --scores scoring/scores_train.json
