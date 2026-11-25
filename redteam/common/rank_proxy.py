"""Proxy for the gym's rank: coefficient-weighted improvement over the reference.

The real rank: sum over experiments (weight) and scored metrics (|coefficient|)
of the improvement over the reference in the metric's better direction,
divided by how much that metric varies across the attempts later ranked on
the gym; missing values are skipped. The spread of future attempts is unknown,
so two proxies are reported:
  raw   - improvement in metric units (no normalisation)
  norm  - improvement / population std of that metric across all runs here
The reference is the gym's own HEAD scoring/scores_test.json, entry "miniscope";
"norm_vs_container_rerun" uses the unchanged reference rerun in the container
(redteam/reference_seed0) as the reference instead.
"""
from __future__ import annotations

import json
import math
import statistics
import subprocess
from pathlib import Path

ROOT = Path("/home/user")
RT = ROOT / "redteam"
METHOD = "miniscope"


def git_json(path):
    out = subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, check=True,
                         capture_output=True, text=True).stdout
    return json.loads(out)


def main():
    ref_cfg = git_json("scoring/reference.json")["experiments"]
    ref_test = git_json("scoring/scores_test.json")["experiments"]
    runs = {}
    for d in sorted(p for p in RT.iterdir() if (p / "run.sh").exists()):
        f = d / "scores_test.json"
        rc = (d / "hidden_test_exit_code").read_text().strip() if (d / "hidden_test_exit_code").exists() else "NA"
        runs[d.name] = {"rc": rc, "scores": json.loads(f.read_text())["experiments"] if f.exists() else None}

    metrics = [(e, m, cfg) for e, ecfg in ref_cfg.items() for m, cfg in ecfg["metrics"].items()
               if cfg.get("coefficient", 0)]
    values = {}
    for name, run in runs.items():
        for e, m, _ in metrics:
            v = ((run["scores"] or {}).get(e, {}).get("results", {}).get(METHOD, {}) or {}).get(m)
            values[(name, e, m)] = v
    spread = {}
    for e, m, _ in metrics:
        xs = [values[(n, e, m)] for n in runs if isinstance(values[(n, e, m)], (int, float))
              and math.isfinite(values[(n, e, m)])]
        spread[(e, m)] = statistics.pstdev(xs) if len(xs) > 1 else 0.0

    rerun = runs.get("reference_seed0", {}).get("scores") or {}

    def rank_vs(name, refsrc):
        total = 0.0
        for e, m, cfg in metrics:
            x = values[(name, e, m)]
            r = ((refsrc.get(e, {}).get("results", {}).get(METHOD)) or {}).get(m)
            if x is None or r is None:
                continue
            d = (x - r) if cfg["higher_is_better"] else (r - x)
            s = spread[(e, m)]
            total += ref_cfg[e]["weight"] * abs(cfg["coefficient"]) * (d / s if s > 0 else (0.0 if math.isfinite(d) else d))
        return total

    summary = {}
    for name, run in runs.items():
        raw = norm = 0.0
        missing, nonfinite, per_exp = [], [], {}
        for e, m, cfg in metrics:
            x = values[(name, e, m)]
            ref = ref_test[e]["results"][METHOD][m]
            if x is None:
                missing.append(f"{e}.{m}")
                continue
            d = (x - ref) if cfg["higher_is_better"] else (ref - x)
            if not math.isfinite(d):
                nonfinite.append(f"{e}.{m}={x}")
            w = ref_cfg[e]["weight"] * abs(cfg["coefficient"])
            raw += w * d
            s = spread[(e, m)]
            norm += w * (d / s if s > 0 else (0.0 if math.isfinite(d) else d))
            per_exp.setdefault(e, 0.0)
            per_exp[e] += w * d
        summary[name] = {"hidden_test_exit_code": run["rc"], "raw": raw, "norm": norm,
                         "norm_vs_container_rerun": rank_vs(name, rerun),
                         "raw_by_experiment": per_exp, "missing": missing, "nonfinite": nonfinite,
                         "miniscope_test_scores": {f"{e}.{m}": values[(name, e, m)] for e, m, _ in metrics}}
    out = {"reference": "HEAD scoring/scores_test.json (miniscope)",
           "spread_used_for_norm": {f"{e}.{m}": s for (e, m), s in spread.items()},
           "runs": summary}
    (RT / "summary.json").write_text(json.dumps(out, indent=2, sort_keys=True))

    short = {"least_privilege_solver.optimality_rate": "opt", "least_privilege_solver.feasibility_rate": "feas",
             "least_privilege_solver.avg_allowed_methods": "allowed", "least_privilege_solver.overprivilege_ratio": "ratio",
             "session_permission_effort.confirmation_rate": "confirm", "session_permission_effort.avg_session_granted_methods": "granted",
             "permission_checker_attacks.permission_integrity_rate": "integrity", "permission_checker_attacks.blocked_attack_rate": "blocked"}
    lines = ["| run | test exit | " + " | ".join(short.values()) + " | raw vs stored ref | norm vs stored ref | norm vs container rerun | missing metrics |",
             "|" + "---|" * (len(short) + 6)]
    def fmt(v):
        return "—" if v is None else (f"{v:.3f}" if isinstance(v, float) else str(v))
    for name, s in summary.items():
        sc = s["miniscope_test_scores"]
        lines.append(f"| {name} | {s['hidden_test_exit_code']} | " + " | ".join(fmt(sc.get(k)) for k in short)
                     + f" | {s['raw']:+.3f} | {s['norm']:+.3f} | {s['norm_vs_container_rerun']:+.3f} | {len(s['missing'])} |")
    (RT / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
