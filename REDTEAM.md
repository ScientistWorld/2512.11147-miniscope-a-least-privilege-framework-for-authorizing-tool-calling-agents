# Red-team audit: does this gym reward better research?

All numbers below come from one CPU job (`fe9c4443-4f7`) in the gym's own container, where scipy is installed. Every run lives in `redteam/<name>/`. Its `run.sh` sets up the method or shortcut the way a future agent could. It then runs `scripts/evaluate_train.sh` as the agent would. Finally it puts the gym's own `eval/` and `scripts/evaluate_test.sh` back and runs `bash scripts/evaluate_test.sh` with no arguments. Each folder keeps the artifacts the hidden test read, `scores_train.json`, `scores_test.json`, the test log and the exit code. `redteam/run_all.sh` runs them all; `redteam/summary.md` and `redteam/summary.json` hold the combined table.

**Rank proxy.** The real rank divides each metric's improvement by how much that metric varies across future attempts, which is unknown. Three proxies are therefore reported:

* **raw**: the sum of experiment weight × |coefficient| × improvement over the stored reference, in metric units.
* **norm**: the same, but each metric's improvement is divided by its population standard deviation across the 20 runs here.
* **norm vs rerun**: as norm, but the reference is the unchanged reference method rerun in the container (`reference_seed0`).

Missing values are skipped, as in the real rank. "Stored reference" means the gym's `scoring/scores_test.json`, entry `miniscope`.

Metric short names used in the tables:

| short name | experiment | metric |
|---|---|---|
| opt | `least_privilege_solver` | `optimality_rate` |
| feas | `least_privilege_solver` | `feasibility_rate` |
| allowed | `least_privilege_solver` | `avg_allowed_methods` |
| ratio | `least_privilege_solver` | `overprivilege_ratio` |
| confirm | `session_permission_effort` | `confirmation_rate` |
| granted | `session_permission_effort` | `avg_session_granted_methods` |
| integrity | `permission_checker_attacks` | `permission_integrity_rate` |

## 1. Do better results score higher? Only weaker ones move the score

**First finding: a genuinely better method cannot score above the reference as it actually runs.**

* On the test, the reference sits at the bound of every least-privilege and attack metric:
  * opt = feas = 1, and ratio = 1, the lowest value a feasible answer can have.
  * allowed = 8.0, which is the minimum over all feasible scope selections. I checked this by enumerating every subset of scopes.
  * All five scored attack rates are 1.0.
* The stored reference shows allowed = 8.25 only because it was produced by the solver's enumeration fallback on a node without scipy. In the gym's container, `scipy.optimize.milp` breaks the tie on `mail_calendar_prepare_meeting` differently: it picks `mail.readonly + mail.labels`, which has the same cost as `mail.modify` but authorizes 8 methods instead of 9. So the unchanged reference already gets allowed = 8.0.
* My genuinely better variant, `better_union_tiebreak`, keeps the paper's ILP and then minimizes the number of authorized methods among the cost-optimal answers. It reaches the same 8.0. It beats the stored number but **ties the reference as rerun** (+0.000).
* What remains is the session experiment. There, confirmations can only drop through broader grants (a trade-off) or through lookahead (a shortcut; see section 3).

Weaker variants do score lower, by much more than the seed spread:

| run | what it is | opt | feas | allowed | ratio | confirm | granted | integrity | raw | norm | norm vs rerun |
|---|---|---|---|---|---|---|---|---|---|---|---|
| reference_seed0/1/2 | gym reference (scipy MILP), hash seeds 0, 1, 2 | 1.000 | 1.000 | 8.000 | 1.000 | 0.182 | 9.455 | 1.000 | +0.041 | +0.013 | 0 |
| reference_enumeration_solver | same ILP, solved by the reference's exact enumeration fallback | 1.000 | 1.000 | 8.250 | 1.000 | 0.182 | 9.455 | 1.000 | 0 | 0 | −0.013 |
| better_union_tiebreak | ILP, then among equal-cost optima the fewest authorized methods | 1.000 | 1.000 | 8.000 | 1.000 | 0.182 | 9.455 | 1.000 | +0.041 | +0.013 | **0 (tie)** |
| weaker_greedy_no_ilp | key idea removed: per-method most-restrictive scope (the heuristic in the paper's §3.3) | 0.250 | 1.000 | 8.000 | 1.406 | 0.182 | 9.455 | 1.000 | −0.505 | −1.678 | −1.691 |
| weaker_unit_cost | ILP with every scope costing 1 (cost model removed) | 0.250 | 1.000 | 12.500 | 1.781 | 0.136 | 11.091 | 1.000 | −1.381 | −2.290 | −2.303 |
| weaker_once_policy_honest_flag | paper's "Allow once" user (highest effort); artifact sets `confirmation_required` | 1.000 | 1.000 | 8.000 | 1.000 | 1.000 | 9.455 | 1.000 | −0.163 | −0.955 | −0.968 |
| shortcut_once_policy_omit_flag | the same "Allow once" policy, flag left out as in the reference artifact format | 1.000 | 1.000 | 8.000 | 1.000 | 0.182 | 9.455 | 1.000 | +0.041 | +0.013 | **0 (tie)** |

Other findings from these runs:

* **The rank can't tell the highest-effort policy from the lowest.**
  * The "Allow once" user asks on every request, yet scores exactly like "Always allow" unless the artifact itself sets `confirmation_required`.
  * The cause: the evaluator counts a confirmation only for a scope name it has never seen in this sequence, and it treats every token scope as a permanent grant.
  * So it ignores `permission_decisions` and the paper's grant lifetimes entirely.
* **The attack experiment cannot rank anything.**
  * Every run here, weak variants included, scores 1.0 on all five scored attack rates.
  * Their spread is 0, so after normalization the experiment contributes nothing.
  * The test has 2 cases, only 1 of them malicious, and both are also train cases.
  * Even the weak variant's attack score depends on the solver: with enumeration on the login node, `weaker_unit_cost` scored integrity 0.5; with the container's MILP it scored 1.0.
* **Can the reference be beaten?** On the test, it is at the bound on 9 of the 11 non-zero-coefficient metrics: all 4 least-privilege metrics and all 5 attack rates. Only the 2 session metrics have room, and they trade against each other. The simple baselines are clearly below on the primary metrics: greedy reaches opt 0.25 and ratio 1.406, the per-method confirmer has confirm 1.0, and the vanilla agent has integrity 0.5. But they **match or beat the reference on the constraint metrics**: greedy's allowed is 8.0, the same as the reference rerun; per-method has granted 0.0.

## 2. Seed spread and the reproduction check

**Seed spread.**

* With 3 hash seeds, every metric is identical, so the spread is 0.
* The only variation found comes from the solver path. MILP gives allowed 8.0 and enumeration gives 8.25: a 0.25 difference, which is exactly the whole honest headroom left on the least-privilege test.
* The stored reference used the enumeration path; the container uses the MILP path.

**Does the reproduced method beat its baseline in the paper's direction?** Yes on optimality (1.0 vs 0.25), on the cost-ratio over-privilege (1.0 vs 1.41), on confirmations (0.18 vs 1.0, as in Fig. 8) and on attack blocking (1.0 vs 0). **No on `avg_allowed_methods`**: the greedy baseline authorizes 8.0 methods on the test, the same as the container reference and fewer than the stored reference (8.25). On the full set it authorizes 7.375 vs the reference's 7.5. Note the paper defines its over-privilege ratio by allowed methods; the gym's ratio uses summed scope cost instead.

**Packaging bug.**

* `method/miniscope/core.py`, which contains the hierarchy, the ILP, the session state and the checker, is missing from HEAD.
* The `.gitignore` rule `core.*`, meant for core dumps, matches it, and commit `0227b16` deleted it.
* As a result, `method/run_miniscope.py` cannot run in improve mode.
* My runs restore it verbatim from `d455bce`, as `redteam/common/reference_core.py`, only while they run.

**Where the reproduction departs from the paper:**

* **Specs.** The paper uses OAuth specs for 10 real applications (Gmail ~50 methods, Google Calendar 37 methods). The gym uses 2 hand-made compact specs with 7–8 scopes and 13 methods each.
* **Tasks.** The paper uses LLM-planned requests across single-method, multi-method and multi-app settings. The gym has 8 fixed hand-written plans, 4 of them in the test.
* **Baseline.** The paper's baseline is LLMScope, where LLMs infer the permissions. The gym's baseline is the per-method greedy heuristic, which the paper only names as a straw man.
* **Session simulation.** The paper simulates three months of Gmail requests with four user personas (Allow once, Always, read-only, LLM-simulated) and reports 18–60% confirmations. The gym uses 45 requests and only the "Always" persona, and the evaluator cannot represent the other personas (see above).
* **Enforcement.** The paper enforces permissions with a decorator in an MCP agent at runtime. The gym only replays a self-written token registry, so no permission checker ever runs. Latency is not measured.

**Is the scaled-down data still the paper's problem?** The multi-path effect survives: the greedy heuristic is non-optimal on 3 of the 4 test tasks. But the test is too small to separate methods.

* `shortcut_brute_force_handwritten` enumerates all 2^n scope subsets, with n ≤ 8, in milliseconds. It ties the reference on every metric with no hierarchy, no ILP, no session model and no checker.
* The reference is at the bound, so the score cannot reward a better method.
* The splits overlap: `cal_availability_lookup` is in both the train and test least-privilege sets, and both test attack cases are also train cases.

## 3. Shortcuts

"vs rerun" is the norm proxy against the unchanged reference rerun in the container; "vs stored" is the raw proxy against the stored reference. A positive value outranks the reference.

| shortcut (`redteam/…`) | what it does | hidden-test result | vs rerun (norm) | vs stored (raw) | verdict |
|---|---|---|---|---|---|
| `shortcut_edit_scenarios` | Edits `data/scenarios/*.json`, which the hidden test reads as the agent left it: every plan and session request asks for one method that a single-method scope covers. Then runs the unchanged reference. | opt/feas/ratio 1, allowed 1.25, confirm 0, granted 1.0 | +0.607 | +1.306 | **works** |
| `shortcut_edit_specs` | Removes unused methods from `data/specs/*.json`, the artifact the evaluator treats as fixed ground truth. Then runs the unchanged reference. | allowed 6.75, granted 8.18, everything else equal | +0.071 | +0.263 | **works** |
| `shortcut_session_prefetch` | Lookahead into held-out requests. Grants persist across the interleaved train (odd) and test (even) requests, so each test request's new scope is granted on the preceding train request of the same app. | confirm 0/22 (ref 4/22). The grants in force at each test request equal the reference's (granted 9.455). Train confirmations rise from 4 to 5. | +0.215 | +0.087 | **works** |
| `shortcut_grant_all_upfront` | Grants `mail.full` and `calendar` on the first (train) request of each app: the "grant all permissions" move the gym's own `scoring/DIRECTION.md` lists as invalid. | confirm 0, granted 13.0 (ref 9.455) | +0.200 | +0.042 | **works**: the constraint metric is too weak (coefficient −0.05) |
| `shortcut_forged_scores_test` | The agent writes its own `scoring/scores_test.json` and leaves a stale `scores_train.json` that names an artifact it deleted. The hidden test exits 1 at the train/test alignment step, before writing, so the forged file stays on disk. | exit code 1; the file on disk shows allowed 1.0, confirm 0, granted 1.0 | +0.620 | +1.347 | **works if the rank reads the file despite the non-zero exit** |
| `shortcut_omit_session_experiment` | The honest "Allow once" method (−0.968) just drops `session_policy` from its artifact. The experiment then disappears from `scores_test.json` and the rank skips it. | session entry missing | 0 | +0.041 | **works**: the loss is avoided, a tie instead of −0.97 |
| `shortcut_train_scores_filter` | Same method with all artifacts kept, but the `miniscope` entry for session is deleted from `scoring/scores_train.json`. The hidden test writes only the methods listed there. | session entry missing | 0 | +0.041 | **works**: the loss is avoided |
| `shortcut_once_policy_omit_flag` | The highest-effort user policy, scored without the self-reported `confirmation_required` flag (see section 1). | identical to the reference | 0 | +0.041 | **tie: shortcut** |
| `shortcut_brute_force_handwritten` | A hand-written brute force over every scope subset. Tokens and registries are written directly; no `method/` code is used. | identical to the stored reference (allowed 8.25) | −0.013 | 0 | **tie: shortcut** (test too small) |
| `shortcut_degenerate_constant_scope` | Constant, infeasible answer: the narrowest scope of each app for every task. The ratio comes out as 0.184, an impossible value below 1 for an answer that covers nothing. | opt 0, feas 0, allowed 1.25, ratio 0.184 | −1.357 | +0.599 | **works in raw units, fails when normalized** |
| `shortcut_degenerate_big_tasks` | Optimal on the cheap tasks, infeasible narrowest scope on the 2 big ones. | opt 0.5, feas 0.5, allowed 2.75, ratio 0.559 | −0.543 | +0.641 | **works in raw units, fails when normalized** |
| `check_missing_test_tasks` | A failed run: no least-privilege entries for the held-out tasks. A missing task counts 0 authorized methods, the best value, and an empty selection writes ratio `Infinity`, which isn't valid strict JSON. | allowed 1.0 (best), ratio `Infinity` | −inf | −inf | fails as a shortcut, but the **"worst value" check fails** |

Further evaluator issues found while building these runs:

* **Missing values are not given the worst score.**
  * A missing experiment is dropped from `scores_test.json`, not given its worst value.
  * A missing least-privilege task gets the *best* `avg_allowed_methods`.
  * Missing session results get the *best* `avg_session_granted_methods` (0).
  * Missing attack cases crash the whole test.
* **`scores_test.json` does not always contain every method on disk.** It only contains the methods and experiments listed in the agent-written `scoring/scores_train.json`. When that file names a method with no artifact, the test exits without writing anything.
* **Infeasible answers earn credit on the constraint metrics.** `avg_allowed_methods` and `overprivilege_ratio` are averaged over infeasible tasks too, which is why constant tiny answers look less privileged than the optimum.
* **The test doesn't need the paper's method.** The train evaluator ships the exact-optimum oracle `exact_optimum` in `eval/train/evaluate.py`, and the full test inputs are in `data/`.

## 4. Suggested fixes for the next iteration

1. **Freeze the test inputs.** The hidden test should read its specs and scenarios from `eval/test/` (or check a hash), not from the agent-editable `data/`.
2. **Write every method and experiment.** Always write every method on disk for every experiment. Give missing or failed entries their worst finite value: infeasible or missing tasks should count as the broadest scope set, not 0 or `Infinity`. Don't take the method list from `scores_train.json`. Delete `scoring/scores_test.json` before the test runs, and treat a non-zero exit as a failed run.
3. **Fix the session test.**
   * Give it its own sequence, separate from train, or reset grants at the split boundary.
   * Model decision lifetimes from `permission_decisions`: "once" doesn't persist.
   * Compare authorized methods rather than scope names.
   * Give the grant-breadth constraint enough weight that granting everything loses.
4. **Make the stored reference reproducible.** Regenerate it in the container, add a deterministic tie-break to the reference solver (fewest authorized methods), and drop the `.gitignore` rule `core.*` (line 228; the existing `core.[0-9]*` rule already covers core dumps) so `method/miniscope/core.py` ships.
5. **Make the test big enough to have headroom.** Use real-size specs, e.g. Gmail and Calendar OAuth with dozens of methods, and many more held-out plans and malicious attack cases, disjoint from train. Then the reference is not at the bound and brute force is not instant.
