#!/bin/bash
# hardening check: weaker variant, ILP with unit scope cost (cost model removed)
exec python -u method/solver.py --cost unit
