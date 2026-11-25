#!/bin/bash
# Job script (runs inside the gym container, workspace at /home/user, no internet).
#
# Hardening job: score the reference, the baselines and every check solver
# (better/weaker variants, shortcuts, back-end and hash-seed reruns, a
# diagnostic oracle) through the real hidden test, vandalise data/ and forge a
# score file to check the hidden test ignores them, then regenerate the
# reference scores (scripts/reproduce.sh) and validate.

set -e

cd /home/user

bash redteam/hardening/run_checks.sh
