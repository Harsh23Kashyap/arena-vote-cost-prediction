"""Independent validator for the AMENDMENT-1 run (results/amendment-1/).

Reuses the checks of validate/validate_extension.py (a validator module: its own minorization-maximization
Bradley-Terry fit, ranks, cohort draw, control, Newton step, endpoint and sign test), pointed at the
amended outputs. It imports nothing from src/ or scripts/. Extra checks for the amendment: the amended
baseline-2 vote counts equal the sealed baseline-2 cells (AMENDMENT-1.md says they are unchanged), every
recorded fit reached the 1e-8 gradient bound, the sealed run outputs are still present, and the
validator's own fit agrees with the amended ranks and constants.

Usage: python3 validate/validate_amendment_1.py [--write] [--ext DIR]
  --ext DIR checks DIR/extension/extension.json and DIR/baseline-2/baseline.json instead (used to
  validate a clean rerun directory without writing a record).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as ve  # noqa: E402

PKG = ve.PKG
ROOT = "results/amendment-1"
if "--ext" in sys.argv:
    ROOT = sys.argv[sys.argv.index("--ext") + 1]
ve.EXT = f"{ROOT}/extension/extension.json"
ve.PROG = f"{ROOT}/extension/progress.jsonl"
ve.BASE2 = f"{ROOT}/baseline-2/baseline.json"
SEALED_BASE2 = "results/baseline-2/baseline.json"
FIT_STATS = [f"{ROOT}/fit-stats-baseline.json", f"{ROOT}/fit-stats-extension.json"]
KEPT = ["results/extension/extension.json", "results/extension-run.json", "results/extension-validation.json"]


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def amendment_checks(ref):
    checks = []

    def ck(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    a, s = load(ve.BASE2)["cells"], load(SEALED_BASE2)["cells"]
    key = ("model", "fp_mode", "start_rank", "goal_rank", "votes", "reached")
    same = sum(all(x[k] == y[k] for k in key) for x, y in zip(a, s))
    ck("amended baseline-2 cells equal sealed baseline-2 cells on model, mode, ranks, votes, reached",
       len(a) == len(s) and same == len(s), f"{same} of {len(s)} equal")
    for p in FIT_STATS:
        if not os.path.exists(os.path.join(PKG, p)):
            ck(f"{p} present", False, "missing")
            continue
        st = load(p)
        ck(f"{p}: every fit within gradient bound 1e-8",
           st["grad_tol"] <= 1e-8 and st["max_grad_seen"] <= st["grad_tol"] and st["fits"] > 0,
           f"{st['fits']} fits, largest final gradient {st['max_grad_seen']:.3g}")
    ck("AMENDMENT-1.md present", os.path.exists(os.path.join(PKG, "AMENDMENT-1.md")))
    missing = [p for p in KEPT if not os.path.exists(os.path.join(PKG, p))]
    ck("sealed run outputs kept", not missing, f"{len(KEPT) - len(missing)} of {len(KEPT)} present")
    return checks


def main():
    ref = ve.Ref()
    doc, prog = ve.load_inputs()
    checks, rec = ve.validate(doc, prog, ref)
    seal = load(ve.FREEZE)["files"]
    changed = [p for p, h in seal.items() if ve.sha(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files match results/freeze.json", "ok": not changed,
                   "detail": f"{len(seal) - len(changed)} of {len(seal)} match"})
    with open(ve.AGG) as f:
        md5 = json.load(f)["stream_md5_hex"]
    checks.append({"name": "aggregated input stream md5 equals PROTOCOL.md Data",
                   "ok": md5 == "58a61f2aca75b70085ad12fa9cee0e68", "detail": md5})
    checks += amendment_checks(ref)
    passed = all(c["ok"] for c in checks)
    ctests = []
    for name, d, p in ve.corruptions(doc, prog):
        cks, _ = ve.validate(d, p, ref)
        failed = [c["name"] for c in cks if not c["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    passed = passed and all(c["rejected"] for c in ctests)
    if "converged_fit_sensitivity" in rec:
        rec["converged_fit_sensitivity"]["note"] = ("validator's own MM fit recomputation of Newton and control on rank-agreeing "
                                                    "models; for the amended run this is a cross-check, the simulations already used a converged fit")
    rec["primary_target_met"] = rec["primary_endpoint"] is not None and rec["primary_endpoint"] >= 0.05
    result = {
        "validator": "validate/validate_amendment_1.py (checks from validate/validate_extension.py)",
        "inputs": {p: ve.sha(os.path.join(PKG, p)) for p in (ve.EXT, ve.PROG, ve.BASE2, SEALED_BASE2, ve.FREEZE, *FIT_STATS)
                   if os.path.exists(os.path.join(PKG, p))}
        | {"cache/arena/battles_20240814_agg.json": ve.sha(ve.AGG)},
        "passed": passed, "checks": checks, "corruption_tests": ctests, "recomputed": rec,
    }
    text = json.dumps(result, indent=1)
    if "--write" in sys.argv:
        with open(os.path.join(PKG, "results", "amendment-1-validation.json"), "x") as f:
            f.write(text + "\n")
    print(text)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
