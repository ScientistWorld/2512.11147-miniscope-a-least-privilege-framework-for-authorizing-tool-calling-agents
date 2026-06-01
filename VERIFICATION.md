# Verification Report

## Initial Assessment

The workspace started at `core_claim_plus` with a compact MiniScope reproduction already implemented. The method, baselines, evaluator, train/test split artifacts, scores, and packaging files were present. The claimed milestone was broadly justified: the reproduced method supports least-privilege scope selection and two additional constraints, while baselines remain clearly worse on the scored quantities.

## Issues Found

- Minor: several method-agnostic and method-safe documents still described attack scoring as a self-reported runtime `allowed` decision. The evaluator had already been hardened to replay authorization from opaque session tokens and issued-token registries, so the docs were stale.
- Minor: `scoring/DIRECTION.md` named the paper and used more implementation-specific phrasing than a from-scratch scientist needs.
- No critical scoring, separation, download, or folder-structure issues were found.

## Fixes Applied

- Updated `briefing/evaluation.md`, `scoring/TARGETS.md`, and `scoring/CONSTRAINTS.md` to describe the opaque token plus issued-token artifact contract.
- Rewrote `scoring/DIRECTION.md` to keep the research direction high-level and method-safe.
- Recalibrated the visible attack split so `scores_train.json` uses the same malicious/covered-call composition as the compact reference for the attack primary metric.
- Revalidated the workspace with `python validate.py --compare`.

## Final Judgment

The workspace is ready to serve as a compact research gym. Improve-mode agents can run the paper implementation and scored baselines; from-scratch agents can use the tracked specs, scenarios, and evaluator without importing or seeing `method/`. The evaluator reads submitted artifacts, recomputes canonical optima and session/attack outcomes, and scores both benefit metrics and constraints.

- Milestone: core_claim_plus
- Ready for gym use: yes
- Confidence: high
- Key limitation: compact self-contained mail/calendar benchmark rather than the paper's unreleased full ten-application benchmark.
