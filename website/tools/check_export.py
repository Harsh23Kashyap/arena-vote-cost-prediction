"""Check an exported case file against the bundled data.json. Exit 0 only if every field ties back."""
import json
import math
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
ROW_KEYS = ("model", "rank", "votes_sim", "interactions", "newton", "control", "err_newton", "err_control")


def bundled():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("no bundled data.json")


def closer(r):
    d = abs(r["err_newton"]) - abs(r["err_control"])
    return "tie" if abs(d) < 0.01 else ("Newton" if d < 0 else "control")


def main(path):
    exp = json.load(open(path))
    data = bundled()
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the bundled data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    if exp.get("source") != data["source"]:
        problems.append("source block differs")
    rows = {r["model"]: r for r in data["rows"]}
    for side in ("case", "compare"):
        r = exp.get(side) or {}
        ref = rows.get(r.get("model"))
        if not ref:
            problems.append(f"{side}: model not in the bundled rows")
            continue
        for k in ROW_KEYS:
            if r.get(k) != ref[k]:
                problems.append(f"{side}: {k} differs")
        if abs(ref["err_newton"] - math.log10(ref["newton"] / ref["votes_sim"])) > 5e-4:
            problems.append(f"{side}: Newton error does not follow from the votes")
        if r.get("closer") != closer(ref):
            problems.append(f"{side}: closer verdict differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: check_export.py <exported.json>")
    sys.exit(main(sys.argv[1]))
