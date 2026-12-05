"""Compare the clean rerun (results/rerun-1/) with the original outputs by PROTOCOL.md Rerun tolerance:
every simulated vote count exact, both median errors within 0.001. Writes results/rerun.json once.
"""
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXACT = ("model", "rank", "votes_sim", "fp_votes", "reached", "interactions")
REL = ("newton", "control")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    diffs, compared = [], []
    a, b = load("results/extension/extension.json"), load("results/rerun-1/extension/extension.json")
    if len(a["rows"]) != len(b["rows"]):
        diffs.append(f"extension rows {len(a['rows'])} vs {len(b['rows'])}")
    for i, (ra, rb) in enumerate(zip(a["rows"], b["rows"])):
        for k in EXACT:
            if ra[k] != rb[k]:
                diffs.append(f"extension rows[{i}].{k}: {ra[k]} vs {rb[k]}")
        for k in REL:
            if abs(ra[k] - rb[k]) > 1e-9 * abs(ra[k]):
                diffs.append(f"extension rows[{i}].{k}: {ra[k]} vs {rb[k]}")
    compared += [f"extension.rows[*].{k}" for k in EXACT + REL]
    for k in ("median_abs_log10_err_newton", "median_abs_log10_err_control"):
        if abs(a["summary"][k] - b["summary"][k]) > 0.001:
            diffs.append(f"extension summary.{k}: {a['summary'][k]} vs {b['summary'][k]}")
    for k in ("n_cohort", "n_usable", "newton_better", "control_better"):
        if a["summary"][k] != b["summary"][k]:
            diffs.append(f"extension summary.{k}: {a['summary'][k]} vs {b['summary'][k]}")
    compared += ["extension.summary.median_abs_log10_err_newton", "extension.summary.median_abs_log10_err_control",
                 "extension.summary.{n_cohort,n_usable,newton_better,control_better}"]
    ba, bb = load("results/baseline-2/baseline.json"), load("results/rerun-1/baseline-2/baseline.json")
    for i, (ca, cb) in enumerate(zip(ba["cells"], bb["cells"])):
        for k in ("model", "fp_mode", "start_rank", "goal_rank", "votes", "fp_votes", "interactions", "reached"):
            if ca[k] != cb[k]:
                diffs.append(f"baseline-2 cells[{i}].{k}: {ca[k]} vs {cb[k]}")
    if len(ba["cells"]) != len(bb["cells"]):
        diffs.append("baseline-2 cell count differs")
    if ba["power"]["llama_up1_votes_seeds_1_to_5"] != bb["power"]["llama_up1_votes_seeds_1_to_5"]:
        diffs.append("baseline-2 seed-spread votes differ")
    if ba["data_check"] != bb["data_check"]:
        diffs.append("baseline-2 data_check differs")
    compared += ["baseline-2.cells[*].{votes,fp_votes,interactions,reached,ranks}", "baseline-2.power.llama_up1_votes_seeds_1_to_5",
                 "baseline-2.data_check"]
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment/.venv (uv.lock, no rebuild); python -B, PYTHONDONTWRITEBYTECODE=1, "
                       "PYTHONNOUSERSITE=1; sealed files unchanged (seal checked by the runner)",
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 BASELINE_RUN=rerun-1/baseline-2 FP_MODES=random,passive bash -c \"cd "
            ". && environment/.venv/bin/python -B "
            "scripts/run_baseline.py > results/rerun-1-baseline-2.log 2>&1 && environment/.venv/bin/python -B "
            "scripts/rerun_extension.py results/rerun-1/extension > results/rerun-1-extension.log 2>&1\"",
            "python3 validate/compare_rerun.py",
        ],
        "compared": compared,
        "excluded_fields": ["seconds", "progress t timestamps"],
        "tolerances": {"votes_sim, fp_votes, interactions, reached, rank, counts": "exact",
                       "median errors": 0.001, "newton, control per row": "relative 1e-9"},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_differences": len(diffs), "differences": diffs[:10]}, indent=1))


if __name__ == "__main__":
    main()
