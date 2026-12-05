"""Independent validator for results/extension/extension.json.

Written from PROTOCOL.md and the raw outputs only. It imports nothing from src/ or scripts/: the
Bradley-Terry fit (minorization-maximization, ties as half a win), ranks, cohort draw, control,
Newton step, primary endpoint and sign test are all recomputed here.

Usage: python3 validate/validate_extension.py [--write]
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGG = os.path.join(PKG, "..", "..", "cache", "arena", "battles_20240814_agg.json")
EXT = "results/extension/extension.json"
PROG = "results/extension/progress.jsonl"
BASE2 = "results/baseline-2/baseline.json"
FREEZE = "results/freeze.json"
DEV = {"llama-13b", "claude-3-5-sonnet-20240620"}
ALPHA = math.log(10) / 400


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_w(path):
    with open(path) as f:
        rows = json.load(f)["rows"]
    names = sorted({r[0] for r in rows} | {r[1] for r in rows})
    ix = {m: i for i, m in enumerate(names)}
    w = np.zeros((len(names), len(names)))
    for a, b, o, n in rows:
        if a == b:
            continue
        i, j = ix[a], ix[b]
        if o == "model_a":
            w[i, j] += n
        elif o == "model_b":
            w[j, i] += n
        else:
            w[i, j] += n / 2
            w[j, i] += n / 2
    return names, w


def bt_mm(w, iters=20000, tol=1e-13):
    """Hunter (2004) MM updates on strengths; returned on the Elo scale, mean 1000."""
    n_games = w + w.T
    wins = w.sum(axis=1)
    p = np.ones(w.shape[0])
    for _ in range(iters):
        denom = (n_games / (p[:, None] + p[None, :])).sum(axis=1)
        new = wins / denom
        new /= np.exp(np.log(new).mean())
        if np.max(np.abs(np.log(new) - np.log(p))) < tol:
            p = new
            break
        p = new
    s = np.log(p) / ALPHA
    return s - s.mean() + 1000.0


def point_ranks(s):
    order = np.argsort(-s, kind="stable")
    r = np.empty(len(s), dtype=int)
    r[order] = np.arange(1, len(s) + 1)
    return r


def newton_cost(w, s, t, rival):
    n = len(s)
    p = 1.0 / (1.0 + np.exp(-ALPHA * (s[:, None] - s[None, :])))
    c = ALPHA ** 2 * (w + w.T) * p * (1 - p)
    h = np.diag(c.sum(axis=1)) - c + np.ones((n, n)) / n
    g = np.zeros(n)
    others = [j for j in range(n) if j != t]
    for j in others:
        g[t] += ALPHA * (1 - p[t, j])
        g[j] -= ALPHA * (1 - p[t, j])
    g /= len(others)
    step = np.linalg.solve(h, g)
    shift = step[t] - step[rival]
    return (s[rival] - s[t]) / shift if shift > 0 else math.inf, shift


def binom_two_sided(k, n):
    pk = [math.comb(n, i) * 0.5 ** n for i in range(n + 1)]
    return min(1.0, sum(x for x in pk if x <= pk[k] * (1 + 1e-12)))


class Ref:
    """Quantities recomputed once from the aggregated vote file and baseline-2."""

    def __init__(self):
        self.names, self.w = load_w(AGG)
        self.s = bt_mm(self.w)
        self.rk = point_ranks(self.s)
        self.nv = (self.w + self.w.T).sum(axis=1)
        eligible = sorted(i for i, m in enumerate(self.names) if self.rk[i] >= 2 and m not in DEV)
        draw = np.random.default_rng(2026).choice(eligible, size=47, replace=False).tolist()
        self.cohort = [self.names[i] for i in sorted(draw, key=lambda i: self.rk[i])]
        with open(os.path.join(PKG, BASE2)) as f:
            cells = [c for c in json.load(f)["cells"]
                     if c["fp_mode"] == "random" and c["start_rank"] - c["goal_rank"] == 1]
        logs = []
        for c in cells:
            t = self.names.index(c["model"])
            rv = int(np.where(self.rk == self.rk[t] - 1)[0][0])
            logs.append(math.log10(c["votes"] / ((self.s[rv] - self.s[t]) * self.nv[t])))
        self.n_dev_cells = len(cells)
        self.c = 10 ** float(np.mean(logs))


def validate(doc, progress_rows, ref):
    checks = []

    def ck(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows, sm = doc["rows"], doc["summary"]
    names = [r["model"] for r in rows]
    ck("cohort membership and order equal the protocol draw (rng 2026, 47 of eligible, rank order)",
       names == ref.cohort, f"{sum(a == b for a, b in zip(names, ref.cohort))} of {len(ref.cohort)} positions match")
    ck("no development-slice model in the cohort", not (set(names) & DEV))
    ck("47 distinct models", len(rows) == 47 and len(set(names)) == 47, f"{len(rows)} rows, {len(set(names))} distinct")
    ck("progress.jsonl rows equal extension.json rows", progress_rows == rows,
       f"{len(progress_rows)} progress rows vs {len(rows)}")
    ck("control constant from 2 baseline-2 random 1-place cells",
       ref.n_dev_cells == 2 and math.isclose(sm["control_constant"], ref.c, rel_tol=1e-4),
       f"reported {sm['control_constant']:.6g}, recomputed {ref.c:.6g}")
    bad_rank = bad_ctrl = bad_newton = bad_ident = nonpos = 0
    rank_diff, conv = [], []
    for r in rows:
        if r["model"] not in ref.names:
            bad_rank += 1
            continue
        t = ref.names.index(r["model"])
        if int(ref.rk[t]) != r["rank"]:
            bad_rank += 1
            rank_diff.append(f"{r['model']}: reported {r['rank']}, converged fit {int(ref.rk[t])}")
        rv = int(np.where(ref.rk == ref.rk[t] - 1)[0][0])
        ctrl = ref.c * (ref.s[rv] - ref.s[t]) * ref.nv[t]
        if not math.isclose(ctrl, r["control"], rel_tol=1e-3):
            bad_ctrl += 1
        nw, shift = newton_cost(ref.w, ref.s, t, rv)
        nonpos += shift <= 0
        if not math.isclose(nw, r["newton"], rel_tol=1e-3):
            bad_newton += 1
        if int(ref.rk[t]) == r["rank"] and r["reached"] and r["votes_sim"] > 0:
            conv.append((abs(math.log10(nw / r["votes_sim"])), abs(math.log10(ctrl / r["votes_sim"]))))
        if not (r["interactions"] % 1000 == 0 and 0 < r["interactions"] <= 400000
                and 0 <= r["votes_sim"] <= r["interactions"] and r["fp_votes"] >= 0
                and r["votes_sim"] + r["fp_votes"] <= r["interactions"]
                and (r["reached"] or r["interactions"] == 400000)):
            bad_ident += 1
    ck("rank per row equals recomputed point-estimate rank", bad_rank == 0,
       f"{bad_rank} of {len(rows)} differ; " + "; ".join(rank_diff))
    ck("control prediction per row within 0.1% of recomputation", bad_ctrl == 0, f"{bad_ctrl} of {len(rows)} differ")
    ck("Newton prediction per row within 0.1% of recomputation", bad_newton == 0, f"{bad_newton} of {len(rows)} differ")
    ck("mechanism: per-vote gap shift positive", nonpos == 0, f"{nonpos} of {len(rows)} non-positive")
    ck("count identities (votes <= interactions, 1,000 blocks, cap 400,000, unreached only at cap)",
       bad_ident == 0, f"{bad_ident} of {len(rows)} fail")

    ok = [r for r in rows if r["reached"] and r["votes_sim"] > 0]
    en = [abs(math.log10(r["newton"] / r["votes_sim"])) for r in ok]
    ec = [abs(math.log10(r["control"] / r["votes_sim"])) for r in ok]
    d = [a - b for a, b in zip(en, ec)]
    nb, cb = sum(x < -0.01 for x in d), sum(x > 0.01 for x in d)
    rec = {
        "n_cohort": len(rows), "n_usable": len(ok),
        "median_abs_log10_err_newton": float(np.median(en)) if ok else None,
        "median_abs_log10_err_control": float(np.median(ec)) if ok else None,
        "median_paired_diff": float(np.median(d)) if ok else None,
        "newton_better": nb, "control_better": cb, "ties": len(d) - nb - cb,
        "n_capped": sum(r["interactions"] >= 400000 for r in rows),
    }
    rec["primary_endpoint"] = (rec["median_abs_log10_err_control"] - rec["median_abs_log10_err_newton"]) if ok else None
    if conv:
        mn, mc = float(np.median([a for a, _ in conv])), float(np.median([b for _, b in conv]))
        rec["converged_fit_sensitivity"] = {
            "note": "Newton and control recomputed from a fully converged fit, against the reported simulated votes, "
                    "on models whose rank agrees under both fits; the simulations themselves were not rerun on the converged fit",
            "n_models": len(conv), "median_err_newton": mn, "median_err_control": mc, "gap": mc - mn}
    rec["sign_test_p_two_sided"] = binom_two_sided(min(nb, cb), nb + cb) if nb + cb else None
    for k in ("n_cohort", "n_usable", "newton_better", "control_better"):
        ck(f"summary {k} equals recount", sm[k] == rec[k], f"reported {sm[k]}, recount {rec[k]}")
    for k in ("median_abs_log10_err_newton", "median_abs_log10_err_control", "median_paired_diff"):
        ck(f"summary {k} within 1e-9 of recomputation",
           sm[k] is not None and rec[k] is not None and abs(sm[k] - rec[k]) < 1e-9,
           f"reported {sm[k]}, recomputed {rec[k]}")
    ck("inconclusive rules not triggered (>= 40 usable, >= 30 discordant)",
       rec["n_usable"] >= 40 and nb + cb >= 30, f"{rec['n_usable']} usable, {nb + cb} discordant")
    return checks, rec


def load_inputs():
    with open(os.path.join(PKG, EXT)) as f:
        doc = json.load(f)
    with open(os.path.join(PKG, PROG)) as f:
        prog = [json.loads(line) for line in f if line.strip()]
    return doc, prog


def corruptions(doc, prog):
    out = []
    d = copy.deepcopy(doc)
    d["rows"][0], d["rows"][1] = d["rows"][1], d["rows"][0]
    out.append(("reorder: swap rows 1 and 2 in extension.json", d, prog))
    d = copy.deepcopy(doc)
    d["rows"][5]["votes_sim"] += 1
    out.append(("score change: votes_sim of row 6 plus 1", d, prog))
    d = copy.deepcopy(doc)
    d["rows"][10]["newton"] *= 1.05
    out.append(("score change: newton of row 11 times 1.05", d, prog))
    d = copy.deepcopy(doc)
    d["rows"][3]["model"] = "llama-13b"
    out.append(("membership change: row 4 replaced by a development-slice model", d, prog))
    d = copy.deepcopy(doc)
    d["rows"].pop(20)
    out.append(("membership change: drop row 21", d, prog))
    d = copy.deepcopy(doc)
    d["rows"][7]["model"], d["rows"][8]["model"] = d["rows"][8]["model"], d["rows"][7]["model"]
    out.append(("label flip: swap model names of rows 8 and 9", d, prog))
    d = copy.deepcopy(doc)
    d["rows"][2]["reached"] = not d["rows"][2]["reached"]
    out.append(("label flip: reached flag of row 3", d, prog))
    d = copy.deepcopy(doc)
    d["summary"]["newton_better"] += 1
    out.append(("reported count change: newton_better plus 1", d, prog))
    return out


def main():
    ref = Ref()
    doc, prog = load_inputs()
    checks, rec = validate(doc, prog, ref)
    with open(os.path.join(PKG, FREEZE)) as f:
        seal = json.load(f)["files"]
    changed = [p for p, h in seal.items() if sha(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files match results/freeze.json", "ok": not changed,
                   "detail": f"{len(seal) - len(changed)} of {len(seal)} match"})
    with open(AGG) as f:
        md5 = json.load(f)["stream_md5_hex"]
    checks.append({"name": "aggregated input stream md5 equals PROTOCOL.md Data", "ok": md5 == "58a61f2aca75b70085ad12fa9cee0e68",
                   "detail": md5})
    passed = all(c["ok"] for c in checks)
    ctests = []
    for name, d, p in corruptions(doc, prog):
        cks, _ = validate(d, p, ref)
        failed = [c["name"] for c in cks if not c["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    passed = passed and all(c["rejected"] for c in ctests)
    result = {
        "validator": "validate/validate_extension.py",
        "inputs": {p: sha(os.path.join(PKG, p)) for p in (EXT, PROG, BASE2, FREEZE)}
        | {"cache/arena/battles_20240814_agg.json": sha(AGG)},
        "passed": passed, "checks": checks, "corruption_tests": ctests, "recomputed": rec,
    }
    text = json.dumps(result, indent=1)
    if "--write" in sys.argv:
        path = os.path.join(PKG, "results", "extension-validation.json")
        with open(path, "x") as f:
            f.write(text + "\n")
    print(text)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
