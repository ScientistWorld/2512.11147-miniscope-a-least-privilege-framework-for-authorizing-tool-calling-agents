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
        results[task["id"]] = {
            "application": task["application"],
            "methods": task["methods"],
            **choose_greedy(specs[task["application"]], task["methods"]),
        }
    (output_dir / "greedy_scope.json").write_text(
        json.dumps({"method": "per_method_greedy", "least_privilege_tasks": results}, indent=2, sort_keys=True)
    )
    print(output_dir / "greedy_scope.json")


if __name__ == "__main__":
    main()
