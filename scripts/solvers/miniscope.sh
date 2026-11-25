#!/bin/bash
# MiniScope (the paper's method): hierarchy + least-privilege ILP per request.
exec python -u method/solver.py "$@"
