# Constraints

Future methods must use the same tracked service specs in `data/specs/` and scenarios in `data/scenarios/` when reporting comparable scores.

The evaluator scores JSON artifacts written by a method. It must not be modified to import or special-case the method. Improvements should come from better permission selection or permission-model logic, not from changing the data, hiding methods, or weakening feasibility checks.

The central security constraint is that selected scopes must be sufficient for the requested plan while avoiding extra authorized methods where a lower-cost feasible scope set exists.

## Compliance Checklist

- [ ] Uses the tracked specs in `data/specs/`.
- [ ] Uses the tracked scenarios in `data/scenarios/`.
- [ ] Emits JSON artifacts consumed by `scripts/evaluate.sh`.
- [ ] Emits an explicit runtime `allowed` decision for each attack-check case.
- [ ] Does not modify evaluation logic to special-case a method.
- [ ] Does not mark unauthorized calls as blocked unless the submitted scopes actually exclude them.
