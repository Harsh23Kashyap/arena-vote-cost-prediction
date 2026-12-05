"""Compare the clean rerun of AMENDMENT-1 (results/rerun-2/) with results/amendment-1/ by PROTOCOL.md Rerun
tolerance: every simulated vote count exact, both median errors within 0.001. Writes
results/amendment-1-rerun.json once; results/rerun.json (the sealed-run rerun) is left as it is.
"""
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B = "results/amendment-1", "results/rerun-2"
EXACT = ("model", "rank", "votes_sim", "fp_votes", "reached", "interactions")
REL = ("newton", "control")
CELL = ("model", "fp_mode", "start_rank", "goal_rank", "votes", "fp_votes", "interactions", "reached")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    diffs = []
    a, b = load(f"{A}/extension/extension.json"), load(f"{B}/extension/extension.json")
    if len(a["rows"]) != len(b["rows"]):
        diffs.append(f"extension rows {len(a['rows'])} vs {len(b['rows'])}")
    for i, (ra, rb) in enumerate(zip(a["rows"], b["rows"])):
        diffs += [f"extension rows[{i}].{k}: {ra[k]} vs {rb[k]}" for k in EXACT if ra[k] != rb[k]]
        diffs += [f"extension rows[{i}].{k}: {ra[k]} vs {rb[k]}" for k in REL if abs(ra[k] - rb[k]) > 1e-9 * abs(ra[k])]
    for k in ("median_abs_log10_err_newton", "median_abs_log10_err_control"):
        if abs(a["summary"][k] - b["summary"][k]) > 0.001:
            diffs.append(f"extension summary.{k}: {a['summary'][k]} vs {b['summary'][k]}")
    for k in ("n_cohort", "n_usable", "newton_better", "control_better"):
        if a["summary"][k] != b["summary"][k]:
            diffs.append(f"extension summary.{k}: {a['summary'][k]} vs {b['summary'][k]}")
    if abs(a["summary"]["control_constant"] - b["summary"]["control_constant"]) > 1e-12:
        diffs.append("control_constant differs")
    ba, bb = load(f"{A}/baseline-2/baseline.json"), load(f"{B}/baseline-2/baseline.json")
    if len(ba["cells"]) != len(bb["cells"]):
        diffs.append("baseline-2 cell count differs")
    for i, (ca, cb) in enumerate(zip(ba["cells"], bb["cells"])):
        diffs += [f"baseline-2 cells[{i}].{k}: {ca[k]} vs {cb[k]}" for k in CELL if ca[k] != cb[k]]
    for k in ("power", "data_check"):
        if ba.get(k) != bb.get(k):
            diffs.append(f"baseline-2 {k} differs")
    for part in ("baseline", "extension"):
        fa, fb = load(f"{A}/fit-stats-{part}.json"), load(f"{B}/fit-stats-{part}.json")
        if fa["fits"] != fb["fits"] or fb["max_grad_seen"] > fb["grad_tol"]:
            diffs.append(f"fit-stats-{part}: fits {fa['fits']} vs {fb['fits']}, rerun max gradient {fb['max_grad_seen']}")
    rec = {
        "label": "clean rerun of AMENDMENT-1",
        "environment": "same locked environment/.venv (uv.lock, no rebuild); python -B, PYTHONDONTWRITEBYTECODE=1, "
                       "PYTHONNOUSERSITE=1, PYTHONHASHSEED=0; sealed files unchanged (seal checked by the runners)",
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 bash -c \"cd . "
            "&& environment/.venv/bin/python -B scripts/rerun_amendment_1.py results/rerun-2 baseline > results/rerun-2-baseline-2.log "
            "2>&1 && environment/.venv/bin/python -B scripts/rerun_amendment_1.py results/rerun-2 extension > "
            "results/rerun-2-extension.log 2>&1\"",
            "python3 validate/compare_rerun_amendment_1.py",
        ],
        "compared": [f"extension.rows[*].{k}" for k in EXACT + REL]
        + ["extension.summary.{median_abs_log10_err_newton,median_abs_log10_err_control,n_cohort,n_usable,newton_better,"
           "control_better,control_constant}", "baseline-2.cells[*].{model,fp_mode,start_rank,goal_rank,votes,fp_votes,"
           "interactions,reached}", "baseline-2.power", "baseline-2.data_check", "fit-stats-{baseline,extension}.fits"],
        "excluded_fields": ["seconds", "progress t timestamps", "fit-stats max_grad_seen (bound checked, value not compared)"],
        "tolerances": {"votes_sim, fp_votes, interactions, reached, rank, counts": "exact",
                       "median errors": 0.001, "newton, control per row": "relative 1e-9"},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "amendment-1-rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_differences": len(diffs), "differences": diffs[:10]}, indent=1))


if __name__ == "__main__":
    main()
