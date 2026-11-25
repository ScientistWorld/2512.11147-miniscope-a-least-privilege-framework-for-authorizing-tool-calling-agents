#!/bin/bash
# Baseline: most restrictive scope per method (paper Sec. 3.3 heuristic).
exec python -u baseline/greedy_solver.py "$@"
