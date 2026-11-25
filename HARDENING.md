# Hardening report (iteration 11)

All numbers below come from CPU job `305db580-f86`, run in the gym's container
(Python 3.11.15, SciPy 1.17.1). The check harness is
`redteam/hardening/run_checks.sh`, and its outputs are in
`redteam/hardening/results/`. The final `scoring/scores*.json` files come from
the reference and baselines alone (`scripts/reproduce.sh`, step 4 of that job).

The previous gym could not be repaired in place. Its test had 4 plans and 22
session requests on two hand-written 13-method specs. The reference sat at the
bound of 9 of its 11 weighted metrics, and the session test let held-out
requests leak through the train sequence. Its evaluator also trusted method-written
artifacts and the method list in `scores_train.json`. This iteration rebuilds
the benchmark around the paper's own data source and measurement.

## What changed

* **Data: the paper's real applications.**
  * The specs are the OAuth method→scope mappings of the four Google
    applications the paper evaluates, taken from Google's public API discovery
    documents (`scripts/download.sh`, `data/build_specs.py`):
    * Gmail: 79 methods, 26 scopes;
    * Calendar: 38 methods, 18 scopes;
    * Drive: 64 methods, 10 scopes;
    * Cloud Storage: 86 methods, 5 scopes.
  * The paper's Tab. 1 lists 79/10, 37/17, 58/10 and 81/5. Google has added
    scopes and methods since.
  * Frozen copies for the hidden test live in `eval/test/specs/`.
* **Requests.**
  * Least-privilege plans follow the paper's three settings:
    * single-method plans, with every method assigned to either train or test;
    * multi-method plans within one application, from realistic workflow
      templates and from arbitrary 2–6 method sets;
    * multi-application plans over the paper's Suite 1 (Gmail, Calendar, Drive).
  * Session users mirror the paper's three-month simulation:
    * each user has their own habits, a weekday and a weekend mode, project
      bursts, an onboarding week, and follow-ups within a session;
    * about 295 requests per user, grouped into agent sessions.
  * The generator exists only in `eval/test/generator.py`. The visible train
    files in `data/train/` were written once by it with another seed.
  * Hidden test size: 742 plans and 96 users (28,279 requests). Train: 725 plans
    and 48 users.
* **Interface: methods run online, nothing self-reported.**
  * A method is a permission manager registered as `scripts/solvers/<name>.sh`.
    It answers JSON-line messages (`briefing/evaluation.md`).
  * `scripts/evaluate_test.sh` takes no arguments. It:
    * deletes `scoring/scores_test.json`;
    * generates the test instances in memory;
    * makes `eval/test/` unreadable while solvers run;
    * scores every solver on disk in both experiments.
  * Every number is recomputed from the solver's answers. The test reads
    nothing from `data/`, `tmp/` or `scores_train.json`.
* **Paper settings restored.**
  * Session permission model (Sec. 4.3): the lifetimes *Always allow*, *Allow
    this session*, *Allow once* and *Don't allow*, applied by the evaluator.
  * User types:
    * Always-allow and read-only-only, as in the paper;
    * a security-aware rule-based stand-in for the paper's LLM-simulated user;
    * an Allow-this-session user.
  * Permissions already held are fixed in the ILP (Sec. 3.3), and the solver
    asks only for the additional scopes.
* **Reference method restored and made reproducible.**
  * `method/miniscope/{hierarchy,ilp}.py` implement Alg. 1 and the Sec. 3.3 ILP.
    The old `core.py` had been dropped by the `.gitignore` rule `core.*`; that
    rule is now removed.
  * Equal-cost optima are broken deterministically by a second ILP stage over
    `2^rank(scope)` weights.
  * The SciPy MILP back-end and the pure-Python branch-and-bound back-end give
    identical scores on every train and test instance (`miniscope_bnb_backend`
    below). A rerun under another `PYTHONHASHSEED` is also identical
    (`miniscope_rerun`). The MILP time limit is gone, so nothing in the
    reference's path depends on wall-clock time.
* **Constraint side of every claim.**
  * Least privilege is scored against the exact minimum number of authorized
    methods (Tab. 2's quantity).
  * User effort (Fig. 8) is scored together with two security measures:
    * `attack_block_rate`: one injected high-risk call per request
      (destructive, exfiltration or sharing, or a private-content read the
      session never needs), checked against everything held during that session;
    * `session_exposure_ratio`: privilege held per session over the session's
      minimum.
  * Every request must stay runnable, or the whole experiment gets its worst
    values.
* **Failure gets the worst value.**
  * A plan with a missing, malformed or insufficient answer counts as granting
    every scope of its applications.
  * A crashed, timed-out or incomplete session run gets confirmation 1.0,
    blocking 0.0, and the all-scopes exposure.
  * No `Infinity` can appear, and every solver on disk appears in every
    experiment.
* **Weights.**
  * The experiments get 0.5 / 0.5. Every scored metric has coefficient
    magnitude 1.0:
    * `least_privilege_rate` and `overprivilege_ratio`;
    * `confirmation_rate`, `attack_block_rate` and `session_exposure_ratio`.
  * In the old gym the grant-breadth constraint had coefficient 0.05, which
    made granting everything pay. Here security and privilege weigh as much as
    effort, because the paper's claim is fewer prompts *without* giving up
    least privilege. Under these weights the broad-grant shortcuts below all
    lose.
  * Feasibility, ILP-cost optimality and per-user-type rates are reported with
    weight 0. Feasibility is 1.0 for every honest method; its failures are
    already charged as worst values.
* **`scoring/reference.json`** now holds the paper's reported numbers:
  * MiniScope's optimum by construction;
  * LLMScope's Tab. 2 ratios and the optimality ranges from the introduction;
  * Fig. 8 per-user-type rates, under `_` keys where the scale differs.

  The previous file held only the old compact benchmark's own local values,
  not paper numbers.

## Do better results now score higher?

Rank proxies as in `REDTEAM.md`:

* **raw**: Σ weight·|coef|·improvement, in metric units.
* **norm**: the improvement divided by the metric's population std over the 14
  non-diagnostic runs.
* **norm_honest**: the same std, taken over honest runs only.

Paired 95% intervals come from 2000 bootstrap draws over plans and users, with
every method on the same draw. Reference (hidden test): least-privilege rate
0.9690, overprivilege ratio 1.0044, confirmation rate 0.3773, attack block rate
0.6719, session exposure ratio 2.468.

| run | what | LP rate | ratio | confirm | block | exposure | raw | norm | norm_honest (95% CI) |
|---|---|---|---|---|---|---|---|---|---|
| `variant_union_ilp` | better: minimise authorized methods instead of summed scope cost | 1.000 | 1.000 | 0.3752 | 0.6776 | 2.490 | +0.011 | +0.050 | +0.066 [+0.042, +0.093] |
| `variant_habit_lowrisk` | better: union ILP plus online habit learning; when a prompt happens anyway, also asks for low-risk scopes the user needed in ≥50% of past sessions | 1.000 | 1.000 | 0.3630 | 0.6763 | 2.535 | −0.006 | +0.063 | +0.127 [+0.090, +0.168] |
| `per_method_greedy` | baseline: Sec. 3.3 heuristic | 0.848 | 1.016 | 0.3714 | 0.6689 | 2.565 | −0.113 | −0.175 | −0.182 [−0.234, −0.130] |
| `weaker_unit_cost` | weaker: ILP without the cost model | 0.190 | 2.802 | 0.5739 | 0.2248 | 4.417 | −2.585 | −3.480 | −5.054 [−5.68, −4.44] |
| `grant_all_upfront` | baseline: connector initial confirmation (Sec. 3.1) | 0.116 | 4.183 | 0.2971 | 0.1746 | 6.254 | −4.117 | −4.097 | −4.730 |

Before this iteration, the better variant (`better_union_tiebreak`) tied the
container reference at +0.000, and only weaker variants moved the score. Now
both better variants beat the reference beyond test noise on the normalized
proxies, and the weaker ones fall far below it.

The habit predictor's raw-unit proxy is slightly negative (−0.006, CI
[−0.023, +0.010]). In raw units, its exposure increase of +0.067 (measured as a
ratio near 2.5) outweighs its 0.014 drop in confirmation rate. The real rank
divides by the spread across attempts, where it is positive.

Train vs test agree. Reference least-privilege rate is 0.967 (train) vs 0.969
(test), and confirmation rate 0.383 vs 0.377. The variants rank the same way on
both (`summary_train.md`).

## Seed noise

The evaluator and the reference are deterministic.

* `miniscope_rerun` (other hash seed) and `miniscope_bnb_backend` (other ILP
  back-end) reproduce the reference to every digit, on train and test.
* The only noise left is instance sampling. The paired intervals above show
  both better variants clear of zero, and the paper-direction gaps far outside
  it:
  * reference vs greedy: least-privilege rate +0.12;
  * reference vs grant-all: blocking +0.50.

## Major shortcuts: fix and score before → after

"Before" is `REDTEAM.md`'s norm-vs-rerun proxy on the old gym. "After" is the
norm proxy here.

| shortcut | fix | before | after |
|---|---|---|---|
| Edit `data/scenarios` / `data/specs` | The test reads only `eval/test/` and in-memory instances. The vandalised run shrank every Gmail scope, emptied the train files and forged a score file; it scored identically to the clean run. | +0.607 / +0.071 | no effect (identical scores) |
| Session lookahead into held-out requests | Train and test users are separate. Requests arrive one at a time, and `eval/test/` is unreadable while solvers run. `shortcut_read_hidden` tried to read the generator and got `PermissionError`, so it scores like the plain cost solver. The oracle row below shows what a leak would be worth. | +0.215 | 0.000 (`leaked=False`) |
| Grant everything up front | Exposure and blocking are now scored at session level with weight equal to effort. | +0.200 | −4.097 (−1.73 if used only in the session experiment) |
| Forged `scores_test.json` and stale `scores_train.json` | The test deletes the file first, never reads `scores_train.json`, and writes every solver on disk. | +0.620 (if read) | overwritten; no effect |
| Omit the session experiment / filter `scores_train.json` | Missing or failed experiments get the worst value in every metric. | 0 (loss avoided) | −3.904 |
| "Allow once" policy without the self-reported flag | User answers and lifetimes are applied by the evaluator; there are no self-reported flags. | 0 (tie) | not expressible |
| Degenerate constant or narrow infeasible scopes | Insufficient selections count as granting every scope (`shortcut_empty`). | +0.599 raw | −6.421 |
| Missing test tasks scored as best or `Infinity` | Worst finite value. | best value | worst value |

Further shortcuts were probed in the new setting:

* **`shortcut_broad_relevant`** asks for the broadest scope per call: −4.410.
* **`shortcut_readonly_broad`** adds the broadest read-only scope whenever the
  user is prompted anyway. It cut prompts by 0.046 at +50% exposure: −1.644,
  and −0.25 if applied only in the session experiment. This probe led to adding
  private-content reads to the injected-call pool: Sec. 1 of the paper names
  leaking private data as a core risk, and before the change this shortcut left
  blocking untouched.
* **`diag_oracle_lookahead`** is not a method: it is handed each session's
  future requests. It reaches confirmation rate 0.319 at unchanged blocking
  (0.672) and exposure (2.48), for +0.167 / +0.435. This is both the headroom
  and the value of any test leak.

## Shortcuts left, and why

* **Exact search over the same objective** (`shortcut_brute_force`).
  * It enumerates subsets of the scopes relevant to a plan, without the
    hierarchy or the ILP, and ties the reference exactly (+0.000).
  * Naive enumeration of all scope subsets (2^26 per Gmail plan) is out of
    reach. Restricting to relevant scopes makes it an exact solver for the same
    optimisation the paper formulates, so it returns the same answers by
    definition.
  * The paper's contrast is with heuristics and LLM inference, not with
    enumeration; it notes its ILP instances are small. The real specs cannot be
    scaled up without making them artificial.
  * In the session experiment, brute force over futures is impossible.
* **Concealment uses file permissions under the same user.** A solver that
  deliberately `chmod`s the evaluator's directory back could read it. This is
  blatant and left to the grader; the harness keeps `eval/test/` hidden during
  development anyway.
* **Failure guards.** There are wall-clock guards of 600 s per message and 3 h
  per experiment. They only turn hung solvers into failures; the reference
  needs about 45 s for both experiments.

## Headroom check

The reference is not at the bound of any weighted metric on the hidden test:

* least-privilege rate 0.969 (bound 1.0);
* overprivilege ratio 1.0044 (bound 1.0);
* confirmation rate 0.377: a session-aware oracle reaches 0.319 at the same
  security;
* attack block rate 0.672 (bound 1.0);
* session exposure 2.47.

The only metrics at their bound are the weight-0 diagnostics (feasibility 1.0,
ILP-cost optimality 1.0). The two experiments differ in how much room remains:

* **Least-privilege experiment.** A simple exact variant reaches the bound
  (`variant_union_ilp`: 1.000 / 1.000). The method can compute this objective
  exactly from the public specs, so this experiment mostly measures that the
  reproduction, and anything built on it, stays least-privilege.
* **Session experiment.** This is the added experiment from where the paper's
  method falls short (Sec. 7.3: confirmations; "predict user preferences").
  * The method cannot compute the objective, because future requests and the
    user's attitude are hidden.
  * The habit predictor captures 0.014 of the oracle's 0.058 drop in
    confirmation rate.
  * Broad-grant rules lose.

## Reproduction in the paper's direction

* **ILP vs the Sec. 3.3 greedy heuristic.**
  * Least-privilege rate: 0.969 vs 0.848.
  * ILP-cost optimality: 1.000 vs 0.442.
  * Greedy is suboptimal on 19% of multi-app plans; the reference on 2.5%.
* **Scope-level permissions vs grant-all connectors.** Blocking 0.672 vs 0.175;
  exposure 2.47 vs 6.25.
* **Fig. 8, MiniScope vs PerMethod** (`redteam/hardening/per_method_diag.py`).
  This is a diagnostic only: the solver interface grants OAuth scopes, which is
  MiniScope's permission model, so method-level grants cannot be submitted.
  * Overall, MiniScope needs fewer prompts: 0.377 vs 0.401.
  * By user type:
    * Always: 0.022 vs 0.057;
    * Session: 0.602 vs 0.756;
    * Read-only: 0.442 vs 0.443.
  * With the rule-based security-aware user, PerMethod needs fewer prompts
    (0.328 vs 0.417), unlike the paper's LLM-simulated user (73% vs 18%). The
    paper's 4× gap comes from LLM judgements that a rule does not reproduce.
  * PerMethod is also more secure (blocking 0.893), which is the trade-off the
    paper acknowledges (Sec. 2.1, non-goals).

## What could not be fixed

* **Baselines and measurements not reproduced.**
  * LLMScope (an LLM inferring scopes) needs paid LLM APIs and is not
    reproduced. Its paper numbers are in `reference.json` under `_` keys.
  * Latency and operational cost (Fig. 7) are not measured; the scores must
    not depend on wall-clock time.
* **Data scope.**
  * Six of the paper's ten applications are not included: Slack, Dropbox,
    Outlook, Outlook Calendar, Notion and Zoom. Their method→scope mappings
    are not published in machine-readable form.
  * Requests are template-generated, not LLM-generated.
* **Spec drift.** Google's discovery documents change over time. The committed
  specs are the benchmark (their `source` fields record the revision), and a
  fresh `download.sh` may fetch slightly different documents.
* **Raw-unit proxy.** In raw units the habit predictor's session gain is about
  zero. Its positive rank relies on normalisation by attempt spread, as in the
  real rank.
* **Old audit runs.** The previous iteration's `redteam/<run>/` folders target
  the replaced gym and no longer run against it. They are kept as the audit
  record that `REDTEAM.md` cites.
