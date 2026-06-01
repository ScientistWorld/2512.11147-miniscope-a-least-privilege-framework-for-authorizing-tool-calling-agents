# Problem

Tool-calling agents need access to user services such as mail, calendars, storage, and collaboration tools. The problem is to authorize an agent's proposed execution plan with the least privileges needed to run the requested tool calls, while preventing calls outside those approved permissions.

Inputs for this benchmark are service specifications that map permission scopes to allowed API methods, plus task plans listing the API methods the agent wants to call. Plans may involve one service or multiple services; multi-service plans are solved independently per application and combined into one artifact. A valid solution outputs selected scopes for each task and, for session experiments, updates previously granted permissions according to the specified grant policy.

Success requires selected scopes to be feasible for the requested methods and as narrow as possible under the benchmark cost model. A solution must also preserve the security constraint that unapproved tool calls are blocked by a permission checker.
