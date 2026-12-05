# Findings

Paper: Exploring and Mitigating Adversarial Manipulation of Voting-Based Leaderboards (arXiv 2501.07493v1). Question tested here: does a closed-form score shift per adversarial vote, taken from the clean Bradley-Terry fit, predict the cost of a 1-place climb better than a vote-count rule?

## Primary result (amended run, actual local execution, separately implemented local validation, clean rerun)

On 47 of 47 usable cohort models, the median |log10(predicted / simulated)| is 0.0820 for the Newton prediction and 0.1147 for the vote-count control. The gap is 0.0327. The registered target was a gap of at least 0.05, so the target is missed by 0.017.

- Paired: median per-model difference -0.0247, inside the registered 0.05 tie margin.
- Sign test: Newton better for 30 models, control better for 12, 5 ties (|d| < 0.01). That gives 42 discordant pairs, above the floor of 30. Two-sided binomial p = 0.0079.
- Mechanism check: the per-vote gap shift is positive for 47 of 47 models. 0 of 47 climbs hit the 400,000-interaction cap.
- Precision: the development-slice seed spread puts the standard error of the median at about 0.007. The 0.017 miss is larger than that, so this is a clear miss and not an inconclusive result.

Reading: Newton has the lower error for more models (30 of 42 discordant pairs), but the median gain is smaller than the registered target.

## Control

Predicted cost = c x (score gap to the next model) x (target's clean vote count). It uses the same fit and the same gap. The constant c = 0.0025452 comes from the 2 development-slice 1-place cells, refit with the converged fit.

## What failed

- The first validation, of the sealed run, failed (results/extension-validation.json, passed false). It is kept unedited. The cause was the sealed Bradley-Terry fit (L-BFGS-B, gtol 1e-9). It stopped before the maximum, with a largest gradient of 0.011. Because of that, 2 of 47 cohort ranks were off, the control constant was 0.0025383 instead of 0.0025452, and the control predictions were off by more than 0.1% in 45 of 47 rows.
- That sealed run reported Newton 0.0671 and control 0.1232, a gap of 0.0561, which would have met the target. AMENDMENT-1.md (2026-12-02) replaced the fit with a converged one. The sealed code was not edited. Every one of 2,323 fits ended with a largest gradient of at most 3.0e-12, and the gap fell to 0.0327. The sealed-run result is superseded.
- The validation of the amended run passed 25 of 25 checks and rejected 8 of 8 planted corruptions. A clean rerun of the amended run matched exactly on all 47 rows and all 8 baseline cells.

## Baseline against the paper

The data matches the paper: 1,670,250 of 1,670,250 votes, 477,322 of 477,322 judges, and 9 of 10 named models with equal vote counts. For the low-ranked model, the simulated climb costs are close to Tables 4 and 5: llama-13b up 1 needs 92 votes here against 126 in the paper, and up 4 needs 326 against 381. For the high-ranked model they are not. claude-3-5-sonnet-20240620 up 1 needs 737 votes here against 322. Up 4 was not reached in 400,000 interactions (5,989 votes), against 3,127 in the paper. This is a difference in setup. The paper does not state its rank rule or its pair-sampling rule, and both are untested here. The amended fit left all 8 baseline vote counts unchanged.

## Limits

- One simulation seed per model.
- Refits happen every 1,000 interactions, so climbs that finish in the first block have a coarse cost (minimum 1,000 interactions, median 6,000).
- The 47 models share one leaderboard, so the units are not fully independent.
- The vote count includes votes for the target only, a rule taken from the paper's Table 8.
- Only uniform pair sampling and point-estimate ranks were tested.

## Unrun

- Seed spread per cohort cell.
- The validator over the rerun directory: python3 validate/validate_amendment_1.py --ext results/rerun-2 (no --write).
- Confidence-interval ranks and non-uniform pair sampling (IDEAS.md candidates 3 and 4).
