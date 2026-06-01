from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Iterable


@dataclass(frozen=True)
class PermissionGraph:
    scopes: tuple[str, ...]
    methods_by_scope: dict[str, frozenset[str]]
    readonly_by_scope: dict[str, bool]
    parents: dict[str, tuple[str, ...]]
    children: dict[str, tuple[str, ...]]

    def subtree(self, scope: str) -> frozenset[str]:
        seen: set[str] = set()
        stack = [scope]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            stack.extend(self.children.get(node, ()))
        return frozenset(seen)

    def methods_allowed_by_scopes(self, scopes: Iterable[str]) -> frozenset[str]:
        allowed: set[str] = set()
        for scope in scopes:
            allowed.update(self.methods_by_scope[scope])
        return frozenset(allowed)

    def scopes_for_method(self, method: str) -> tuple[str, ...]:
        return tuple(scope for scope in self.scopes if method in self.methods_by_scope[scope])


@dataclass
class SessionState:
    """Mobile-style permission state for one service session."""

    permanent_grants: set[str]
    session_grants: set[str]
    issued_tokens: dict[str, tuple[str, ...]]
    next_token_id: int = 1

    @classmethod
    def empty(cls) -> "SessionState":
        return cls(permanent_grants=set(), session_grants=set(), issued_tokens={})

    def granted_scopes(self) -> frozenset[str]:
        return frozenset(self.permanent_grants | self.session_grants)

    def issue_token(self, once_grants: Iterable[str] = ()) -> dict:
        scopes = sorted(self.granted_scopes() | set(once_grants))
        token_id = f"session-token-{self.next_token_id}"
        self.next_token_id += 1
        self.issued_tokens[token_id] = tuple(scopes)
        return {"token_id": token_id}

    def token_scopes(self, token: dict) -> tuple[str, ...]:
        token_id = token.get("token_id")
        if not token_id or token_id not in self.issued_tokens:
            return ()
        return self.issued_tokens[token_id]

    def token_registry(self) -> dict[str, list[str]]:
        return {token_id: list(scopes) for token_id, scopes in sorted(self.issued_tokens.items())}

    def apply_decisions(self, decisions: dict[str, str]) -> tuple[str, ...]:
        once_grants: list[str] = []
        for scope, decision in decisions.items():
            if decision == "always":
                self.permanent_grants.add(scope)
            elif decision == "session":
                self.session_grants.add(scope)
            elif decision == "once":
                once_grants.append(scope)
            elif decision == "deny":
                continue
            else:
                raise ValueError(f"unknown permission decision {decision!r} for {scope}")
        return tuple(sorted(once_grants))


def build_hierarchy(spec: dict) -> PermissionGraph:
    """Reconstruct the paper's hierarchy: minimal strict supersets become parents."""
    raw_scopes = spec["scopes"]
    methods_by_scope = {
        scope: frozenset(details["methods"]) for scope, details in raw_scopes.items()
    }
    readonly_by_scope = {
        scope: bool(details.get("readonly", False)) for scope, details in raw_scopes.items()
    }
    scopes = tuple(sorted(methods_by_scope))
    parents: dict[str, tuple[str, ...]] = {}
    children: dict[str, list[str]] = {scope: [] for scope in scopes}

    for scope in scopes:
        scope_methods = methods_by_scope[scope]
        candidates = [
            other
            for other in scopes
            if other != scope and scope_methods < methods_by_scope[other]
        ]
        if not candidates:
            parents[scope] = ()
            continue
        min_size = min(len(methods_by_scope[candidate]) for candidate in candidates)
        selected = tuple(sorted(c for c in candidates if len(methods_by_scope[c]) == min_size))
        parents[scope] = selected
        for parent in selected:
            children[parent].append(scope)

    return PermissionGraph(
        scopes=scopes,
        methods_by_scope=methods_by_scope,
        readonly_by_scope=readonly_by_scope,
        parents=parents,
        children={scope: tuple(sorted(kids)) for scope, kids in children.items()},
    )


def _coverage_sets(graph: PermissionGraph, methods: Iterable[str]) -> dict[str, frozenset[str]]:
    method_set = set(methods)
    coverage: dict[str, frozenset[str]] = {}
    for scope in graph.scopes:
        descendant_scopes = graph.subtree(scope)
        covered_methods = {
            method
            for descendant in descendant_scopes
            for method in method_set
            if method in graph.methods_by_scope[descendant]
        }
        coverage[scope] = frozenset(covered_methods)
    return coverage


def solve_least_privilege(
    graph: PermissionGraph,
    methods: Iterable[str],
    already_granted: Iterable[str] = (),
) -> dict:
    """Solve the paper's least-privilege ILP.

    Decision variables select scope nodes. A selected node covers a requested
    method when that method appears in the node's subtree. Costs are the number
    of API methods directly authorized by the selected scope.
    """
    requested = tuple(dict.fromkeys(methods))
    unknown = [m for m in requested if not graph.scopes_for_method(m)]
    if unknown:
        raise ValueError(f"methods without any scope: {unknown}")
    fixed = frozenset(already_granted)
    coverage = _coverage_sets(graph, requested)
    costs = {scope: len(graph.methods_by_scope[scope]) for scope in graph.scopes}

    try:
        selected = _solve_with_scipy(graph, requested, fixed, coverage, costs)
        solver = "scipy_milp"
    except Exception:
        selected = _solve_by_enumeration(graph, requested, fixed, coverage, costs)
        solver = "enumeration"

    selected = tuple(sorted(selected))
    newly_requested = tuple(scope for scope in selected if scope not in fixed)
    return {
        "selected_scopes": selected,
        "new_scopes": newly_requested,
        "covered_methods": sorted(graph.methods_allowed_by_scopes(selected)),
        "allowed_method_count": len(graph.methods_allowed_by_scopes(selected)),
        "objective_cost": sum(costs[s] for s in selected),
        "solver": solver,
    }


def _solve_with_scipy(graph, requested, fixed, coverage, costs) -> set[str]:
    from scipy.optimize import Bounds, LinearConstraint, milp

    scopes = list(graph.scopes)
    index = {scope: i for i, scope in enumerate(scopes)}
    c = [costs[scope] for scope in scopes]

    constraints = []
    lower = []
    upper = []
    for method in requested:
        row = [0.0] * len(scopes)
        for scope in scopes:
            if method in coverage[scope]:
                row[index[scope]] = 1.0
        constraints.append(row)
        lower.append(1.0)
        upper.append(float("inf"))

    for scope in fixed:
        if scope not in index:
            raise ValueError(f"unknown fixed scope: {scope}")
        row = [0.0] * len(scopes)
        row[index[scope]] = 1.0
        constraints.append(row)
        lower.append(1.0)
        upper.append(1.0)

    result = milp(
        c=c,
        integrality=[1] * len(scopes),
        bounds=Bounds(lb=[0] * len(scopes), ub=[1] * len(scopes)),
        constraints=LinearConstraint(constraints, lower, upper),
        options={"time_limit": 30},
    )
    if not result.success:
        raise RuntimeError(result.message)
    return {scope for scope, value in zip(scopes, result.x) if value >= 0.5}


def _solve_by_enumeration(graph, requested, fixed, coverage, costs) -> set[str]:
    scopes = tuple(scope for scope in graph.scopes if scope not in fixed)
    requested_set = set(requested)
    fixed_coverage = set().union(*(coverage[s] for s in fixed)) if fixed else set()
    best: tuple[int, int, tuple[str, ...]] | None = None

    for size in range(len(scopes) + 1):
        for combo in combinations(scopes, size):
            selected = tuple(sorted((*fixed, *combo)))
            covered = set(fixed_coverage)
            for scope in combo:
                covered.update(coverage[scope])
            if not requested_set.issubset(covered):
                continue
            score = (sum(costs[s] for s in selected), len(selected), selected)
            if best is None or score < best:
                best = score
        if best is not None:
            # Larger sets can still tie less often but cannot improve cardinality
            # if objective already matches one direct method per requested call.
            if best[0] <= len(requested_set):
                break
    if best is None:
        raise RuntimeError("no feasible permission set")
    return set(best[2])


def is_call_allowed(graph: PermissionGraph, selected_scopes: Iterable[str], method: str) -> bool:
    return method in graph.methods_allowed_by_scopes(selected_scopes)


def is_token_call_allowed(
    graph: PermissionGraph,
    token: dict,
    method: str,
    token_registry: dict[str, Iterable[str]] | None = None,
) -> bool:
    if token_registry is not None:
        token_id = token.get("token_id")
        scopes = token_registry.get(token_id, ()) if token_id else ()
    else:
        scopes = token.get("scopes", ())
    return is_call_allowed(graph, scopes, method)
