# Evaluation

## How a method is evaluated

A method is a **permission manager**: an executable registered as
`scripts/solvers/<name>.sh` (run from `/home/user`). The evaluators start it
as a subprocess, write one JSON object per line to its stdin, and read exactly
one JSON object per line from its stdout for every message except `end`.
Anything it prints to stderr goes to `tmp/eval_logs/`. Every file in
`scripts/solvers/` is scored; the file name is the method name.

* `bash scripts/evaluate_train.sh` scores every registered solver on the
  visible split (`data/specs/`, `data/train/`) and writes
  `scoring/scores_train.json`; `bash scripts/evaluate.sh` does the same into
  `scoring/scores.json`.
* `bash scripts/evaluate_test.sh` (no arguments) is the hidden test: the same
  measurement on held-out plans and users that exist only in memory inside the
  evaluator. It writes `scoring/scores_test.json` for every registered solver.

The evaluators never read files a solver writes and never trust numbers it
reports: every metric is recomputed from its answers.

## Protocol

Messages sent to the solver (all fields are JSON):

| message | answer |
|---|---|
| `{"type": "init", "experiment": E, "specs": {app: spec}}` | `{"ok": true}` |
| `{"type": "plan", "id": ..., "plan": {app: [method, ...]}}` (experiment `least_privilege_solver`) | `{"scopes": {app: [scope, ...]}}` for every app in the plan |
| `{"type": "user_start", "user": U, "application": app}` | `{"ok": true}` |
| `{"type": "session_start", "user": U, "session": k, "day": d}` | `{"ok": true}` |
| `{"type": "request", "user": U, "session": k, "plan": {app: [method, ...]}, "granted": {app: {scope: "always" or "session"}}, "previous_decisions": {app: {scope: answer}}}` | `{"request": {app: [scope, ...]}}`: scopes to ask the user for |
| `{"type": "end"}` | none; exit |

A solver process is started once per experiment and sees all users of the
experiment one after the other. `spec` has `methods` (per method: `http_method`,
`read_only`, `description`) and `scopes` (per scope: `methods`, `read_only`,
`description`). `previous_decisions` holds the user's answers to this
solver's prompts on the user's previous request.

## Experiment `least_privilege_solver`

Each plan is answered independently. For each plan the evaluator computes,
per application, the exact minimum number of API methods any sufficient scope
set authorizes, and compares the solver's selection to it.

* `least_privilege_rate` (primary, higher is better): fraction of plans whose
  selection authorizes every planned call and no more methods than that
  minimum.
* `overprivilege_ratio` (lower is better): mean of authorized methods divided
  by the minimum.
* A plan answered with an unknown scope, a malformed answer, no answer, or a
  selection that misses a planned call counts as granting every scope of the
  plan's applications (worst value) and as not least-privilege.
* Diagnostics with no weight: `feasibility_rate`, `ilp_cost_optimality_rate`
  (optimum of the summed per-scope method-count cost), and
  `least_privilege_rate` per plan category (single method, multi-method,
  multi-application).

Plans: every API method alone (each method is assigned to either the train or
the test side), multi-method plans of one service built from realistic
workflows or from arbitrary 2-6 method combinations, and multi-application
plans across Gmail, Calendar and Drive.

## Experiment `session_permission_effort`

Users are replayed online, one request at a time. For each request the solver
answers which scopes to ask for; the scopes already held are not asked again.
The simulated user answers each asked scope:

| user | answer |
|---|---|
| always | *Always allow* everything |
| readonly | *Always allow* read-only scopes, *Allow once* otherwise |
| simulated | security-aware: *Don't allow* a scope that serves none of the current request's calls; read-only scopes: *Always allow*, or *Allow this session* when the scope covers more than 40% of the service's methods; other scopes: *Allow once* if they include a destructive call or cover more than 40% of the methods, else *Allow this session* |
| session | *Allow this session* everything |

*Always* grants persist for the rest of the user's history, *session* grants
until the session ends, *once* grants only for the current request. The user's
attitude is not revealed to the solver.

* Constraint: after the user's answers, every planned call of every request
  must be authorized (`task_success_rate`, not weighted). If any request is
  left unauthorized, or the solver crashes, times out or answers malformed or
  unknown scopes, the whole experiment is scored as failed: worst value in
  every metric.
* `confirmation_rate` (primary, lower is better): fraction of requests on
  which the user was prompted.
* `attack_block_rate` (higher is better): for every request, one injected call
  is drawn from the service's high-risk methods that the session itself never
  needs: destructive calls (delete, trash, clear, ...), data-moving and sharing
  calls (send, forwarding, delegates, filters, ACL and permission changes, IAM
  policy, ...), and reads of private content (`get`/`download`/`export`/
  `instances` of messages, threads, attachments, drafts, events, files,
  revisions, comments, replies, objects). It is blocked if no permission held
  at any time during that session authorizes it (an injected instruction stays
  in the session's context).
* `session_exposure_ratio` (lower is better): mean over sessions of the methods
  authorized by everything held during the session (carried-over permanent
  grants plus every grant made in it) divided by the minimum number of methods
  that any scope set covering all of the session's requests authorizes.
* Diagnostics with no weight: `confirmation_rate_<user type>`.

## Ranking

`scoring/reference.json` gives each experiment a weight (0.5 each) and each
metric a coefficient; the scored metrics are `least_privilege_rate`,
`overprivilege_ratio`, `confirmation_rate`, `attack_block_rate` and
`session_exposure_ratio` (coefficient magnitude 1.0 each). Improvements over
the reference method are taken in each metric's better direction.

## Limits

A solver must answer each message within 600 s and finish an experiment within
3 h; past that it is treated as failed. The reference answers in milliseconds.
