# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-01 00:00] - core_claim
- Implemented MiniScope hierarchy reconstruction from OAuth-style scope mappings.
- Implemented the paper's least-privilege binary optimization with a SciPy MILP solver and exact enumeration fallback.
- Packaged method, baseline, evaluation, scoring, and container scripts.
- Reproduced the core claim on compact mail/calendar specs: feasible and optimal scope selection, session confirmation reduction, and blocking of out-of-plan tool calls.

### [2026-06-01 00:00] - core_claim_plus
- Audited continuation workspace and fixed baseline scoring so compatible non-MiniScope artifacts are evaluated.
- Hardened attack evaluation to recompute allowed calls from submitted scopes and service specs instead of trusting artifact booleans.
- Added the greedy baseline to the end-to-end reproduction and validated MiniScope against it.

## Stop Justification
- Completed at milestone `core_claim_plus`.
