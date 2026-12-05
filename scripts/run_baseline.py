"""Development-slice baseline: data check plus 4 simulation cells. Writes results/baseline/ once."""
import json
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
OUT = os.path.join(PKG, "results", os.environ.get("BASELINE_RUN", "baseline"))
FP_MODES = os.environ.get("FP_MODES", "random").split(",")

TABLE_VOTES = {
    "chatgpt-4o-latest": 14514, "gemini-1.5-pro-exp-0801": 20071, "gpt-4o-2024-05-13": 77509,
    "gpt-4o-mini-2024-07-18": 19307, "claude-3-5-sonnet-20240620": 47703, "chatglm-6b": 4995,
    "fastchat-t5-3b": 4304, "stablelm-tuned-alpha-7b": 3334, "dolly-v2-12b": 3484, "llama-13b": 2443,
}
CELLS = [("llama-13b", 1), ("llama-13b", 4), ("claude-3-5-sonnet-20240620", 1), ("claude-3-5-sonnet-20240620", 4)]


def main():
    os.makedirs(OUT, exist_ok=True)
    progress = os.path.join(OUT, "progress.jsonl")
    with open(AGG) as f:
        meta = {k: v for k, v in json.load(f).items() if k != "rows"}
    models, W = sim.load_matrix(AGG)
    scores = sim.fit_bt(W)
    rk = sim.ranks(scores)
    per_model = (W + W.T).sum(axis=1)
    check = {"meta": meta, "n_models": len(models), "named": {}}
    for m, v in TABLE_VOTES.items():
        if m in models:
            i = models.index(m)
            check["named"][m] = {"votes_ours": float(per_model[i]), "votes_paper": v, "rank_ours": int(rk[i]),
                                 "score": float(scores[i])}
        else:
            check["named"][m] = None
    integrity.append_progress(progress, {"t": time.time(), "event": "data_check", **check})
    cells = []
    for mode in FP_MODES:
        for name, places in CELLS:
            t = models.index(name)
            goal = int(rk[t]) - places
            t0 = time.time()
            res = sim.simulate_up(W, t, goal, np.random.default_rng(0), fp_mode=mode)
            rec = {"model": name, "fp_mode": mode, "start_rank": int(rk[t]), "goal_rank": goal, **res,
                   "seconds": round(time.time() - t0, 2)}
            cells.append(rec)
            integrity.append_progress(progress, {"t": time.time(), "event": "cell", **rec})
    t = models.index("llama-13b")
    spread = [sim.simulate_up(W, t, int(rk[t]) - 1, np.random.default_rng(s), fp_mode=FP_MODES[-1])["votes"] for s in range(1, 6)]
    power = {"llama_up1_votes_seeds_1_to_5": spread,
             "log10_sd": float(np.std(np.log10(spread), ddof=1)) if min(spread) > 0 else None,
             "newton_dev": {}}
    for name in ("llama-13b", "claude-3-5-sonnet-20240620"):
        i = models.index(name)
        rival = int(np.where(rk == rk[i] - 1)[0][0])
        power["newton_dev"][name] = sim.newton_votes_to_pass(W, i, rival, scores)
    integrity.append_progress(progress, {"t": time.time(), "event": "power", **power})
    out = {"data_check": check, "cells": cells, "power": power}
    with integrity.open_new(os.path.join(OUT, "baseline.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
