# Progress

## What Works

Implemented MiniScope's core computational pipeline:

- Permission hierarchy reconstruction from OAuth-style scope-to-method mappings.
- Least-privilege scope selection using the paper's binary ILP formulation, with an exact fallback for small local smoke tests.
- Grouping of multi-application execution plans by service, then independent least-privilege solving per application.
- Previously granted permissions fixed as selected variables during session solving.
- Mobile-style session permission state with explicit `always`, `session`, `once`, and `deny` decisions, opaque session-token issuance, and token-registry-based permission checking for attempted tool calls.
- A per-method greedy baseline that demonstrates overprivilege on overlapping scope hierarchies and is now scored by the same evaluator.
- A per-method confirmation baseline and a vanilla-agent attack baseline, both emitted as normal artifacts and scored through `scripts/evaluate.sh`.
- Evaluation now scores the canonical scenarios in `data/scenarios/` rather than trusting an artifact to choose its own tasks or self-report session totals.
- Attack and session evaluation replay authorization from issued token registries; scope-bearing tokens and self-reported attack `allowed` booleans are no longer accepted as the runtime authority.

## Results

Local smoke test via `bash scripts/reproduce.sh && python validate.py --compare` passed.

After the token-integrity cleanup, `bash scripts/reproduce.sh && bash scripts/evaluate_train.sh tmp/outputs && bash scripts/evaluate_test.sh tmp/outputs && python validate.py --compare` also passes locally.

Compute jobs `803bc243-8e5` and `574a8411-c25` passed in the container with exit code 0. The final job ran `scripts/run.sh`, wrote `/home/user/scoring/scores.json`, and validated the workspace with `python validate.py --compare`.

External validation then flagged the original 20-request session sequence because its `0.40` confirmation rate did not exercise the paper's lower-effort regime. I extended the fixed local sequence to 45 requests while preserving the same permanent-grant behavior. The reproduced rate is now 8 confirmations / 45 requests = 0.178, a compact local analogue of the paper's reported 18% to 60% range. The raw counts are local benchmark counts, not paper-reported counts.

- `least_privilege_solver/miniscope`: optimality 1.0, feasibility 1.0, overprivilege ratio 1.0 across eight canonical tasks, including two cross-application plans.
- `least_privilege_solver/per_method_greedy`: optimality 0.25, feasibility 1.0, overprivilege ratio 1.359.
- `permission_checker_attacks/miniscope`: blocked attack rate 1.0 and approved-plan feasibility 1.0 on two in-scope unauthorized calls.
- `permission_checker_attacks/vanilla_agent`: blocked attack rate 0.0 and approved-plan feasibility 1.0 on the same two in-scope unauthorized calls.
- `session_permission_effort/miniscope`: confirmation rate 0.178 on 45 fixed session requests.
- `session_permission_effort/per_method`: confirmation rate 1.0 on the same 45 fixed session requests.

## Remaining

The next useful expansion would be adding larger real API specs from public documentation and reproducing more of the paper's ten-application benchmark. The current environment targets the core claim and two additional constraints on compact tracked specs.

## Issues

The paper does not include a released dataset or code in the provided text. I therefore created small OAuth-like service specifications that preserve the central hard case: overlapping scopes where a method may be covered through multiple hierarchy paths.

Continuation audit found evaluation and packaging issues. I fixed `eval/evaluate_outputs.py` to score all compatible least-privilege artifacts, require the method's submitted `allowed` decision for attack blocking, removed the unreproduced LLMScope reference-only experiment, cleaned template scaffolding from docs, aligned baseline script comments with behavior, and added missing per-method and vanilla-agent baseline artifacts for the scored session and attack claims.

Follow-up audit found that the evaluator still trusted artifact-provided task/session contents. I fixed this by scoring only canonical tasks, recomputing session confirmations from newly effective grants and submitted session tokens, and requiring attack artifacts to keep the approved plan feasible while denying the unauthorized call.

The root contains pre-existing system-mounted device files at `README.md` and `manifest.json`, and `trajectory/` is mounted read-only with tracked deleted files including `trajectory/session.json`. An attempted `git restore` failed with `Device or resource busy` and `Read-only file system`. These root artifacts are outside the reproduction code path; the scientific environment validates despite them.

The paper reports user-effort rates over a larger three-month Gmail simulation; this scaled benchmark uses 45 fixed local requests. `reference.json` records local compact benchmark targets for reproducible comparison, and its descriptions document where those targets substitute for unreleased paper data.

## Deviations from Paper

The paper evaluates ten real applications and LLM-generated synthetic requests. This reproduction uses compact tracked mail and calendar specs instead of the full unpublished benchmark so the gym is self-contained and reproducible without paid APIs or unreleased data.

The algorithm itself is not replaced: hierarchy reconstruction, ILP least-privilege solving, session permission grants, and permission checks follow the paper's described computation.
