"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    ext_path = os.path.join(PKG, data["source"]["path"])
    if hashlib.sha256(open(ext_path, "rb").read()).hexdigest() != data["source"]["sha256"]:
        problems.append("extension output hash differs from the projected source hash")
    ext = json.load(open(ext_path))
    src_rows = {r["model"]: r for r in ext["rows"]}
    if len(data["rows"]) != len(src_rows):
        problems.append("row count differs")
    for row in data["rows"]:
        r = src_rows.get(row["model"])
        if not r:
            problems.append(f"row {row['model']} not in results")
            continue
        for k in ("rank", "votes_sim", "interactions"):
            if row[k] != r[k]:
                problems.append(f"{row['model']} {k} differs")
        for k in ("newton", "control"):
            if abs(row[k] - r[k]) > 0.05:
                problems.append(f"{row['model']} {k} differs")
        for k, pred in (("err_newton", r["newton"]), ("err_control", r["control"])):
            if abs(row[k] - math.log10(pred / r["votes_sim"])) > 5e-5:
                problems.append(f"{row['model']} {k} differs")
    if data["margin_log10"] != ext["summary"]["margin_log10"]:
        problems.append("margin differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
