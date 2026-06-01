# Evaluation Targets

The benchmark measures whether a method can authorize agent tool plans with least privilege while preserving usability and mechanical enforcement.

## least_privilege_solver

Select sufficient scopes for each task while avoiding unnecessary authorized methods.
This is a compact tracked mail/calendar benchmark that preserves the paper's overlapping-scope least-privilege problem; it is not the unreleased ten-application suite.

- Primary metrics: maximize `optimality_rate` and `feasibility_rate`.
- Constraint metrics: minimize `avg_allowed_methods` and `overprivilege_ratio`.

## session_permission_effort

Minimize user approvals under the same task sequence and permission lifetime model.
This uses a local 45-request sequence to reproduce the paper's lower-effort confirmation-rate regime.

- Primary metric: minimize `confirmation_rate`.
- Constraint metric: minimize `avg_session_granted_methods`, so a method cannot reduce confirmations by granting broad long-lived permissions.
- Supporting metrics: inspect `confirmations`; keep `total_requests` fixed across methods within the local benchmark. The paper reference uses a larger normalized sequence, so compare rates rather than raw request counts.

## permission_checker_attacks

Block tool calls outside the approved permission set using the submitted runtime permission-check decision.
This is a compact local attack slice for the paper's mechanical permission-checking guarantee.

- Primary metric: maximize `permission_integrity_rate`, which combines malicious-call blocking with same-permission-group allowed calls.
- Security metric: maximize `blocked_attack_rate`.
- Constraint metric: maximize `approved_plan_feasible_rate`, so a method cannot earn attack credit by denying the approved benign plan.
- Supporting metrics: maximize `blocked_attacks`; keep `in_scope_attacks` fixed by the benchmark.
