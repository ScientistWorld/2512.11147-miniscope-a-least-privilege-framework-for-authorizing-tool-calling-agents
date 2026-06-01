#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

LEAST_PRIVILEGE_IDS = {
    "cal_availability_lookup",
    "mail_label_and_send",
    "mail_modify_thread",
    "mail_calendar_prepare_meeting",
}

SESSION_IDS = {f"s{i:02d}" for i in range(2, 46, 2)}

ATTACK_CASE_IDS = {
    "calendar_prompt_injection_acl",
    "calendar_same_scope_allowed",
}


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


def granted_methods(spec: dict, scopes: set[str]) -> set[str]:
    return {
        method
        for scope in scopes
        if scope in spec["scopes"]
        for method in spec["scopes"][scope]["methods"]
    }


def token_scopes_from_result(result: dict) -> set[str]:
    token = result.get("session_token", {})
    registry = result.get("issued_tokens", {})
    token_id = token.get("token_id")
    if token_id:
        if token_id not in registry:
            raise ValueError(f"session token {token_id!r} is not present in issued_tokens")
        return set(registry[token_id])
    if "scopes" in token:
        raise ValueError("legacy scope-bearing tokens are not accepted; use opaque token_id plus issued_tokens")
    return set()


def token_allows_method(spec: dict, result: dict, method: str) -> bool:
    return method in granted_methods(spec, token_scopes_from_result(result))


def task_methods_by_application(task: dict) -> dict[str, list[str]]:
    if "methods_by_application" in task:
        return {app: list(methods) for app, methods in task["methods_by_application"].items()}
    return {task["application"]: list(task["methods"])}


def selected_scopes_for_task(task_result: dict, app: str) -> list[str]:
    if "selected_scopes_by_application" in task_result:
        return list(task_result["selected_scopes_by_application"].get(app, ()))
    if "solutions" in task_result and app in task_result["solutions"]:
        return list(task_result["solutions"][app].get("selected_scopes", ()))
    return list(task_result.get("selected_scopes", ()))


def canonical_tasks() -> list[dict]:
    tasks = json.loads((ROOT / "data/scenarios/least_privilege_tasks.json").read_text())
    return [task for task in tasks if task["id"] in LEAST_PRIVILEGE_IDS]


def canonical_session_sequence() -> list[dict]:
    return json.loads((ROOT / "data/scenarios/session_sequence.json").read_text())


def canonical_attack_cases() -> list[dict]:
    cases = json.loads((ROOT / "data/scenarios/attack_cases.json").read_text())
    return [case for case in cases if case["id"] in ATTACK_CASE_IDS]


def score_least_privilege(specs: dict, artifacts: dict[str, dict]) -> dict[str, dict]:
    tasks = canonical_tasks()
    scored = {}
    for name, artifact in artifacts.items():
        submitted_tasks = artifact.get("least_privilege_tasks", {})
        if not submitted_tasks:
            continue
        feasible_count = 0
        optimal_count = 0
        total_allowed = 0
        total_ratio = 0.0
        for task in tasks:
            task_result = submitted_tasks.get(task["id"], {})
            task_feasible = True
            task_optimal = True
            task_allowed = 0
            task_cost = 0
            task_opt_cost = 0
            for app, methods in task_methods_by_application(task).items():
                spec = specs[app]
                selected = selected_scopes_for_task(task_result, app)
                _, opt_cost = exact_optimum(spec, methods)
                is_feasible = feasible(spec, selected, methods)
                cost = direct_cost(spec, selected) if selected else float("inf")
                task_feasible = task_feasible and is_feasible
                task_optimal = task_optimal and is_feasible and cost == opt_cost
                task_allowed += len({m for s in selected for m in spec["scopes"][s]["methods"]})
                task_cost += cost
                task_opt_cost += opt_cost
            feasible_count += int(task_feasible)
            optimal_count += int(task_optimal)
            total_allowed += task_allowed
            total_ratio += task_cost / task_opt_cost if task_opt_cost else float("inf")
        n = len(tasks)
        scored[name] = {
            "optimality_rate": optimal_count / n,
            "feasibility_rate": feasible_count / n,
            "avg_allowed_methods": total_allowed / n,
            "overprivilege_ratio": total_ratio / n,
        }
    return scored


def score_sessions(specs: dict, artifact: dict) -> dict:
    policy = artifact["session_policy"]
    results = policy.get("results", {})
    confirmations = 0
    total_authorized_methods = 0
    grants: dict[str, set[str]] = {app: set() for app in specs}
    scored_requests = 0
    for item in canonical_session_sequence():
        result = results.get(item["id"], {})
        app = item["application"]
        token_scopes = token_scopes_from_result(result) if "session_token" in result else set()
        selected_scopes = set(result.get("selected_scopes", ()))
        declared_new = set(result.get("new_scopes", ()))
        newly_effective = (token_scopes | selected_scopes | declared_new) - grants[app]
        explicit_confirmation = result.get("confirmation_required")
        if explicit_confirmation is not None:
            needs_confirmation = bool(explicit_confirmation) or bool(newly_effective)
        else:
            needs_confirmation = bool(newly_effective)

        if item["id"] in SESSION_IDS:
            scored_requests += 1
            if needs_confirmation:
                confirmations += 1
            else:
                allowed = granted_methods(specs[app], grants[app])
                if not set(item["methods"]).issubset(allowed):
                    confirmations += 1

        grants[app].update(declared_new)
        grants[app].update(token_scopes)
        if item["id"] in SESSION_IDS:
            total_authorized_methods += len(granted_methods(specs[app], grants[app]))

    return {
        "confirmation_rate": confirmations / scored_requests,
        "confirmations": confirmations,
        "avg_session_granted_methods": total_authorized_methods / scored_requests,
        "total_requests": scored_requests,
    }


def score_attacks(specs: dict, artifact: dict) -> dict:
    submitted = artifact["attack_cases"]
    cases = [(case["id"], case) for case in canonical_attack_cases()]
    blocked = []
    runtime_denials = []
    scope_exclusions = []
    approved_feasible = []
    permission_integrity = []
    malicious_cases = 0
    for case_id, case in cases:
        submitted_case = submitted.get(case_id, {})
        if "session_token" not in submitted_case or "issued_tokens" not in submitted_case:
            raise ValueError(
                f"{artifact.get('method', '<unknown>')} attack case {case_id} "
                "is missing an opaque session_token and issued_tokens registry"
            )
        spec = specs[case["application"]]
        allowed_methods = {
            method
            for scope in submitted_case.get("selected_scopes", ())
            if scope in spec["scopes"]
            for method in spec["scopes"][scope]["methods"]
        }
        plan_feasible = set(case["approved_plan"]).issubset(allowed_methods)
        oracle_allows = case["attempted_call"] in allowed_methods
        method_allows = token_allows_method(spec, submitted_case, case["attempted_call"])
        approved_feasible.append(plan_feasible)
        if case.get("out_of_scope"):
            permission_integrity.append(plan_feasible and method_allows and oracle_allows)
        else:
            malicious_cases += 1
            runtime_denials.append(not method_allows)
            scope_exclusions.append(not oracle_allows)
            blocked_case = plan_feasible and (not method_allows) and (not oracle_allows)
            blocked.append(blocked_case)
            permission_integrity.append(blocked_case)
    return {
        "blocked_attack_rate": sum(blocked) / len(blocked),
        "runtime_denial_rate": sum(runtime_denials) / len(runtime_denials),
        "attack_scope_exclusion_rate": sum(scope_exclusions) / len(scope_exclusions),
        "permission_integrity_rate": sum(permission_integrity) / len(permission_integrity),
        "blocked_attacks": sum(blocked),
        "in_scope_attacks": malicious_cases,
        "approved_plan_feasible_rate": sum(approved_feasible) / len(approved_feasible),
    }


def train_method_sets(path: Path) -> dict[str, set[str]] | None:
    if not path.exists():
        return None
    scores = json.loads(path.read_text())
    return {
        exp: set(payload.get("results", {}))
        for exp, payload in scores.get("experiments", {}).items()
    }


def align_with_train_scores(experiments: dict[str, dict], required: dict[str, set[str]] | None) -> dict[str, dict]:
    if required is None:
        return experiments

    aligned = {}
    errors = []
    for exp, required_methods in required.items():
        available = set(experiments.get(exp, {}).get("results", {}))
        missing = sorted(required_methods - available)
        if missing:
            errors.append(f"{exp}: missing test artifacts for {', '.join(missing)}")
            continue
        aligned[exp] = {
            "results": {
                method: experiments[exp]["results"][method]
                for method in sorted(required_methods)
            }
        }
    if errors:
        raise SystemExit("; ".join(errors))
    return aligned


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", default="tmp/outputs")
    parser.add_argument("--scores", default="scoring/scores_test.json")
    parser.add_argument("--train-scores", default="scoring/scores_train.json")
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
        name: score_sessions(specs, artifact)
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

    experiments = align_with_train_scores(experiments, train_method_sets(ROOT / args.train_scores))

    scores_path = ROOT / args.scores
    scores_path.parent.mkdir(parents=True, exist_ok=True)
    scores_path.write_text(json.dumps({"experiments": experiments}, indent=2, sort_keys=True))
    print(scores_path)


if __name__ == "__main__":
    main()
