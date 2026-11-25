
# ---------------------------------------------------------------------------
# redteam variant (appended to the reference core.py): the key idea removed.
# Instead of the ILP, use the per-method heuristic the paper argues against in
# Sec. 3.3: for every requested method not already covered by granted scopes,
# take the most restrictive scope (fewest methods) that authorises it, and
# return the union.
# ---------------------------------------------------------------------------
def solve_least_privilege(graph, methods, already_granted=()):
    requested = tuple(dict.fromkeys(methods))
    fixed = frozenset(already_granted)
    costs = {scope: len(graph.methods_by_scope[scope]) for scope in graph.scopes}
    granted = graph.methods_allowed_by_scopes(fixed)
    picked = set(fixed)
    for method in requested:
        if method in granted:
            continue
        candidates = sorted((costs[s], s) for s in graph.scopes_for_method(method))
        if not candidates:
            raise ValueError(f"method without any scope: {method}")
        picked.add(candidates[0][1])
    selected = tuple(sorted(picked))
    return {
        "selected_scopes": selected,
        "new_scopes": tuple(s for s in selected if s not in fixed),
        "covered_methods": sorted(graph.methods_allowed_by_scopes(selected)),
        "allowed_method_count": len(graph.methods_allowed_by_scopes(selected)),
        "objective_cost": sum(costs[s] for s in selected),
        "solver": "per_method_most_restrictive",
    }
