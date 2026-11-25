#!/bin/bash
# Baseline: connector-style initial confirmation of every scope (paper Sec. 3.1).
exec python -u baseline/grant_all_solver.py "$@"
