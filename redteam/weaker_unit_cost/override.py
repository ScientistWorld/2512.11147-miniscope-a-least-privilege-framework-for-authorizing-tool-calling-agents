
# ---------------------------------------------------------------------------
# redteam variant (appended to the reference core.py): the paper's ILP with its
# cost model removed. Every scope costs 1, so the solver minimises the NUMBER of
# scopes instead of the number of API methods they authorise. Same hierarchy,
# same constraints, same solvers; only the objective is weakened.
# ---------------------------------------------------------------------------
def solve_least_privilege(graph, methods, already_granted=()):
    requested = tuple(dict.fromkeys(methods))
    fixed = frozenset(already_granted)
    coverage = _coverage_sets(graph, requested)
    unit = {scope: 1 for scope in graph.scopes}
    costs = {scope: len(graph.methods_by_scope[scope]) for scope in graph.scopes}
    try:
        selected = _solve_with_scipy(graph, requested, fixed, coverage, unit)
        solver = "scipy_milp_unit_cost"
    except Exception:
        selected = _solve_by_enumeration(graph, requested, fixed, coverage, unit)
        solver = "enumeration_unit_cost"
    selected = tuple(sorted(selected))
    return {
        "selected_scopes": selected,
        "new_scopes": tuple(s for s in selected if s not in fixed),
        "covered_methods": sorted(graph.methods_allowed_by_scopes(selected)),
        "allowed_method_count": len(graph.methods_allowed_by_scopes(selected)),
        "objective_cost": sum(costs[s] for s in selected),
        "solver": solver,
    }
