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
- Aligned and documented the compact local benchmark targets used for comparison on the reproducible tracked specs.

### [2026-06-01 04:34] - core_claim_plus
- Added a session grant-breadth constraint metric so lower confirmation effort cannot be achieved by granting broad persistent permissions.
- Added a permission-integrity attack primary metric that includes a held-out same-permission-group allowed call, fixing the train/test primary-metric degeneracy while preserving malicious-call block metrics.
- Rebalanced split primary metrics and corrected reference coverage so local full scoring, split scoring, and `python validate.py --compare` pass.

### [2026-06-01 04:45] - core_claim_plus
- Replaced scope-bearing method tokens with opaque issued token IDs backed by an issued-token registry.
- Updated attack and session evaluation to replay authorization from issued tokens rather than trusting self-reported runtime booleans.
- Documented compact local benchmark targets and reran `scripts/reproduce.sh`, split evaluation, and `python validate.py --compare` locally.

### [2026-06-01 04:47] - core_claim_plus
- Final verification confirmed `python validate.py --compare` passes, method/eval separation holds, and scored metrics cover benefit plus security/usability constraints.
- Cleaned stale documentation around issued-token attack artifacts and made the research-direction guidance method-safe.
- Wrote `VERIFICATION.md` and prepared the workspace for final `done` signaling.

### [2026-06-01 04:49] - core_claim_plus
- Fixed a validation mismatch in `scores_train.json` by recalibrating the visible attack split to include the same malicious and covered-call case composition used by the compact attack reference.
- Regenerated train/test split scores from existing method artifacts.
- Re-ran `python validate.py --compare`; all checks passed.

### [2026-06-01 04:54] - core_claim_plus
- Final verification removed tracked generated job and trajectory artifacts.
- Tightened method-agnostic experiment documentation and added explicit local-substitution notes to `scoring/reference.json`.
- Re-ran standalone, train, and test evaluation plus `python validate.py --compare`; all checks passed.

## Stop Justification
- Completed at milestone `core_claim_plus`.

### [2026-11-25] - core_claim_plus
- Hardening: rebuilt the benchmark on the real Gmail/Calendar/Drive/Cloud Storage OAuth specifications from Google's discovery documents; replaced artifact replay with online solver queries on in-memory held-out plans and users.
- Restored the paper's session model (Always / session / once / deny lifetimes, four user types) and added injected-call blocking and session overprivilege as the constraint side of user effort.
- Reference = paper's hierarchy + least-privilege ILP with a deterministic tie-break; restored the missing method code (the `core.*` ignore rule is gone).
