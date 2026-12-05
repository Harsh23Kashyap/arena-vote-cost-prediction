"""AMENDMENT-1 driver: runs the sealed baseline and extension runners unchanged, with
arena_sim.fit_bt replaced by bt_converged.fit_bt_converged and outputs under results/amendment-1/.
Edits no sealed file.

Usage (from the package root): python -B scripts/run_amendment_1.py baseline|extension
"""
import json
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import arena_sim  # noqa: E402
import bt_converged  # noqa: E402
from prt import integrity  # noqa: E402

AMEND = os.path.join(PKG, "results", "amendment-1")
AMEND_BASELINE = os.path.join(AMEND, "baseline-2", "baseline.json")

arena_sim.fit_bt = bt_converged.fit_bt_converged
part = sys.argv[1]
if part == "baseline":
    os.environ["BASELINE_RUN"] = "amendment-1/baseline-2"
    os.environ["FP_MODES"] = "random,passive"
    ns = runpy.run_path(os.path.join(HERE, "run_baseline.py"), run_name="amendment")
    ns["main"]()
elif part == "extension":
    if not os.path.exists(AMEND_BASELINE):
        sys.exit("run the amended baseline first")
    ns = runpy.run_path(os.path.join(HERE, "run_extension.py"), run_name="amendment")
    main = ns["main"]
    original = ns["control_constant"]
    main.__globals__["OUT"] = os.path.join(AMEND, "extension")
    main.__globals__["control_constant"] = lambda _path, *rest: original(AMEND_BASELINE, *rest)
    main()
else:
    sys.exit("argument must be baseline or extension")

with integrity.open_new(os.path.join(AMEND, f"fit-stats-{part}.json")) as f:
    json.dump({"grad_tol": bt_converged.GRAD_TOL, **bt_converged.STATS}, f, indent=1)
