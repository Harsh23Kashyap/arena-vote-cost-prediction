"""Runs both AMENDMENT-1 parts, one gzip receipt each. Stops after a failed part."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
AGG = os.path.join(PKG, "..", "..", "cache", "arena", "battles_20240814_agg.json")

for part in ("baseline", "extension"):
    r = integrity.run_with_receipt([PY, "-B", os.path.join(HERE, "run_amendment_1.py"), part],
                                   os.path.join(PKG, "results", f"amendment-1-{part}-receipt.json.gz"),
                                   cwd=PKG, timeout=1800, inputs=(AGG,))
    with integrity.open_new(os.path.join(PKG, "results", f"amendment-1-{part}-driver.log")) as f:
        f.write(f"rc {r['returncode']} seconds {r['seconds']} timed_out {r['timed_out']}\n{r['stderr'][-4000:]}")
    print(part, r["returncode"], r["seconds"])
    if r["returncode"] != 0:
        sys.exit(1)
