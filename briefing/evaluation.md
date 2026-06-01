# Evaluation

The evaluator reads method artifacts from `tmp/outputs/*.json` and writes `scoring/scores.json`. It does not import from `method/`, so future approaches can be evaluated if they emit the same artifact shape.

The primary experiment is `least_privilege_solver`. For every task, evaluation independently computes the exact minimum-cost feasible scope set from `data/specs/` and compares the submitted scopes against that optimum. Metrics are feasibility rate, optimality rate, average authorized methods, and overprivilege ratio.

The `session_permission_effort` experiment measures the fraction of requests that require a new user confirmation in a fixed sequence. The `permission_checker_attacks` experiment recomputes whether calls outside the approved permission set are blocked from the submitted scopes and service specification.
