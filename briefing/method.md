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
