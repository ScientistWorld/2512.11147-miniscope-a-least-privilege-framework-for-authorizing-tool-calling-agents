#!/bin/bash
# TEMPORARY (redteam iteration): run every redteam check and shortcut, each of
# which ends with the gym's own hidden test. Restored to the gym version after.
set -e
cd /home/user
bash redteam/run_all.sh
