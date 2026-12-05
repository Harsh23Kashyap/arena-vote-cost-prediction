# validate

Written separately from the producer code and imports nothing from src/ or scripts/.

- validate_extension.py: validator for the sealed run (its record, results/extension-validation.json, failed and is kept).
- validate_amendment_1.py: validator for the amended run. `--write` writes results/amendment-1-validation.json; `--ext DIR` checks another run directory without writing.
- compare_rerun.py, compare_rerun_amendment_1.py: compare a clean rerun with the first run.
