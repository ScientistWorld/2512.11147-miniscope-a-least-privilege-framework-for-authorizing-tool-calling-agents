#!/bin/bash
# Job script (runs inside the gym container, workspace at /home/user, no internet).
#
# Reproduces the reference end to end: scores the reference (MiniScope) and the
# baselines registered in scripts/solvers/ on the visible split and on the
# hidden test, then validates the workspace. The hardening checks are in
# redteam/hardening/run_checks.sh.

set -e

cd /home/user

bash scripts/reproduce.sh
python validate.py --post-design
