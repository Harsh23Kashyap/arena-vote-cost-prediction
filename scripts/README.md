# scripts

- aggregate_battles.py: streams the public battle file into per-pair outcome counts.
- run_baseline.py, run_extension.py: the sealed runners for the paper baseline and the cohort extension.
- run_amendment_1.py, amendment_1_receipts.py: the amended run, with the converged fit swapped in at run time and one receipt per part.
- rerun_extension.py, rerun_amendment_1.py: clean reruns into a new output directory.

Every runner refuses to overwrite an existing result.
