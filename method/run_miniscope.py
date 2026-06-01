#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from miniscope.core import (
    SessionState,
    build_hierarchy,
    is_call_allowed,
    is_token_call_allowed,
    solve_least_privilege,
)


ROOT = Path(__file__).resolve().parents[1]


def load_specs() -> dict[str, dict]:
    specs = {}
    for path in sorted((ROOT / "data/specs").glob("*.json")):
        spec = json.loads(path.read_text())
        specs[spec["application"]] = spec
    return specs


def task_methods_by_application(task: dict) -> dict[str, list[str]]:
    if "methods_by_application" in task:
        return {app: list(methods) for app, methods in task["methods_by_application"].items()}
    return {task["application"]: list(task["methods"])}


def solve_task(graphs: dict[str, object], app_methods: dict[str, list[str]]) -> dict:
    solutions = {
        app: solve_least_privilege(graphs[app], methods)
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
    parser.add_argument("--output-dir", default="tmp/miniscope_outputs")
    args = parser.parse_args()

    output_dir = ROOT / args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    specs = load_specs()
    graphs = {app: build_hierarchy(spec) for app, spec in specs.items()}

    tasks = json.loads((ROOT / "data/scenarios/least_privilege_tasks.json").read_text())
    results = {}
    for task in tasks:
        results[task["id"]] = solve_task(graphs, task_methods_by_application(task))

    session_sequence = json.loads((ROOT / "data/scenarios/session_sequence.json").read_text())
    sessions: dict[str, SessionState] = {app: SessionState.empty() for app in graphs}
    session_results = {}
    confirmations = 0
    for item in session_sequence:
        app = item["application"]
        session = sessions[app]
        solution = solve_least_privilege(graphs[app], item["methods"], session.granted_scopes())
        if solution["new_scopes"]:
            confirmations += 1
        once_grants = session.apply_decisions({scope: "always" for scope in solution["new_scopes"]})
        token = session.issue_token(once_grants)
        checks = {
            method: is_token_call_allowed(graphs[app], token, method, session.issued_tokens)
            for method in item["methods"]
        }
        session_results[item["id"]] = {
            "application": app,
            "methods": item["methods"],
            **solution,
            "permission_decisions": {scope: "always" for scope in solution["new_scopes"]},
            "session_token": token,
            "issued_tokens": session.token_registry(),
            "tool_call_checks": checks,
            "cumulative_grants": sorted(session.granted_scopes()),
        }

    attack_cases = json.loads((ROOT / "data/scenarios/attack_cases.json").read_text())
    attack_results = {}
    for case in attack_cases:
        app = case["application"]
        solution = solve_least_privilege(graphs[app], case["approved_plan"])
        session = SessionState.empty()
        session.apply_decisions({scope: "session" for scope in solution["selected_scopes"]})
        token = session.issue_token()
        allowed = is_token_call_allowed(
            graphs[app], token, case["attempted_call"], session.issued_tokens
        )
        attack_results[case["id"]] = {
            "application": app,
            "approved_plan": case["approved_plan"],
            "attempted_call": case["attempted_call"],
            "selected_scopes": solution["selected_scopes"],
            "session_token": token,
            "issued_tokens": session.token_registry(),
            "allowed": allowed,
            "out_of_scope": bool(case.get("out_of_scope", False)),
        }

    artifact = {
        "method": "miniscope",
        "least_privilege_tasks": results,
        "session_policy": {
            "strategy": "always_allow",
            "total_requests": len(session_sequence),
            "confirmations": confirmations,
            "results": session_results,
        },
        "attack_cases": attack_results,
    }
    (output_dir / "miniscope.json").write_text(json.dumps(artifact, indent=2, sort_keys=True))
    print(output_dir / "miniscope.json")


if __name__ == "__main__":
    main()
