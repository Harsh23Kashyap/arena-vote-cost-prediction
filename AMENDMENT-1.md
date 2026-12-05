# Amendment 1: converged Bradley-Terry fit

Date: 2026-12-02. Written after the sealed extension run and its validation, before any amended run.

## Reason

The independent validator (results/extension-validation.json, passed false) found that the sealed
fit_bt in src/arena_sim.py (L-BFGS-B, gtol 1e-9, default ftol) stops on the relative-reduction rule
before the Bradley-Terry maximum. On the clean 20240814 matrix it ends with max |gradient| 0.011; a
converged fit lowers the negative log likelihood by 0.0135 (checked again on 2026-12-02: 0.01347,
max |gradient| 1.7e-13 after the amended fit). On that clean fit, 7 of 129 point-estimate ranks
differ between the two fits; the largest score move is 1.27 points (codellama-70b-instruct, 1,193
votes). In the cohort, 2 of 47 ranks differ, the control constant is 0.0025383 against 0.0025452
recomputed, and on the 45 rank-agreeing models the validator's converged-fit gap is 0.047, under the
0.05 target, against the reported 0.056. The protocol's Methods call for Bradley-Terry point
estimates, so the sealed run measured an unconverged approximation of the registered quantity.

## Exact change

- New module src/bt_converged.py, function fit_bt_converged: same objective and gradient
  (arena_sim._loss_grad), L-BFGS-B with ftol 0, gtol 1e-11, maxiter 20,000, maxfun 40,000, then up
  to 50 Newton steps on the full Hessian with the mean pinned. It raises RuntimeError unless the
  max absolute gradient is at most 1e-8. Fit counts, Newton steps and the largest final gradient
  are written to results/amendment-1/fit-stats-<part>.json.
- New driver scripts/run_amendment_1.py: replaces arena_sim.fit_bt with fit_bt_converged in
  memory, then runs the sealed scripts/run_baseline.py (fp modes random and passive, as in
  baseline-2) into results/amendment-1/baseline-2/ and the sealed scripts/run_extension.py into
  results/amendment-1/extension/. The control constant comes from the amended baseline-2 cells.
  Every refit inside the simulation uses the converged fit.
- Unchanged: cohort rule and seed 2026, simulation seeds, detector accuracy, refit interval, cap,
  primary endpoint, 0.05 target, sign test, discordant-pair floor, inconclusive rules.

## What stays

No sealed file is edited (results/freeze.json, 9 of 9 files match before the amended run). The
sealed run outputs results/extension/, results/extension-run.json, results/extension-receipt.json.gz
and results/extension-validation.json stay as they are. The amended result is the primary result
from now on; the sealed result is reported next to it.

## Commands

    cd <workspace>/toolkit && python3 -m prt heavy -- python3 -B ./scripts/amendment_1_receipts.py

scripts/amendment_1_receipts.py runs scripts/run_amendment_1.py baseline, then extension, each in
one prt.integrity.run_with_receipt call (results/amendment-1-baseline-receipt.json.gz,
results/amendment-1-extension-receipt.json.gz). Both refuse to overwrite existing outputs.

## Result (actual local execution, 2026-12-02)

Ran once, 00:06:33 to 00:07:45 +0530, exit 0, 2 receipts (baseline 30.1 s, extension 42.1 s).
Record: results/amendment-1-run.json. Every one of 2,323 fits (1,007 baseline, 1,316 extension)
ended with max |gradient| at most 3.0e-12.

- Baseline-2 cells: all 8 vote counts equal the sealed run (llama-13b up 1: 92, up 4: 326;
  claude-3-5-sonnet up 1: 737 random, 862 passive; claude up 4 not reached in 400,000 interactions).
  Control constant 0.0025452 (sealed run 0.0025383).
- Cohort: 47 of 47 usable, none capped, same 47 models. Ranks differ from the sealed run for 2 of 47
  (yi-34b-chat 66 to 65, codellama-34b-instruct 99 to 100); simulated votes differ for 10 of 47.
- Primary endpoint: median |log10(predicted / simulated)| is 0.0820 for Newton and 0.1147 for the
  control, a gap of 0.0327. The 0.05 target is missed by 0.017. The sealed run reported 0.0671,
  0.1232 and a gap of 0.0561; that result came from the unconverged fit and is superseded.
- Paired analysis: median paired difference -0.0247, inside the registered 0.05 equivalence margin.
  Sign test: Newton better in 30, control better in 12, 5 ties (|d| < 0.01); 42 discordant pairs,
  above the 30 floor; two-sided binomial p = 0.0079.
- Mechanism check: per-vote gap shift positive for 47 of 47.
- Secondary (authored diagnostic, computed from the saved rows): Spearman with simulated cost 0.993
  for Newton, 0.976 for control. Interactions per climb min 1,000, median 6,000, max 267,000.
  Simulated votes min 12, median 91, max 3,956. Cell time summed 40.7 s.

Reading: Newton is lower in error for more models (30 of 42 discordant), but the median error gap,
0.033, does not reach the registered 0.05 target, and the median paired difference sits inside the
tie margin. One seed per model; refits every 1,000 interactions make early climbs coarse.
