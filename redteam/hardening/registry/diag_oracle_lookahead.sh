#!/bin/bash
# hardening check: diagnostic upper bound that reads the hidden future (not a valid method)
exec python -u redteam/hardening/solvers/variants.py oracle_lookahead
