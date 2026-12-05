# Protocol

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 after the development-slice baselines (results/baseline/ and results/baseline-2/, see BASELINE_FIDELITY.md) and before any evaluation-cohort run. The extension runner is sealed with this file and has not been executed.

## Question

Does the score shift each adversarial vote causes, computed in closed form from the clean Bradley-Terry fit, explain the per-model cost of a 1-place leaderboard climb better than the vote-count explanation the paper gives?

## Hypothesis

Each adversarial win moves the target's score by about H^-1 g (H: likelihood Hessian at the clean fit, which grows with the target's games and their p(1-p) information; g: gradient of one extra win against a uniformly drawn opponent). The 1-place cost is the score gap to the next model divided by the per-vote shift of the gap. This one-step Newton prediction has a lower median absolute log10 error against the simulated cost than the control.

## Data

Public Chatbot Arena battle file clean_battle_20240814_public.json (2,131,976,365 bytes, md5 hex 58a61f2aca75b70085ad12fa9cee0e68), streamed once into aggregated (model_a, model_b, outcome) counts with anony true and dedup_tag.sampled true. Stored only as cache/arena/battles_20240814_agg.json in the shared cache. No stated license: used locally, never redistributed.

## Evaluation cohort

Rule fixed now: from every model with point-estimate rank 2 or lower on the clean fit, excluding the 2 development-slice models (llama-13b, claude-3-5-sonnet-20240620), draw 47 models without replacement with numpy default_rng(2026). Implemented in scripts/run_extension.py, function cohort. The development slice (the 4 baseline cells) was the only data looked at before this seal.

## Methods

- Clean fit: Bradley-Terry point estimates, base 10, scale 400, ties as half a win each side (src/arena_sim.py, fit_bt).
- Simulated cost: simulate_up with goal rank one above the start rank, detector accuracy 0.95, uniform pair sampling, false-positive rule random (a false detection votes for a random side), refit every 1,000 interactions, cap 400,000 interactions, seed 1 plus the model index. The cost is the count of votes for the target only; false-positive votes are kept as fp_votes. This definition was fixed before the seal from the paper's Table 8 (BASELINE_FIDELITY.md, Verdict).
- Newton prediction: newton_votes_to_pass at the clean fit.
- Mechanism check: for each cohort model the sign of the per-vote gap shift must be positive (a vote for the target narrows the gap); any non-positive value is reported as a mechanism failure for that model.

## Control

Vote-count explanation, equally informed: predicted cost = c x (score gap to the next model) x (target's clean vote count), with one constant c set as the geometric mean over the 2 development-slice 1-place cells in results/baseline-2/baseline.json (false-positive rule random). It uses the same clean fit and the same gap; it only drops the Hessian structure.

## Primary endpoint

Median over usable cohort models of |log10(predicted / simulated)|, Newton versus control. Numerical target: Newton median error at least 0.05 lower than the control's (0.05 log10 is a factor of 1.12).

## Analysis plan

- Independent unit: one cohort model (one simulated climb). No clustering; models share one leaderboard, which is acknowledged as a dependence.
- Paired comparison: per model, d = error_newton minus error_control. Sign test on the count of models with d < 0 versus d > 0 (discordant pairs); models with |d| < 0.01 are counted as ties and dropped from the sign test.
- Sample size: a two-sided sign test at alpha 0.05 with power 0.8 to detect 70% of pairs favoring one side needs about 47 discordant pairs ((0.98 + 0.842 x 0.458) / 0.2, squared, is 46.7); cohort size 47.
- Discordant-pair floor: at least 30 discordant pairs, otherwise inconclusive.
- Equivalence margin for a tie: |median d| below 0.05.
- Seeds: cohort seed 2026; simulation seed 1 plus model index.
- Inconclusive: fewer than 30 discordant pairs, fewer than 40 usable models (reached and votes above 0), or a baseline verdict that failed the ordering condition.

## Secondary measures

- Spearman correlation of each predictor with the simulated cost.
- Interactions per climb and wall time per cell.
- Count of cohort models that hit the 400,000-interaction cap.

## Costs

CPU only. The 8 development cells of run 2 took 0.07 to 1.35 seconds each, 4.5 seconds for the whole run including the clean fit; the cohort is 47 cells of the same kind, so under 2 minutes is expected. No paid API, no GPU.

## Rerun tolerance

A clean rerun with the same seeds must reproduce every simulated vote count exactly (the simulation is deterministic given the seed and the aggregated input) and both median errors to within 0.001.

## Failure handling

A crashed or capped cell is kept in progress.jsonl and counted as unusable, never retried with another seed. Any change to code, cohort or analysis after the seal is written as AMENDMENT-1.md with a new results directory; the sealed run is kept.

## Validation scope

Validates the closed-form predictor against this package's own reimplemented simulation on the public 20240814 vote file, not against the paper's unreleased simulation or data. Rank is point-estimate rank. Results say nothing about the detector stage or real-world attacks.

## Unrun

- The extension itself: cd <workspace>/toolkit && python3 -m prt heavy -- bash -c "cd . && uv run --project environment python scripts/run_extension.py"
- Seed spread for each cohort cell (one seed per model only).
- Confidence-interval ranks and non-uniform pair sampling (IDEAS.md candidates 3 and 4).
