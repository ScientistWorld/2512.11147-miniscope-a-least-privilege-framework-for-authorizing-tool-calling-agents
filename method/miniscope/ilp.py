"""ILP-based least-privilege solver (paper Sec. 3.3).

For one application with hierarchy T = (V, E) and an execution plan whose
calls need scope sets S_1..S_n (S_i = scopes accepting call i):

    minimize    sum_v cost(v) * x_v
    subject to  for every S_i:  sum_{v : subtree(v) ∩ S_i ≠ ∅} x_v >= 1
                x_v ∈ {0, 1}

with cost(v) = number of API methods scope v authorizes. Previously granted
permissions are fixed to x_v = 1 and the solver finds the least additional
permissions (paper: "re-solve the ILP while fixing the variables corresponding
to those existing permissions to 1").

The paper leaves ties between equal-cost optima unspecified. To make the
reference reproducible across machines and solver back-ends, ties are broken
by a second ILP stage that keeps the optimal cost and minimises
sum_v 2^rank(v) x_v (rank = position of v in the sorted scope names). The
back-end is SciPy's MILP (HiGHS); where SciPy is unavailable an exact
branch-and-bound over the same lexicographic objective returns the identical
answer.
"""
from __future__ import annotations

from .hierarchy import PermissionHierarchy

try:  # pragma: no cover - exercised in the container
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    HAVE_SCIPY = True
except Exception:  # pragma: no cover - local fallback
    HAVE_SCIPY = False


def scope_cost(h: PermissionHierarchy, scope: str) -> int:
    return len(h.methods_by_scope[scope])


def coverage(h: PermissionHierarchy, methods) -> dict:
    """scope v -> requested calls i with subtree(v) ∩ S_i ≠ ∅."""
    accepting = {m: h.accepting_scopes(m) for m in methods}
    out = {}
    for v in h.scopes:
        sub = h.subtree(v)
        out[v] = frozenset(m for m in methods if sub & accepting[m])
    return out


def solve_least_privilege(h: PermissionHierarchy, methods, granted=(), backend: str = "auto") -> tuple:
    """Least additional scopes covering ``methods`` given already ``granted`` scopes."""
    granted = frozenset(s for s in granted if s in h.methods_by_scope)
    methods = sorted(set(methods))
    unknown = [m for m in methods if not h.accepting_scopes(m)]
    if unknown:
        raise ValueError(f"{h.application}: no scope authorizes {unknown}")
    cover = coverage(h, methods)
    already = set()
    for v in granted:
        already |= cover[v]
    need = [m for m in methods if m not in already]
    if not need:
        return ()
    if backend == "scipy" or (backend == "auto" and HAVE_SCIPY):
        return _solve_milp(h, need, granted, cover)
    return _solve_bnb(h, need, granted, cover)


def _solve_milp(h, need, granted, cover) -> tuple:
    scopes = list(h.scopes)
    n = len(scopes)
    cost = np.array([scope_cost(h, s) for s in scopes], dtype=float)
    rows = [[1.0 if m in cover[s] else 0.0 for s in scopes] for m in need]
    lower = [1.0] * len(need)
    upper = [np.inf] * len(need)
    lb = np.array([1.0 if s in granted else 0.0 for s in scopes])
    bounds = Bounds(lb=lb, ub=np.ones(n))
    integrality = np.ones(n)
    options = {"mip_rel_gap": 0.0, "presolve": True}
    first = milp(c=cost, integrality=integrality, bounds=bounds,
                 constraints=LinearConstraint(np.array(rows), lower, upper), options=options)
    if not first.success:
        raise RuntimeError(f"MILP failed: {first.message}")
    best_cost = float(np.round(cost @ np.round(first.x)))
    tie = np.array([0.0 if s in granted else float(2 ** i) for i, s in enumerate(scopes)])
    rows2 = rows + [list(cost)]
    second = milp(c=tie, integrality=integrality, bounds=bounds,
                  constraints=LinearConstraint(np.array(rows2), lower + [best_cost], upper + [best_cost]),
                  options=options)
    x = second.x if second.success else first.x
    return tuple(s for s, v in zip(scopes, x) if v > 0.5 and s not in granted)


def _solve_bnb(h, need, granted, cover) -> tuple:
    rank = {s: i for i, s in enumerate(h.scopes)}
    cost = {s: scope_cost(h, s) for s in h.scopes}
    options = {m: [s for s in h.scopes if m in cover[s] and s not in granted] for m in need}
    best = [None]

    def rec(covered, chosen, c):
        if best[0] is not None and c > best[0][0][0]:
            return
        open_ = [m for m in need if m not in covered]
        if not open_:
            key = (c, sum(2 ** rank[s] for s in chosen))
            if best[0] is None or key < best[0][0]:
                best[0] = (key, tuple(sorted(chosen)))
            return
        lb = max(min(cost[s] for s in options[m]) for m in open_)
        if best[0] is not None and c + lb > best[0][0][0]:
            return
        branch = min(open_, key=lambda m: len(options[m]))
        for s in sorted(options[branch], key=lambda s: (cost[s], s)):
            if s in chosen:
                continue
            rec(covered | cover[s], chosen + (s,), c + cost[s])

    rec(frozenset(), (), 0)
    if best[0] is None:
        raise RuntimeError("no feasible permission set")
    return best[0][1]
