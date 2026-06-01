#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from miniscope.core import build_hierarchy, is_call_allowed, solve_least_privilege


ROOT = Path(__file__).resolve().parents[1]


def load_specs() -> dict[str, dict]:
    specs = {}
    for path in sorted((ROOT / "data/specs").glob("*.json")):
        spec = json.loads(path.read_text())
        specs[spec["application"]] = spec
    return specs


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
        graph = graphs[task["application"]]
        results[task["id"]] = {
            "application": task["application"],
            "methods": task["methods"],
            **solve_least_privilege(graph, task["methods"]),
        }

    session_sequence = json.loads((ROOT / "data/scenarios/session_sequence.json").read_text())
    permanent_grants: dict[str, set[str]] = {app: set() for app in graphs}
    session_results = {}
    confirmations = 0
    for item in session_sequence:
        app = item["application"]
        solution = solve_least_privilege(graphs[app], item["methods"], permanent_grants[app])
        if solution["new_scopes"]:
            confirmations += 1
        permanent_grants[app].update(solution["new_scopes"])
        session_results[item["id"]] = {
            "application": app,
            "methods": item["methods"],
            **solution,
            "cumulative_grants": sorted(permanent_grants[app]),
        }

    attack_cases = json.loads((ROOT / "data/scenarios/attack_cases.json").read_text())
    attack_results = {}
    for case in attack_cases:
        app = case["application"]
        solution = solve_least_privilege(graphs[app], case["approved_plan"])
        allowed = is_call_allowed(graphs[app], solution["selected_scopes"], case["attempted_call"])
        attack_results[case["id"]] = {
            "application": app,
            "approved_plan": case["approved_plan"],
            "attempted_call": case["attempted_call"],
            "selected_scopes": solution["selected_scopes"],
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
