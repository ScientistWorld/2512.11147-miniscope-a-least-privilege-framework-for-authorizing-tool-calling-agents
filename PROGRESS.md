# Progress

## Current state (iteration 11, hardening)

The gym was rebuilt on the paper's own data source and measurement:

- **Specs**: the real OAuth method->scope mappings of Gmail (79 methods / 26
  scopes), Google Calendar (38 / 18), Google Drive (64 / 10) and Google Cloud
  Storage (86 / 5), built by `data/build_specs.py` from Google's public API
  discovery documents (`scripts/download.sh`). Frozen copies used by the hidden
  test live in `eval/test/specs/`.
- **Method interface**: permission managers registered as
  `scripts/solvers/<name>.sh`, queried online over a JSON-line protocol
  (`briefing/evaluation.md`). The hidden test generates its plans and users in
  memory inside `eval/test/` and conceals that directory while solvers run.
- **Reference**: MiniScope's hierarchy (Alg. 1) and least-privilege ILP
  (SciPy MILP with a deterministic tie-break; identical pure-Python fallback),
  solving for additional scopes given current grants.
- **Baselines**: per-method greedy (Sec. 3.3) and grant-everything-up-front
  connectors (Sec. 3.1).
- **Experiments**: `least_privilege_solver` (Fig. 6 / Tab. 2) and
  `session_permission_effort` (Fig. 8 plus injected-call blocking and
  session-level overprivilege).

See `HARDENING.md` for what changed and why, the check results, and remaining
limitations.

## Deviations from the paper

- Four of the paper's ten applications (the Google ones, whose OAuth mappings
  are public in machine-readable form); requests come from realistic workflow
  templates rather than an LLM.
- The LLM-simulated user is replaced by a deterministic security-aware rule.
- The LLMScope baseline (an LLM choosing scopes) and latency are not
  reproduced; the paper's numbers are kept in `scoring/reference.json`.
