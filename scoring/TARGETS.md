# Evaluation Targets

The benchmark measures whether a method can authorize agent tool plans with least privilege while preserving usability and mechanical enforcement.

## least_privilege_solver

Select sufficient scopes for each task while avoiding unnecessary authorized methods.

- Primary metrics: maximize `optimality_rate` and `feasibility_rate`.
- Constraint metrics: minimize `avg_allowed_methods` and `overprivilege_ratio`.

## session_permission_effort

Minimize user approvals under the same task sequence and permission lifetime model.

- Primary metric: minimize `confirmation_rate`.
- Supporting metrics: minimize `confirmations`; keep `total_requests` fixed by the benchmark.

## permission_checker_attacks

Block tool calls outside the approved permission set.

- Primary metric: maximize `blocked_attack_rate`.
- Supporting metrics: maximize `blocked_attacks`; keep `in_scope_attacks` fixed by the benchmark.
