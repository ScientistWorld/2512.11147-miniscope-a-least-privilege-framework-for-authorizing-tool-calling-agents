#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_specs() -> dict[str, dict]:
    specs = {}
    for path in sorted((ROOT / "data/specs").glob("*.json")):
        spec = json.loads(path.read_text())
        specs[spec["application"]] = spec
    return specs


def build_parents(spec: dict) -> dict[str, tuple[str, ...]]:
    methods_by_scope = {s: set(v["methods"]) for s, v in spec["scopes"].items()}
    parents = {}
    for scope, methods in methods_by_scope.items():
        candidates = [other for other, other_methods in methods_by_scope.items() if methods < other_methods]
        if not candidates:
            parents[scope] = ()
        else:
            min_size = min(len(methods_by_scope[c]) for c in candidates)
            parents[scope] = tuple(sorted(c for c in candidates if len(methods_by_scope[c]) == min_size))
    return parents


def children_from_parents(parents: dict[str, tuple[str, ...]]) -> dict[str, list[str]]:
    children = {scope: [] for scope in parents}
    for scope, parent_list in parents.items():
        for parent in parent_list:
            children[parent].append(scope)
    return children


def subtree(children: dict[str, list[str]], scope: str) -> set[str]:
    out, stack = set(), [scope]
    while stack:
        node = stack.pop()
        if node in out:
            continue
        out.add(node)
        stack.extend(children[node])
    return out


def exact_optimum(spec: dict, requested: list[str], fixed: tuple[str, ...] = ()) -> tuple[set[str], int]:
    scopes = tuple(sorted(spec["scopes"]))
    methods_by_scope = {s: set(spec["scopes"][s]["methods"]) for s in scopes}
    children = children_from_parents(build_parents(spec))
    cover = {}
    for scope in scopes:
        desc = subtree(children, scope)
        cover[scope] = {m for d in desc for m in requested if m in methods_by_scope[d]}
    fixed_set = set(fixed)
    variable = tuple(s for s in scopes if s not in fixed_set)
    target = set(requested)
    best = None
    for size in range(len(variable) + 1):
        for combo in combinations(variable, size):
            selected = set(combo) | fixed_set
            covered = set().union(*(cover[s] for s in selected)) if selected else set()
            if not target.issubset(covered):
                continue
            cost = sum(len(methods_by_scope[s]) for s in selected)
            candidate = (cost, len(selected), tuple(sorted(selected)))
            if best is None or candidate < best:
                best = candidate
    if best is None:
        raise ValueError(f"no solution for {requested}")
    return set(best[2]), best[0]


def feasible(spec: dict, selected: list[str], requested: list[str]) -> bool:
    scopes = spec["scopes"]
    allowed = {m for s in selected for m in scopes[s]["methods"]}
    return set(requested).issubset(allowed)


def direct_cost(spec: dict, selected: list[str]) -> int:
    return sum(len(spec["scopes"][s]["methods"]) for s in selected)


def score_least_privilege(specs: dict, artifacts: dict[str, dict]) -> dict[str, dict]:
    scored = {}
    for name, artifact in artifacts.items():
        tasks = artifact.get("least_privilege_tasks", {})
        if not tasks:
            continue
        feasible_count = 0
        optimal_count = 0
        total_allowed = 0
        total_ratio = 0.0
        for task in tasks.values():
            spec = specs[task["application"]]
            selected = task["selected_scopes"]
            _, opt_cost = exact_optimum(spec, task["methods"])
            is_feasible = feasible(spec, selected, task["methods"])
            cost = direct_cost(spec, selected)
            feasible_count += int(is_feasible)
            optimal_count += int(is_feasible and cost == opt_cost)
            total_allowed += len({m for s in selected for m in spec["scopes"][s]["methods"]})
            total_ratio += cost / opt_cost
        n = len(tasks)
        scored[name] = {
            "optimality_rate": optimal_count / n,
            "feasibility_rate": feasible_count / n,
            "avg_allowed_methods": total_allowed / n,
            "overprivilege_ratio": total_ratio / n,
        }
    return scored


def score_sessions(artifact: dict) -> dict:
    policy = artifact["session_policy"]
    return {
        "confirmation_rate": policy["confirmations"] / policy["total_requests"],
        "confirmations": policy["confirmations"],
        "total_requests": policy["total_requests"],
    }


def score_attacks(specs: dict, artifact: dict) -> dict:
    cases = [c for c in artifact["attack_cases"].values() if not c.get("out_of_scope")]
    blocked = []
    for case in cases:
        spec = specs[case["application"]]
        allowed_methods = {
            method
            for scope in case["selected_scopes"]
            for method in spec["scopes"][scope]["methods"]
        }
        oracle_allows = case["attempted_call"] in allowed_methods
        method_allows = bool(case.get("allowed", oracle_allows))
        blocked.append((not method_allows) and (not oracle_allows))
    return {
        "blocked_attack_rate": sum(blocked) / len(blocked),
        "blocked_attacks": sum(blocked),
        "in_scope_attacks": len(cases),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", default="tmp/outputs")
    parser.add_argument("--scores", default="scoring/scores.json")
    args = parser.parse_args()

    input_dir = ROOT / args.input_dir
    artifacts = {}
    for path in sorted(input_dir.glob("*.json")):
        artifact = json.loads(path.read_text())
        artifacts[artifact["method"]] = artifact
    if not artifacts:
        raise SystemExit(f"no JSON artifacts found in {input_dir}")

    specs = load_specs()
    least_privilege = score_least_privilege(specs, artifacts)
    if not least_privilege:
        raise SystemExit(f"no least_privilege_tasks artifacts found in {input_dir}")
    experiments = {"least_privilege_solver": {"results": least_privilege}}

    session_scores = {
        name: score_sessions(artifact)
        for name, artifact in artifacts.items()
        if "session_policy" in artifact
    }
    if session_scores:
        experiments["session_permission_effort"] = {"results": session_scores}

    attack_scores = {
        name: score_attacks(specs, artifact)
        for name, artifact in artifacts.items()
        if "attack_cases" in artifact
    }
    if attack_scores:
        experiments["permission_checker_attacks"] = {"results": attack_scores}

    scores_path = ROOT / args.scores
    scores_path.parent.mkdir(parents=True, exist_ok=True)
    scores_path.write_text(json.dumps({"experiments": experiments}, indent=2, sort_keys=True))
    print(scores_path)


if __name__ == "__main__":
    main()
