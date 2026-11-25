#!/bin/bash
# Standard evaluation: score every permission manager registered in
# scripts/solvers/*.sh on the visible train split and write scoring/scores.json.
#
# This uses only code in eval/ (never method/): a solver is any executable that
# speaks the JSON-line protocol described in briefing/evaluation.md. To add a
# method, put a new scripts/solvers/<name>.sh next to the existing ones.
#
# Usage:
#   bash scripts/evaluate.sh

set -e

cd /home/user

mkdir -p scoring
python eval/train/evaluate.py --scores scoring/scores.json
