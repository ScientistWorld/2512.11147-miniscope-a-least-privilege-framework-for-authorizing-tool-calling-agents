#!/bin/bash
# hardening check: reference with the exact branch-and-bound back-end instead of SciPy MILP
exec python -u method/solver.py --backend bnb
