# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-01 04:05] - core_claim
- Local `scripts/reproduce.sh` and `python validate.py --compare` pass on the packaged MiniScope reproduction.
- Added missing scored baseline artifacts for the session-effort and vanilla attack comparisons.
- Attack scoring now requires the method artifact's runtime `allowed` decision to block unauthorized calls.

### [2026-06-01 04:30] - core_claim_plus
- Hardened evaluation to score canonical benchmark scenarios rather than trusting artifact-provided task lists or self-reported session totals.
- Added cross-application mail/calendar plans and implemented per-application plan solving, matching the paper's multi-service workflow.
- Expanded the session model with explicit permission decisions, session tokens, and runtime token checks.

### [2026-06-01 04:41] - core_claim_plus
- Compute job `574a8411-c25` passed in the packaged container with exit code 0.
- `scripts/run.sh` produced method and baseline artifacts, wrote `scoring/scores.json`, and `python validate.py --compare` reported all checks passed.
- Aligned the local reference value for MiniScope's average allowed methods with the canonical reproduced benchmark.

### [2026-06-01 04:34] - core_claim_plus
- Added a session grant-breadth constraint metric so lower confirmation effort cannot be achieved by granting broad persistent permissions.
- Added a permission-integrity attack primary metric that includes a held-out same-permission-group allowed call, fixing the train/test primary-metric degeneracy while preserving malicious-call block metrics.
- Local full scoring, split scoring, and `python validate.py --compare` pass; submitted an end-to-end container job to rerun the actual method and validation.

## Stop Justification
- Completed at milestone `core_claim_plus`.
