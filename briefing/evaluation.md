# Evaluation

The evaluator reads method artifacts from `tmp/outputs/*.json` and writes `scoring/scores.json`. It does not import from `method/`, so future approaches can be evaluated if they emit the same artifact shape.

The primary experiment is `least_privilege_solver`. For every canonical task in `data/scenarios/least_privilege_tasks.json`, evaluation independently computes the exact minimum-cost feasible scope set from `data/specs/` and compares the submitted scopes against that optimum. Metrics are feasibility rate, optimality rate, average authorized methods, and overprivilege ratio. Missing tasks or missing per-application scope selections receive no credit for that task.

The `session_permission_effort` experiment measures the fraction of requests that require a new user confirmation in the fixed sequence in `data/scenarios/session_sequence.json`. The evaluator recomputes newly effective grants from submitted session tokens and scopes, so self-reported totals are not trusted. The `permission_checker_attacks` experiment requires each attack artifact to include an opaque session token and an issued-token registry; evaluation replays authorization from those artifacts and checks that unauthorized calls are denied while the approved plan remains feasible.
