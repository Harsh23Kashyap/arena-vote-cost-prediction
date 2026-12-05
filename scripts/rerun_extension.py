"""Clean rerun driver: runs the sealed extension runner unchanged, with its output directory
redirected to results/rerun-1/extension/. Not sealed; it edits no sealed file.

Usage (from the package root): python -B scripts/rerun_extension.py results/rerun-1/extension
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)

out = os.path.join(PKG, sys.argv[1])
if os.path.exists(os.path.join(out, "extension.json")):
    sys.exit(f"{out}/extension.json exists; pick a new rerun directory")
ns = runpy.run_path(os.path.join(HERE, "run_extension.py"), run_name="rerun")
main = ns["main"]
main.__globals__["OUT"] = out
main()
