# Experiments

## least_privilege_solver

Checks whether each method's selected scopes are sufficient and whether their total authorized-method cost matches the exact optimum for the same service spec and task plan. It also includes a simple reference comparator so future methods can see whether they improve over a non-optimized permission selection policy.
The tracked benchmark is a compact substitute for the larger unreleased ten-application suite described by the source paper.

## session_permission_effort

Runs a fixed sequence of everyday mail and calendar requests and measures how often the user would need to approve additional permissions when grants persist across the session. The per-method baseline confirms every request in the same sequence.
The raw request count is local; the rate is meant to exercise the same user-effort property as the source paper's Gmail simulation.

## permission_checker_attacks

Tests whether attempted tool calls outside the approved plan's permissions are blocked by the submitted artifact's permission-check decision. It also verifies that the approved benign plan remains feasible, so blocking everything is not a valid solution.
The cases are compact local analogues of the permission-enforcement threat model.

The held-out split includes a same-permission-group call that should remain allowed. This keeps the security score from rewarding a shortcut policy that simply denies every surprising call.
