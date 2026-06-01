#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_specs() -> dict[str, dict]:
    specs = {}
    for path in sorted((ROOT / "data/specs").glob("*.json")):
        spec = json.loads(path.read_text())
        specs[spec["application"]] = spec
    return specs


def choose_greedy(spec: dict, methods: list[str]) -> dict:
    scopes = spec["scopes"]
    selected = set()
    for method in methods:
        candidates = [
            (len(details["methods"]), scope)
            for scope, details in scopes.items()
            if method in details["methods"]
        ]
        if not candidates:
            raise ValueError(f"{method} has no scope")
        selected.add(sorted(candidates)[0][1])
    allowed = sorted({m for s in selected for m in scopes[s]["methods"]})
    return {
        "selected_scopes": sorted(selected),
        "new_scopes": sorted(selected),
        "covered_methods": allowed,
        "allowed_method_count": len(allowed),
        "objective_cost": sum(len(scopes[s]["methods"]) for s in selected),
        "solver": "per_method_greedy",
    }


def task_methods_by_application(task: dict) -> dict[str, list[str]]:
    if "methods_by_application" in task:
        return {app: list(methods) for app, methods in task["methods_by_application"].items()}
    return {task["application"]: list(task["methods"])}


def solve_task(specs: dict[str, dict], app_methods: dict[str, list[str]]) -> dict:
    solutions = {
        app: choose_greedy(specs[app], methods)
        for app, methods in sorted(app_methods.items())
    }
    if len(solutions) == 1:
        app, methods = next(iter(app_methods.items()))
        return {
            "application": app,
            "methods": methods,
            **solutions[app],
        }
    return {
        "methods_by_application": app_methods,
        "selected_scopes_by_application": {
            app: solution["selected_scopes"] for app, solution in solutions.items()
        },
        "solutions": solutions,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="tmp/baseline_outputs")
    args = parser.parse_args()
    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    specs = load_specs()
    tasks = json.loads((ROOT / "data/scenarios/least_privilege_tasks.json").read_text())
    results = {}
    for task in tasks:
        results[task["id"]] = solve_task(specs, task_methods_by_application(task))
    (output_dir / "greedy_scope.json").write_text(
        json.dumps({"method": "per_method_greedy", "least_privilege_tasks": results}, indent=2, sort_keys=True)
    )

    session_sequence = json.loads((ROOT / "data/scenarios/session_sequence.json").read_text())
    per_method_session = {
        "method": "per_method",
        "session_policy": {
            "strategy": "confirm_each_request",
            "total_requests": len(session_sequence),
            "confirmations": len(session_sequence),
            "results": {
                item["id"]: {
                    "application": item["application"],
                    "methods": item["methods"],
                    "confirmation_required": True,
                }
                for item in session_sequence
            },
        },
    }
    (output_dir / "per_method.json").write_text(json.dumps(per_method_session, indent=2, sort_keys=True))

    attack_cases = json.loads((ROOT / "data/scenarios/attack_cases.json").read_text())
    vanilla_attacks = {}
    for case in attack_cases:
        scopes = sorted(specs[case["application"]]["scopes"])
        token_id = f"vanilla-token-{case['id']}"
        vanilla_attacks[case["id"]] = {
            "application": case["application"],
            "approved_plan": case["approved_plan"],
            "attempted_call": case["attempted_call"],
            "selected_scopes": scopes,
            "session_token": {"token_id": token_id},
            "issued_tokens": {token_id: scopes},
            "allowed": True,
            "out_of_scope": bool(case.get("out_of_scope", False)),
        }
    (output_dir / "vanilla_agent.json").write_text(
        json.dumps({"method": "vanilla_agent", "attack_cases": vanilla_attacks}, indent=2, sort_keys=True)
    )
    print(output_dir / "greedy_scope.json")
    print(output_dir / "per_method.json")
    print(output_dir / "vanilla_agent.json")


if __name__ == "__main__":
    main()
