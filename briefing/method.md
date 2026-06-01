# Method

MiniScope constructs a hierarchy over OAuth-style permission scopes. For each scope, it compares the set of methods authorized by that scope with every other scope. If one scope's method set is a strict subset of another, the broader scope is a candidate parent; the hierarchy keeps only the minimal such supersets as parents.

Given an execution plan, MiniScope groups requested methods by application and solves an integer linear program for each service. Each scope node has a binary decision variable. A selected scope covers a requested method if that method appears in the selected node's subtree. The objective minimizes the sum of selected scope costs, where cost is the number of API methods directly authorized by the scope. Previously granted permissions are fixed to selected, and the solver finds any additional permissions required.

The reproduction also includes the session permission model and permission checker. A session starts with no grants, applies mobile-style decisions (`always`, `session`, `once`, or `deny`) to newly requested scopes, issues a session token, and permits tool calls only when the token's scopes authorize the requested method.
