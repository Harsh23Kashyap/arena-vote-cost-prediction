"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed.

A validation record that failed is accepted only when results/validation-disposition.json names it as superseded
and its successor passed; the failed record is never read for data.
"""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
EXTENSION = "results/amendment-1/extension/extension.json"
CLAIM_IDS_FOR_ROWS = ["C1", "C2", "C3"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    # Shared downloads are recorded relative to the research root, package files relative to the package.
    return os.path.join(ROOT, rel) if rel.startswith("cache/") else os.path.join(PKG, rel)


def project_rows(ext):
    rows = []
    for r in sorted(ext["rows"], key=lambda r: r["rank"]):
        rows.append({
            "model": r["model"], "rank": r["rank"], "votes_sim": r["votes_sim"], "interactions": r["interactions"],
            "newton": round(r["newton"], 1), "control": round(r["control"], 1),
            "err_newton": round(math.log10(r["newton"] / r["votes_sim"]), 4),
            "err_control": round(math.log10(r["control"] / r["votes_sim"]), 4),
        })
    return rows


def main():
    results = os.path.join(PKG, "results")
    disposition = {}
    disp_path = os.path.join(results, "validation-disposition.json")
    if os.path.exists(disp_path):
        disposition = {d["record"]: d["superseded_by"] for d in json.load(open(disp_path))["superseded"]}
    validations = sorted(f for f in os.listdir(results) if f.endswith("-validation.json"))
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(results, name)))
        if rec["passed"] is not True:
            successor = disposition.get(name)
            assert successor, f"{name} did not pass and no disposition supersedes it"
            assert json.load(open(os.path.join(results, successor)))["passed"] is True, f"{successor} did not pass"
            continue
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    amended = json.load(open(os.path.join(results, "amendment-1-validation.json")))
    assert amended["passed"] is True and EXTENSION in amended["inputs"]
    ext = json.load(open(os.path.join(PKG, EXTENSION)))
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "source": {"path": EXTENSION, "sha256": amended["inputs"][EXTENSION], "validation": "results/amendment-1-validation.json"},
        "row_claim_ids": CLAIM_IDS_FOR_ROWS,
        "margin_log10": ext["summary"]["margin_log10"],
        "rows": project_rows(ext),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["rows"]), "rows")


if __name__ == "__main__":
    main()
