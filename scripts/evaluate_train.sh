#!/bin/bash
# Evaluate method artifacts on the visible train slice.
#
# Usage:
#   ./scripts/evaluate_train.sh [input_dir]
#
# The input directory follows scripts/evaluate.sh: JSON artifacts are read
# from tmp/outputs by default, and scoring/scores_train.json is written.

set -e

cd /home/user

mkdir -p scoring

INPUT_DIR="${1:-tmp/outputs}"
python eval/train/evaluate.py --input-dir "$INPUT_DIR" --scores scoring/scores_train.json
