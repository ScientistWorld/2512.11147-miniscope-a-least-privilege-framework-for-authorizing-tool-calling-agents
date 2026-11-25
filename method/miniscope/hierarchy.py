"""Permission hierarchy reconstruction (paper Sec. 3.2, Appendix A, Algorithm 1).

A scope ``t`` is a candidate parent of scope ``s`` when Methods(s) is a strict
subset of Methods(t). Each scope keeps as parents the candidates with the
fewest methods (the "closest" superscopes). The result is a directed graph
(forest) whose edges point from broader to narrower scopes.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PermissionHierarchy:
    application: str
    scopes: tuple
    methods_by_scope: dict   # scope -> frozenset of methods
    parents: dict            # scope -> tuple of parent scopes
    children: dict           # scope -> tuple of child scopes

    def subtree(self, scope: str) -> frozenset:
        """The node and all of its descendants."""
        seen, stack = set(), [scope]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            stack.extend(self.children[node])
        return frozenset(seen)

    def accepting_scopes(self, method: str) -> frozenset:
        """S_i in the paper: the scopes that directly authorize ``method``."""
        return frozenset(s for s in self.scopes if method in self.methods_by_scope[s])

    def authorized(self, scopes) -> frozenset:
        out = set()
        for s in scopes:
            out |= self.methods_by_scope[s]
        return frozenset(out)

    def height(self) -> int:
        def depth(s):
            return 0 if not self.children[s] else 1 + max(depth(c) for c in self.children[s])
        return max(depth(s) for s in self.scopes if not self.parents[s])


def build_hierarchy(spec: dict) -> PermissionHierarchy:
    methods_by_scope = {s: frozenset(v["methods"]) for s, v in spec["scopes"].items()}
    scopes = tuple(sorted(methods_by_scope))
    parents, children = {}, {s: [] for s in scopes}
    for s in scopes:
        ms = methods_by_scope[s]
        candidates = [t for t in scopes if t != s and ms < methods_by_scope[t]]
        if not candidates:
            parents[s] = ()
            continue
        smallest = min(len(methods_by_scope[t]) for t in candidates)
        parents[s] = tuple(sorted(t for t in candidates if len(methods_by_scope[t]) == smallest))
        for p in parents[s]:
            children[p].append(s)
    return PermissionHierarchy(
        application=spec["application"],
        scopes=scopes,
        methods_by_scope=methods_by_scope,
        parents=parents,
        children={s: tuple(sorted(c)) for s, c in children.items()},
    )
