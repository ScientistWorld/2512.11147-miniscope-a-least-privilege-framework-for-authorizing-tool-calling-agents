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
