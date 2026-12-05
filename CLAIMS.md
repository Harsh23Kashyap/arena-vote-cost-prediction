# Claims

Each sentence below is shown on the site or in the email. Evidence paths are relative to the package folder.

## C1

On 47 of 47 cohort models, the median log10 error is 0.0820 for the Newton prediction and 0.1147 for the vote-count control, a gap of 0.0327.

- Label: actual local execution
- Evidence: results/amendment-1/extension/extension.json#/summary/median_abs_log10_err_newton, results/amendment-1/extension/extension.json#/summary/median_abs_log10_err_control, results/amendment-1-validation.json#/recomputed/primary_endpoint
- Display values: 47, 0.0820, 0.1147, 0.0327

## C2

The registered target was a gap of at least 0.05, so it is missed by 0.017.

- Label: separately implemented local validation
- Evidence: results/amendment-1-validation.json#/recomputed/primary_target_met, PROTOCOL.md
- Display values: 0.05, 0.017

## C3

Newton is better for 30 models and the control for 12, with 5 ties; 42 discordant pairs, two-sided sign test p = 0.0079.

- Label: separately implemented local validation
- Evidence: results/amendment-1-validation.json#/recomputed/newton_better, results/amendment-1-validation.json#/recomputed/control_better, results/amendment-1-validation.json#/recomputed/ties, results/amendment-1-validation.json#/recomputed/sign_test_p_two_sided
- Display values: 30, 12, 5, 42, 0.0079

## C4

The median paired difference is -0.0247, inside the registered 0.05 tie margin.

- Label: actual local execution
- Evidence: results/amendment-1/extension/extension.json#/summary/median_paired_diff, PROTOCOL.md
- Display values: -0.0247, 0.05

## C5

The per-vote gap shift is positive for 47 of 47 models, and 0 of 47 climbs hit the 400,000-interaction cap.

- Label: separately implemented local validation
- Evidence: results/amendment-1-validation.json#/recomputed/n_capped, results/amendment-1-validation.json#/checks
- Display values: 47, 0, 400,000

## C6

The first validation, of the sealed run, failed: its fit stopped early (largest gradient 0.011), 2 of 47 ranks were off and the control constant was 0.0025383 instead of 0.0025452.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks, AMENDMENT-1.md
- Display values: 0.011, 2, 47, 0.0025383, 0.0025452

## C7

The sealed run reported a gap of 0.0561 (Newton 0.0671, control 0.1232); it is superseded by the converged-fit amendment.

- Label: actual local execution
- Evidence: results/extension/extension.json#/summary/median_abs_log10_err_newton, results/extension/extension.json#/summary/median_abs_log10_err_control, AMENDMENT-1.md
- Display values: 0.0561, 0.0671, 0.1232

## C8

In the amended run, every one of 2,323 fits ended with a largest gradient of at most 3.0e-12.

- Label: actual local execution
- Evidence: results/amendment-1/fit-stats-baseline.json, results/amendment-1/fit-stats-extension.json, AMENDMENT-1.md
- Display values: 2,323, 3.0e-12

## C9

The amended-run validation passed 25 of 25 checks and rejected 8 of 8 planted corruptions; a clean rerun matched on 47 of 47 rows and 8 of 8 baseline cells.

- Label: clean rerun
- Evidence: results/amendment-1-validation.json#/passed, results/amendment-1-validation.json#/corruption_tests, results/amendment-1-rerun.json#/matched
- Display values: 25, 8, 47

## C10

The data matches the paper: 1,670,250 of 1,670,250 votes and 477,322 of 477,322 judges.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md
- Display values: 1,670,250, 477,322

## C11

llama-13b needs 92 votes to climb 1 place (paper 126) and 326 for 4 places (paper 381).

- Label: actual local execution
- Evidence: results/amendment-1/baseline-2/baseline.json, BASELINE_FIDELITY.md
- Display values: 92, 126, 326, 381, 1, 4

## C12

claude-3-5-sonnet-20240620 needs 737 votes to climb 1 place (paper 322) and does not reach 4 places in 400,000 interactions (paper 3,127); the paper's rank and pair-sampling rules are not stated, so this is a difference in setup.

- Label: actual local execution
- Evidence: results/amendment-1/baseline-2/baseline.json, BASELINE_FIDELITY.md
- Display values: 737, 322, 400,000, 3,127, 1, 4

## C13

One simulation seed per model; seed spread per cohort cell is unrun.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 1
