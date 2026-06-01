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

## Stop Justification
- Current packaged reproduction supports the core MiniScope claim and exercises it on additional single-service, cross-service, session-effort, and runtime-check settings.
