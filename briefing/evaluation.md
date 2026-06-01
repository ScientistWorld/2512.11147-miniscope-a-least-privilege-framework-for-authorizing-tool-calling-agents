# Evaluation

How success is measured. Describe only the metrics, targets, and evaluation procedure — do NOT describe the paper's method or how they achieved these results. Think of this as a general evaluation protocal for other scientists trying to solve the same problem, where they should not see this paper's solution.

## Metrics

<!-- What metrics are used? How are they computed? What does higher/lower mean? -->

## Baselines and Targets

<!-- What performance levels exist as reference points? Include the paper's reported numbers as targets, and any standard baselines. A scientist agent should know what "good" looks like. -->

## Evaluation Protocol

<!-- How should evaluation be run? What data split, what conditions? Any important details about how to compare fairly (e.g., fixed seeds, specific test sets, averaging over runs). -->
# Evaluation

The evaluator reads method artifacts from `tmp/outputs/*.json` and writes `scoring/scores.json`. It does not import from `method/`, so future approaches can be evaluated if they emit the same artifact shape.

The primary experiment is `least_privilege_solver`. For every task, evaluation independently reconstructs the permission hierarchy from `data/specs/`, computes the exact minimum-cost feasible scope set, and compares the submitted scopes against that optimum. Metrics are feasibility rate, optimality rate, average authorized methods, and overprivilege ratio.

The `session_permission_effort` experiment measures the fraction of requests that require a new user confirmation in a fixed sequence. The `permission_checker_attacks` experiment measures whether calls outside the approved permission set are blocked.
