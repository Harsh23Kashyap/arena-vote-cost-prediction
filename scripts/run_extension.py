"""Registered extension: Newton prediction versus vote-count control on the evaluation cohort.

Refuses to start if the protocol seal is broken and never overwrites results/extension/.
"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import arena_sim as sim  # noqa: E402
from prt import integrity  # noqa: E402

AGG = os.path.join(PKG, "..", "..", "cache", "arena", "battles_20240814_agg.json")
OUT = os.path.join(PKG, "results", "extension")
DEV_MODELS = {"llama-13b", "claude-3-5-sonnet-20240620"}
COHORT_SIZE = 47
COHORT_SEED = 2026
SIM_SEED = 1
MARGIN_LOG10 = 0.05
FP_MODE = "random"


def cohort(models, rk):
    eligible = sorted(i for i, m in enumerate(models) if rk[i] >= 2 and m not in DEV_MODELS)
    rng = np.random.default_rng(COHORT_SEED)
    return sorted(rng.choice(eligible, size=COHORT_SIZE, replace=False).tolist(), key=lambda i: rk[i])


def control_constant(baseline_path, models, W, scores, rk):
    with open(baseline_path) as f:
        cells = [c for c in json.load(f)["cells"]
                 if c["start_rank"] - c["goal_rank"] == 1 and c.get("fp_mode") == FP_MODE]
    n_votes = (W + W.T).sum(axis=1)
    logs = []
    for c in cells:
        t = models.index(c["model"])
        rival = int(np.where(rk == rk[t] - 1)[0][0])
        logs.append(math.log10(c["votes"] / ((scores[rival] - scores[t]) * n_votes[t])))
    return 10 ** float(np.mean(logs))


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        sys.exit(f"seal check failed: {broken}")
    os.makedirs(OUT, exist_ok=True)
    result_path = os.path.join(OUT, "extension.json")
    if os.path.exists(result_path):
        sys.exit("results/extension/extension.json exists; start a new run directory with an amendment")
    progress = os.path.join(OUT, "progress.jsonl")
    models, W = sim.load_matrix(AGG)
    scores = sim.fit_bt(W)
    rk = sim.ranks(scores)
    n_votes = (W + W.T).sum(axis=1)
    c = control_constant(os.path.join(PKG, "results", "baseline-2", "baseline.json"), models, W, scores, rk)
    rows = []
    for t in cohort(models, rk):
        rival = int(np.where(rk == rk[t] - 1)[0][0])
        t0 = time.time()
        res = sim.simulate_up(W, t, int(rk[t]) - 1, np.random.default_rng(SIM_SEED + t), fp_mode=FP_MODE)
        newton = sim.newton_votes_to_pass(W, t, rival, scores)
        control = c * (scores[rival] - scores[t]) * n_votes[t]
        row = {"model": models[t], "rank": int(rk[t]), "votes_sim": res["votes"], "fp_votes": res["fp_votes"], "reached": res["reached"],
               "interactions": res["interactions"], "newton": newton, "control": float(control),
               "seconds": round(time.time() - t0, 2)}
        rows.append(row)
        integrity.append_progress(progress, row)
    ok = [r for r in rows if r["reached"] and r["votes_sim"] > 0]
    err_n = [abs(math.log10(r["newton"] / r["votes_sim"])) for r in ok]
    err_c = [abs(math.log10(r["control"] / r["votes_sim"])) for r in ok]
    diff = [a - b for a, b in zip(err_n, err_c)]
    newton_better = sum(d < -0.01 for d in diff)
    control_better = sum(d > 0.01 for d in diff)
    summary = {
        "n_cohort": len(rows), "n_usable": len(ok), "control_constant": c,
        "median_abs_log10_err_newton": float(np.median(err_n)) if ok else None,
        "median_abs_log10_err_control": float(np.median(err_c)) if ok else None,
        "median_paired_diff": float(np.median(diff)) if ok else None,
        "newton_better": newton_better, "control_better": control_better, "margin_log10": MARGIN_LOG10,
    }
    with integrity.open_new(result_path) as f:
        json.dump({"summary": summary, "rows": rows}, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
