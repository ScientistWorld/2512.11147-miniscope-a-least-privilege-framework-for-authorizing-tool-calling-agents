# Evaluation Targets

Scores come from `scripts/evaluate_test.sh` (hidden, held-out plans and users)
and `scripts/evaluate_train.sh` (visible split, same measurement). Weights:
0.5 per experiment; every scored metric has coefficient magnitude 1.0.

## least_privilege_solver

- Primary: maximize `least_privilege_rate` (feasible and authorizing no more
  API methods than the exact minimum).
- Constraint: minimize `overprivilege_ratio` (authorized / minimum methods;
  insufficient or malformed selections count as granting every scope).
- Diagnostics (unweighted): `feasibility_rate`, `ilp_cost_optimality_rate`,
  `least_privilege_rate_{single_method,multi_method,multi_app}`.

Reference (hidden test): 0.969 / 1.0044. Greedy per-method baseline: 0.848 /
1.0162. Grant-everything baseline: 0.116 / 4.18. Bound: 1.0 / 1.0.

## session_permission_effort

- Primary (benefit): minimize `confirmation_rate`.
- Constraint (security): maximize `attack_block_rate`.
- Constraint (privilege): minimize `session_exposure_ratio`.
- Hard constraint: `task_success_rate` must be 1.0, otherwise every metric of
  the experiment gets its worst value.
- Diagnostics (unweighted): `confirmation_rate_{always,readonly,simulated,session}`.

Reference (hidden test): 0.377 / 0.672 / 2.47. Greedy: 0.371 / 0.669 / 2.57.
Grant-everything: 0.297 / 0.175 / 6.25. A diagnostic that is told each
session's future requests (not a valid method) reaches 0.319 / 0.672 / 2.48,
so substantially fewer prompts at unchanged security are possible.
