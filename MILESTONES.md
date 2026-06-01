# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-01 03:48] - none
- Read the MiniScope paper markdown and identified the core algorithm: OAuth scope hierarchy reconstruction plus ILP least-privilege scope selection.

### [2026-06-01 03:48] - method_runs
- Implemented the paper's hierarchy construction, ILP formulation, session permission model, and permission checker.
- Ran `scripts/reproduce.sh` locally on tracked OAuth-like mail and calendar scenarios.

### [2026-06-01 03:48] - core_claim
- The MiniScope implementation achieved 100% feasibility and 100% optimality on the least-privilege benchmark.
- A per-method greedy baseline remained feasible but was overprivileged, showing the non-trivial multi-path scope case described in the paper.

### [2026-06-01 03:48] - core_claim_plus
- Added session confirmation and unauthorized-tool-call experiments.
- MiniScope blocked all in-scope unauthorized calls and reduced confirmation rate to 40% on the fixed session sequence.

### [2026-06-01 04:00] - core_claim_plus
- Audited the continuation workspace and confirmed the implementation is the paper's actual MiniScope computation rather than a surrogate.
- Fixed `scoring/reference.json` to remove inferred baseline values that were not exact paper-reported numbers.
- Re-ran `scripts/reproduce.sh` and `python validate.py --compare`; validation passed.

## Stop Justification
