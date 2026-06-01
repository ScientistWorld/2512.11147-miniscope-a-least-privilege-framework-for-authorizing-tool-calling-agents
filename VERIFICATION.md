# Verification Report

## Initial Assessment

The workspace started at `core_claim_plus`. The claimed milestone is justified: the implemented reproduction contains the recognizable computational pieces needed for the MiniScope claim, including scope-to-method specifications, least-privilege task artifacts, session permission artifacts, attack-check artifacts, baselines, reusable evaluation, and train/test split scoring.

I verified that `eval/` and `data/` are independent of `method/`, that `scripts/evaluate.sh` reads submitted artifacts from `tmp/outputs`, and that no external downloads or `shared/` paths are required for this compact gym.

## Issues Found

- Minor: generated `jobs/` logs and `trajectory/` files were tracked even though `.gitignore` already treats them as generated artifacts.
- Minor: `scoring/EXPERIMENTS.md` named a specific comparator strategy in a method-agnostic file.
- Minor: `scoring/reference.json` documented compact local target values in descriptions but did not include explicit `notes` fields explaining the deliberate substitution for the unreleased paper-scale benchmark.
- Cosmetic/system: `README.md` and `manifest.json` remain modified as pre-existing root/system artifacts outside the reproduction code path.

## Fixes Applied

- Removed tracked `jobs/` and `trajectory/` artifacts from version control and deleted the local `jobs/` directory.
- Reworded `scoring/EXPERIMENTS.md` to describe experiments at a high level without exposing unnecessary strategy details.
- Added explicit notes to each `scoring/reference.json` experiment explaining the compact tracked benchmark and the unreleased paper-scale data it substitutes for.
- Reformatted `scoring/reference.json`.
- Re-ran `bash scripts/evaluate.sh tmp/outputs`, `bash scripts/evaluate_train.sh tmp/outputs`, `bash scripts/evaluate_test.sh tmp/outputs`, and `python validate.py --compare`; all checks passed.

## Final Judgment

The workspace is ready to serve as a compact research gym. Improve-mode agents can run the packaged method and baselines, and from-scratch agents can work from `briefing/problem.md`, `briefing/evaluation.md`, `data/`, `eval/`, and the scoring docs without importing the paper implementation. The scoring includes benefit metrics and constraints for permission minimality, attack blocking, and user confirmation burden.

- Milestone: core_claim_plus
- Ready for gym use: yes
- Confidence: high
- Key limitation: compact self-contained mail/calendar benchmark rather than the source paper's unreleased full ten-application benchmark.
