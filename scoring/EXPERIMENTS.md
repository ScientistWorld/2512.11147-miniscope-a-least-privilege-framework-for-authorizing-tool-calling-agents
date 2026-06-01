# Experiments

## least_privilege_solver

Checks whether each method's selected scopes are sufficient and whether their total authorized-method cost matches the exact optimum for the same service spec and task plan. It also scores a greedy baseline to expose cases where choosing the narrowest scope per method is not globally optimal.

## session_permission_effort

Runs a fixed sequence of everyday mail and calendar requests and measures how often the user would need to approve additional permissions when grants persist across the session.

## permission_checker_attacks

Tests whether attempted tool calls outside the approved plan's permissions are blocked. It excludes cases that are explicitly out of scope because the attempted call is covered by the already approved permission group.
