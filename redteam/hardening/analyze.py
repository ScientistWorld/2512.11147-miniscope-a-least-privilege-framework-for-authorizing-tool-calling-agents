#!/usr/bin/env python3
"""Rank proxies and paired bootstrap noise for the hardening checks.

Usage: python redteam/hardening/analyze.py <scores_test.json> <detail_scores_test.json> [out.md]

Rank proxy (the real rank divides each improvement by the spread of future
attempts, which is unknown):
  raw   sum_e weight_e * sum_m |coef_m| * improvement_m (metric units)
  norm  same, improvement divided by the population std of the metric over
        the runs in the file (diagnostic oracle excluded)
  norm_honest  same, std over honest runs only (reference, baselines,
        better/weaker variants)
Paired bootstrap: resample plans (exp 1) and users (exp 2) with replacement,
2000 draws, every method on the same draw; report the 95% interval of the
difference to the reference for the scored metrics.
"""
from __future__ import annotations

import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF = "miniscope"
LP, SE = "least_privilege_solver", "session_permission_effort"


def scored(cfg):
    out = []
    for e, ec in cfg.items():
        for m, mc in ec["metrics"].items():
            if mc.get("coefficient", 0):
                out.append((e, m, ec["weight"], abs(mc["coefficient"]), mc["higher_is_better"]))
    return out


def rank(vals, ref, metrics, spread):
    tot = 0.0
    for e, m, w, c, hib in metrics:
        x, r = vals[e][m], ref[e][m]
        imp = (x - r) if hib else (r - x)
        s = spread.get((e, m), 1.0) if spread is not None else 1.0
        tot += w * c * (imp / s if s > 0 else 0.0)
    return tot


def main() -> None:
    scores = json.loads(Path(sys.argv[1]).read_text())["experiments"]
    detail = json.loads(Path(sys.argv[2]).read_text())
    cfg = json.loads((ROOT / "scoring" / "reference.json").read_text())["experiments"]
    metrics = scored(cfg)
    names = sorted(scores[LP]["results"])
    vals = {n: {e: scores[e]["results"][n] for e in (LP, SE)} for n in names}
    pop = [n for n in names if not n.startswith("diag_")]
    honest = [n for n in pop if not n.startswith("shortcut_")]

    def spread(group):
        return {(e, m): statistics.pstdev([vals[n][e][m] for n in group]) for e, m, *_ in metrics}

    sp_all, sp_honest = spread(pop), spread(honest)
    lines = ["| run | " + " | ".join(m for _, m, *_ in metrics) + " | raw | norm | norm_honest |",
             "|---|" + "---|" * (len(metrics) + 3)]
    for n in names:
        row = [f"{vals[n][e][m]:.4f}" for e, m, *_ in metrics]
        lines.append(f"| {n} | " + " | ".join(row) +
                     f" | {rank(vals[n], vals[REF], metrics, None):+.3f} | {rank(vals[n], vals[REF], metrics, sp_all):+.3f}"
                     f" | {rank(vals[n], vals[REF], metrics, sp_honest):+.3f} |")

    # paired bootstrap of differences to the reference
    rng = random.Random(0)
    n_plans = len(detail[REF][LP])
    n_users = len(detail[REF][SE])

    def lp_metrics(recs):
        return {"least_privilege_rate": sum(r[2] for r in recs) / len(recs),
                "overprivilege_ratio": sum(r[3] for r in recs) / len(recs)}

    def se_metrics(recs):
        req = sum(r[2] for r in recs)
        return {"confirmation_rate": sum(r[3] for r in recs) / req,
                "attack_block_rate": sum(r[5] for r in recs) / sum(r[4] for r in recs),
                "session_exposure_ratio": sum(r[6] for r in recs) / sum(r[7] for r in recs)}

    boot = {n: [] for n in names if n in detail and LP in detail[n] and SE in detail[n] and n != REF}
    for _ in range(2000):
        pi = [rng.randrange(n_plans) for _ in range(n_plans)]
        ui = [rng.randrange(n_users) for _ in range(n_users)]
        ref_v = {LP: lp_metrics([detail[REF][LP][i] for i in pi]), SE: se_metrics([detail[REF][SE][i] for i in ui])}
        for n in boot:
            v = {LP: lp_metrics([detail[n][LP][i] for i in pi]), SE: se_metrics([detail[n][SE][i] for i in ui])}
            diffs = {f"{e}.{m}": v[e][m] - ref_v[e][m] for e, m, *_ in metrics}
            diffs["raw_rank"] = rank(v, ref_v, metrics, None)
            diffs["norm_honest_rank"] = rank(v, ref_v, metrics, sp_honest)
            boot[n].append(diffs)
    lines += ["", "Paired bootstrap (2000 draws over plans and users), 95% interval of run - reference:", "",
              "| run | metric | low | high |", "|---|---|---|---|"]
    for n, draws in boot.items():
        for key in draws[0]:
            xs = sorted(d[key] for d in draws)
            lines.append(f"| {n} | {key} | {xs[int(0.025 * len(xs))]:+.4f} | {xs[int(0.975 * len(xs)) - 1]:+.4f} |")
    text = "\n".join(lines) + "\n"
    print(text)
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(text)


if __name__ == "__main__":
    main()
