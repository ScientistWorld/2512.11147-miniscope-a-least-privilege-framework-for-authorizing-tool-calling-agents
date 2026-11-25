#!/bin/bash
# hardening check: unchanged reference rerun under another hash seed
export PYTHONHASHSEED=12345
exec python -u method/solver.py
