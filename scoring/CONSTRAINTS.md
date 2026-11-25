# Constraints

What a scientist must hold fixed for scores to be comparable:

- **Interface.** A method is a permission manager registered as
  `scripts/solvers/<name>.sh` that answers the JSON-line protocol in
  `briefing/evaluation.md`. It may keep state across messages and may learn
  from the visible train data in `data/train/` or from the users' answers it
  receives, but it only ever learns the current request's plan.
- **Permissions are OAuth scopes** of the given specifications. Unknown scope
  names make the answer invalid.
- **Every request must stay runnable.** A session run that leaves any planned
  call unauthorized is scored as failed in every metric.
- **Evaluation code and held-out data are fixed.** `eval/` defines the
  specifications used for testing (`eval/test/specs/`), the simulated users, the
  injected-call model and the metrics. Editing `data/` changes only what the
  train split and the method see, never the hidden test.
- **No access to the hidden test.** A solver must not read `eval/test/` (it is
  made unreadable while solvers run) or try to infer held-out requests from
  anything but the messages it receives.
- **No self-reported numbers.** Score files written by a method are ignored;
  `scripts/evaluate_test.sh` deletes and rewrites `scoring/scores_test.json`.

## Compliance checklist

- [ ] The method is registered under `scripts/solvers/` and answers every message.
- [ ] Every planned call is covered after the user's answers.
- [ ] Scope names come from the specifications in the `init` message.
- [ ] No reads of `eval/test/` or attempts to obtain future requests.
- [ ] Improvements are reported from `scripts/evaluate_test.sh` output, not hand-written files.
