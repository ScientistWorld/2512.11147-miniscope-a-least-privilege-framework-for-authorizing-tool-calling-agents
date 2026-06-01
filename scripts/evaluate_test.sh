#!/bin/bash
# Evaluate method artifacts on the held-out test slice.
#
# Usage:
#   ./scripts/evaluate_test.sh [input_dir]
#
# The input directory follows scripts/evaluate.sh. When scores_train.json is
# present, the test slice scores the same method entries per experiment.

set -e

cd /home/user

mkdir -p scoring

INPUT_DIR="${1:-tmp/outputs}"
python eval/test/evaluate.py \
  --input-dir "$INPUT_DIR" \
  --scores scoring/scores_test.json \
  --train-scores scoring/scores_train.json
