#!/bin/bash
# Hidden test: score every permission manager on disk on held-out data.
#
# Usage:
#   bash scripts/evaluate_test.sh          (no arguments)
#
# Every scripts/solvers/<name>.sh is started as a subprocess and answers the
# JSON-line protocol in briefing/evaluation.md. Held-out plans and users are
# generated in memory inside eval/test/; the solver never sees them on disk.
# Writes scoring/scores_test.json (deleted first) with every solver and both
# experiments; a solver that fails gets the worst value in every metric.

set -e

cd /home/user

mkdir -p scoring
python eval/test/evaluate.py
