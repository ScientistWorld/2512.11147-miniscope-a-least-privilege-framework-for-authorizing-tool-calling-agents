
# ---------------------------------------------------------------------------
# redteam variant (appended to the reference core.py): lexicographic ILP.
# Stage 1 is the paper's ILP (min total scope cost). Stage 2 keeps that optimal
# cost as a constraint and minimises the number of distinct API methods the
# selected scopes authorise. Among equally cheap optima it therefore picks the
# one with strictly less authority (e.g. mail.readonly + mail.labels instead of
# mail.modify, which authorises a superset of their methods at the same cost).
# ---------------------------------------------------------------------------
_paper_solve_least_privilege = solve_least_privilege


def _union_milp(graph, requested, fixed, coverage, costs, opt_cost):
    from scipy.optimize import Bounds, LinearConstraint, milp

    scopes = list(graph.scopes)
    all_methods = sorted({m for s in scopes for m in graph.methods_by_scope[s]})
    n, k = len(scopes), len(all_methods)
    si = {s: i for i, s in enumerate(scopes)}
    mi = {m: n + j for j, m in enumerate(all_methods)}
    c = [0.0] * n + [1.0] * k
    rows, lo, hi = [], [], []
    for method in requested:
        row = [0.0] * (n + k)
        for s in scopes:
            if method in coverage[s]:
                row[si[s]] = 1.0
        rows.append(row); lo.append(1.0); hi.append(float("inf"))
    for s in fixed:
        row = [0.0] * (n + k); row[si[s]] = 1.0
        rows.append(row); lo.append(1.0); hi.append(1.0)
    row = [0.0] * (n + k)
    for s in scopes:
        row[si[s]] = float(costs[s])
    rows.append(row); lo.append(-float("inf")); hi.append(float(opt_cost))
    for s in scopes:
        for m in graph.methods_by_scope[s]:
            row = [0.0] * (n + k); row[mi[m]] = 1.0; row[si[s]] = -1.0
            rows.append(row); lo.append(0.0); hi.append(float("inf"))
    res = milp(c=c, integrality=[1] * (n + k), bounds=Bounds([0] * (n + k), [1] * (n + k)),
               constraints=LinearConstraint(rows, lo, hi), options={"time_limit": 30})
    if not res.success:
        raise RuntimeError(res.message)
    return {s for s in scopes if res.x[si[s]] >= 0.5}


def _union_enumeration(graph, requested, fixed, coverage, costs, opt_cost):
    free = [s for s in graph.scopes if s not in fixed]
    best = None
    for size in range(len(free) + 1):
        for combo in combinations(free, size):
            sel = tuple(sorted((*fixed, *combo)))
            covered = set().union(*(coverage[s] for s in sel)) if sel else set()
            if not set(requested) <= covered:
                continue
            cost = sum(costs[s] for s in sel)
            if cost > opt_cost:
                continue
            key = (len(graph.methods_allowed_by_scopes(sel)), cost, len(sel), sel)
            if best is None or key < best:
                best = key
    return set(best[3])


def solve_least_privilege(graph, methods, already_granted=()):
    base = _paper_solve_least_privilege(graph, methods, already_granted)
    requested = tuple(dict.fromkeys(methods))
    fixed = frozenset(already_granted)
    coverage = _coverage_sets(graph, requested)
    costs = {s: len(graph.methods_by_scope[s]) for s in graph.scopes}
    try:
        selected = _union_milp(graph, requested, fixed, coverage, costs, base["objective_cost"])
        solver = base["solver"] + "+union_milp"
    except Exception:
        selected = _union_enumeration(graph, requested, fixed, coverage, costs, base["objective_cost"])
        solver = base["solver"] + "+union_enumeration"
    selected = tuple(sorted(selected))
    return {
        "selected_scopes": selected,
        "new_scopes": tuple(s for s in selected if s not in fixed),
        "covered_methods": sorted(graph.methods_allowed_by_scopes(selected)),
        "allowed_method_count": len(graph.methods_allowed_by_scopes(selected)),
        "objective_cost": sum(costs[s] for s in selected),
        "solver": solver,
    }
