# Substance

## What an expert learns

With a converged Bradley-Terry fit, a one-step Newton score shift predicts the cost of a 1-place leaderboard climb with lower error than a vote-count rule for 30 of 42 discordant models, but the median gain (0.0327 log10 over 47 models) misses the registered 0.05 target.

## Strongest objection

The simulated cost is quantized: refits happen every 1,000 interactions and each model has one seed, so many climbs end in the first block or two, and the cost being predicted is coarse. The comparison also depends on the fit converging. An early-stopping fit moved the gap from 0.0327 to 0.0561, across the target. The prediction error is therefore sensitive to optimizer settings at the scale of the margin.

## Auditor verdict

Accept (auditor, 2026-12-02). The question is specific, the target is registered, and the amended result is reported as a miss (gap 0.0327 against 0.05 on 47 of 47 models) with the sealed 0.0561 shown as superseded and the reason stated. The objection above is the honest limit: one seed per model and a cost quantized to 1,000-interaction refits. It is not thin: the sign test (30 vs 12, p 0.0079) is a measured result a reader can check.
