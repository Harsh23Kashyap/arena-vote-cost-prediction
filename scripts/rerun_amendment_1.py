"""Clean rerun driver for AMENDMENT-1: same logic as scripts/run_amendment_1.py, output root given as an
argument (a new directory), so the amended outputs are not touched. Edits no sealed file.

Usage (from the package root): python -B scripts/rerun_amendment_1.py results/rerun-2 baseline|extension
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

root_rel, part = sys.argv[1], sys.argv[2]
ROOT = os.path.join(PKG, root_rel)
BASE = os.path.join(ROOT, "baseline-2", "baseline.json")

arena_sim.fit_bt = bt_converged.fit_bt_converged
if part == "baseline":
    os.environ["BASELINE_RUN"] = os.path.relpath(os.path.join(ROOT, "baseline-2"), os.path.join(PKG, "results"))
    os.environ["FP_MODES"] = "random,passive"
    runpy.run_path(os.path.join(HERE, "run_baseline.py"), run_name="rerun")["main"]()
elif part == "extension":
    if not os.path.exists(BASE):
        sys.exit("run the rerun baseline first")
    ns = runpy.run_path(os.path.join(HERE, "run_extension.py"), run_name="rerun")
    main, original = ns["main"], ns["control_constant"]
    main.__globals__["OUT"] = os.path.join(ROOT, "extension")
    main.__globals__["control_constant"] = lambda _path, *rest: original(BASE, *rest)
    main()
else:
    sys.exit("part must be baseline or extension")

with integrity.open_new(os.path.join(ROOT, f"fit-stats-{part}.json")) as f:
    json.dump({"grad_tol": bt_converged.GRAD_TOL, **bt_converged.STATS}, f, indent=1)
