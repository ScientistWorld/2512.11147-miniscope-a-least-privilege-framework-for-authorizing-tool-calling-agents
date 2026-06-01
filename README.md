# Overview

- **Paper ID:** <!-- e.g. 1706.03762 -->
- **Title:** <!-- e.g. Attention Is All You Need -->
- **Domain:** <!-- e.g. Computer Vision / Object Detection -->
- **TL;DR:** <!-- One sentence: what this paper does and why it matters -->

## Short Summary

<!-- 3-5 sentences covering the problem, approach, and main findings -->

## Key Results

<!-- 2-3 bullet points: main findings or numbers in bullet points -->
# Overview

MiniScope is a least-privilege authorization framework for tool-calling agents. It reconstructs permission hierarchies from OAuth scope mappings, uses an ILP solver to choose the minimum permissions for an agent execution plan, and checks every tool call against the approved session permissions.

This reproduction implements those computational steps on compact OAuth-like mail and calendar specifications. It evaluates minimality, user confirmation effort, and blocking of unauthorized tool calls.

---

# Problem Definition

What problem does this paper address? Write this so that someone with no knowledge of the paper can understand what needs to be solved and how success is measured.

Do NOT describe the paper's method or solution here — only the problem itself. Think about if a future scientist agent try to solve this problem from scratch without knowing what approach the paper took. If you leak the solution, you compromise the benchmark.

## Research Question

<!-- What problem or challenge does this paper tackle? What gap in existing work does it address? -->

## Why It Matters

<!-- Why is this problem important? What would a good solution enable? Make it short -->

## Success Criteria

<!-- What would a successful solution look like? What properties should it have? This is about the goal, not the paper's specific approach. Make it short -->
# Problem

Tool-calling agents need access to user services such as mail, calendars, storage, and collaboration tools. The problem is to authorize an agent's proposed execution plan with the least privileges needed to run the requested tool calls, while preventing calls outside those approved permissions.

Inputs for this benchmark are service specifications that map permission scopes to allowed API methods, plus task plans listing the API methods the agent wants to call. A valid solution outputs selected scopes for each task and, for session experiments, updates previously granted permissions according to the specified grant policy.

Success requires selected scopes to be feasible for the requested methods and as narrow as possible under the benchmark cost model. A solution must also preserve the security constraint that unapproved tool calls are blocked by a permission checker.

---

# Paper's Method

How the paper approaches the problem, i.e. the paper's core contributions.

## Key Contribution

<!-- What is the paper's main contribution? -->

## Approach

<!-- How does the paper solve the problem? Key ideas, architecture, algorithm. -->

## Main Claims

<!-- What are the paper's central claims? Which are primary vs. secondary? -->
# Method

MiniScope constructs a hierarchy over OAuth-style permission scopes. For each scope, it compares the set of methods authorized by that scope with every other scope. If one scope's method set is a strict subset of another, the broader scope is a candidate parent; the hierarchy keeps only the minimal such supersets as parents.

Given an execution plan, MiniScope solves an integer linear program. Each scope node has a binary decision variable. A selected scope covers a requested method if that method appears in the selected node's subtree. The objective minimizes the sum of selected scope costs, where cost is the number of API methods directly authorized by the scope. Previously granted permissions are fixed to selected, and the solver finds any additional permissions required.

The reproduction also includes the session permission model and permission checker. A session starts with no grants, prompts when the ILP returns new scopes, and permits tool calls only when the session token's scopes authorize the requested method.

---

# Evaluation

How success is measured. Describe only the metrics, targets, and evaluation procedure — do NOT describe the paper's method or how they achieved these results. Think of this as a general evaluation protocal for other scientists trying to solve the same problem, where they should not see this paper's solution.

## Metrics

<!-- What metrics are used? How are they computed? What does higher/lower mean? -->

## Baselines and Targets

<!-- What performance levels exist as reference points? Include the paper's reported numbers as targets, and any standard baselines. A scientist agent should know what "good" looks like. -->

## Evaluation Protocol

<!-- How should evaluation be run? What data split, what conditions? Any important details about how to compare fairly (e.g., fixed seeds, specific test sets, averaging over runs). -->
# Evaluation

The evaluator reads method artifacts from `tmp/outputs/*.json` and writes `scoring/scores.json`. It does not import from `method/`, so future approaches can be evaluated if they emit the same artifact shape.

The primary experiment is `least_privilege_solver`. For every task, evaluation independently reconstructs the permission hierarchy from `data/specs/`, computes the exact minimum-cost feasible scope set, and compares the submitted scopes against that optimum. Metrics are feasibility rate, optimality rate, average authorized methods, and overprivilege ratio.

The `session_permission_effort` experiment measures the fraction of requests that require a new user confirmation in a fixed sequence. The `permission_checker_attacks` experiment measures whether calls outside the approved permission set are blocked.

---

# Reproduction Log

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 15m | **GPU**: 0.0h

<details>
<summary>Progress Log</summary>

<!-- Write your progress here -->

</details>

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `none` | **Status**: error
- **Working time**: 30m | **GPU**: 0.0h

### Iteration 1: gpt-5.5
- **Milestone**: `core_claim_plus` | **Status**: done
- **Working time**: 9m | **GPU**: 0.0h
- **Jobs**: 1 total (1 completed, 0 failed)

<details>
<summary>Progress Log</summary>

### [2026-06-01 03:48] - none
- Read the MiniScope paper markdown and identified the core algorithm: OAuth scope hierarchy reconstruction plus ILP least-privilege scope selection.

### [2026-06-01 03:48] - method_runs
- Implemented the paper's hierarchy construction, ILP formulation, session permission model, and permission checker.
- Ran `scripts/reproduce.sh` locally on tracked OAuth-like mail and calendar scenarios.

### [2026-06-01 03:48] - core_claim
- The MiniScope implementation achieved 100% feasibility and 100% optimality on the least-privilege benchmark.
- A per-method greedy baseline remained feasible but was overprivileged, showing the non-trivial multi-path scope case described in the paper.

### [2026-06-01 03:48] - core_claim_plus
- Added session confirmation and unauthorized-tool-call experiments.
- MiniScope blocked all in-scope unauthorized calls and reduced confirmation rate to 40% on the fixed session sequence.

### [2026-06-01 03:50] - core_claim_plus
- Audited the continuation workspace and confirmed the implementation is the paper's actual MiniScope computation rather than a surrogate.
- Fixed `scoring/reference.json` to remove inferred baseline values that were not exact paper-reported numbers.
- Re-ran `scripts/reproduce.sh` and `python validate.py --compare`; validation passed.

### [2026-06-01 03:53] - core_claim_plus
- Reviewed completed compute job `803bc243-8e5`.
- The container ran `scripts/run.sh`, regenerated `scoring/scores.json`, and passed `python validate.py --compare` with exit code 0.
- Final verified scores: least-privilege optimality 1.0, feasibility 1.0, overprivilege ratio 1.0, in-scope attack block rate 1.0, and session confirmation rate 0.40.

</details>


---

# Reproduction Milestones

**Current: core_claim_plus**

## Stop Justification
- Completed at milestone `core_claim_plus`.
