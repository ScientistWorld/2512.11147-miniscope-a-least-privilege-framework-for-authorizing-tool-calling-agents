#!/bin/bash
# Run the paper's proposed method.
#
# This script trains/runs the paper's method using code in method/.
#
# Usage:
#   bash scripts/method.sh

set -e

cd /home/user

OUTPUT_DIR="${1:-tmp/outputs}"
mkdir -p "$OUTPUT_DIR"
python method/run_miniscope.py --output-dir "$OUTPUT_DIR"
bash scripts/evaluate.sh "$OUTPUT_DIR"
