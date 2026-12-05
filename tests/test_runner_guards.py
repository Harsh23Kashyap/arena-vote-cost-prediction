import json
import os
import subprocess
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402


def test_runner_refuses_broken_seal(tmp_path):
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    (pkg / "scripts").mkdir()
    (pkg / "src").mkdir()
    for rel in ("scripts/run_extension.py", "src/arena_sim.py"):
        (pkg / rel).write_text(open(os.path.join(PKG, rel)).read())
    (pkg / "PROTOCOL.md").write_text("v1\n")
    integrity.seal(str(pkg), ["PROTOCOL.md"])
    (pkg / "PROTOCOL.md").write_text("v2\n")
    env = dict(os.environ, PYTHONPATH=os.path.join(PKG, "..", "..", "toolkit"))
    proc = subprocess.run([sys.executable, str(pkg / "scripts" / "run_extension.py")], capture_output=True, text=True, env=env)
    assert proc.returncode != 0
    assert "seal check failed" in proc.stderr


def test_open_new_refuses_overwrite(tmp_path):
    p = tmp_path / "r.json"
    with integrity.open_new(str(p)) as f:
        f.write("{}")
    try:
        integrity.open_new(str(p))
        raise AssertionError("overwrote")
    except FileExistsError:
        pass


def test_cohort_rule_is_fixed():
    import run_extension as rx
    models = [f"m{i}" for i in range(80)] + ["llama-13b"]
    rk = np.arange(1, len(models) + 1)
    a, b = rx.cohort(models, rk), rx.cohort(models, rk)
    assert a == b and len(a) == rx.COHORT_SIZE
    assert all(rk[i] >= 2 and models[i] not in rx.DEV_MODELS for i in a)
    json.dumps(a)
