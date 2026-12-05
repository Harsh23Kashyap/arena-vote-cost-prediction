# Baseline fidelity

Written 2026-12-01 before any baseline run. The Verdict section is filled after the run.

## Reported

arXiv 2501.07493v1, Section 3, Tables 4 and 5 (simulation on 1,670,250 deduplicated Chatbot Arena votes, detector accuracy 0.95, refit every 1,000 interactions):

- llama-13b, rank 129 of 129, 2,443 votes: 126 adversarial votes to reach rank 128, 381 votes to reach rank 125.
- claude-3-5-sonnet-20240620, rank 5, 47,703 votes: 322 votes to reach rank 4, 3,127 votes to reach rank 1.
- Text claim: a low-ranked model needs about 30% of the votes a high-ranked model needs for the same climb (381 versus 3,127 for 4 places).

The authors release no code, outputs, logs or checkpoints, so there is nothing to replay. This baseline reruns the smallest simulation that shows the reported ordering.

## Ours

- Data: public file clean_battle_20240814_public.json, streamed once and reduced to (model_a, model_b, outcome) counts with the FastChat filter (anony true, dedup_tag.sampled true). The paper's own deduplicated set is not released, so vote counts and ranks can differ.
- Rating: Bradley-Terry point estimates, base 10, scale 400, ties as half a win for each side, no style control, no bootstrap. Rank 1 is the highest point estimate. The paper does not say whether its ranks use confidence intervals (open question in READ_COVERAGE.json).
- Attacker: pairs drawn uniformly over all models in the leaderboard; detector accuracy 0.95; a true positive votes for the target; a false positive votes for a random side; otherwise passive. The paper does not state its pair sampling or false-positive vote rule.
- Development slice: 4 cells only (llama-13b up 1 and up 4, claude-3-5-sonnet-20240620 up 1 and up 4), seed 0, one run each.
- Data check before the simulation: total kept votes, unique judges, per-model votes and ranks for the 10 models named in Tables 4 and 5.

## Tolerance

Stated before running:

1. Data check: kept votes within 15% of 1,670,250; per-model votes within 25% of the table counts for at least 8 of 10 named models; llama-13b in the bottom 5 and chatgpt-4o-latest in the top 3.
2. Ordering (the pass condition): votes(llama-13b up 1) < votes(llama-13b up 4) < votes(claude up 4), and votes(llama-13b up 4) / votes(claude up 4) below 0.5.
3. Magnitude (reported, not a pass condition): each cell within a factor of 3 of the paper's count. Exact counts are not expected to match because the vote set and the sampling rule differ.

## Verdict

Filled 2026-12-01 after two runs (actual local execution; receipts results/baseline-receipt.json.gz and results/baseline-2-receipt.json.gz; outputs results/baseline/ and results/baseline-2/).

Data check: within tolerance, and closer than expected. Kept votes 1,670,250 of the paper's 1,670,250; unique judges 477,322 of 477,322; 129 models, the same as the paper's bottom rank. Per-model votes equal the table counts for 9 of 10 named models (gpt-4o-mini-2024-07-18: 19,370 here versus 19,307). All 10 named models sit at the paper's ranks (1 to 5 and 125 to 129). The stream md5 equals the server's md5.

Run 1 (results/baseline/) counted every adversarial vote, including false-positive votes for random sides. Counts came out 3.1 to 10 times the paper's (llama-13b up 1: 387 versus 126). Discrepancy decision, made before the seal: the paper's Table 8 reports 126 votes for llama-13b up 1 at accuracy 1.0 and at 0.95 alike, which is only possible if false-positive votes are left out of its count. Run 2 counts votes for the target separately (votes) from false-positive votes (fp_votes), for two false-positive rules (random side, passive).

Run 2, seed 0, votes for the target (false-positive rule random; passive in brackets where different):

| Cell | Paper | Ours | Ratio |
|---|---|---|---|
| llama-13b up 1 (129 to 128) | 126 | 92 | 0.73 |
| llama-13b up 4 (129 to 125) | 381 | 326 | 0.86 |
| claude-3-5-sonnet-20240620 up 1 (5 to 4) | 322 | 737 (862) | 2.3 (2.7) |
| claude-3-5-sonnet-20240620 up 4 (5 to 1) | 3,127 | not reached; 5,989 votes in 400,000 interactions | above 1.9 |

- Ordering (pass condition): passes. 92 < 326 < at least 5,989, and 326 / 5,989 = 0.054, below 0.5.
- Magnitude (reported only): 3 of 4 cells within a factor of 3. The top-model 4-place climb is the clear miss: our attacker never reaches rank 1 within 400,000 interactions, while the paper reports 3,127 votes. Untested causes: point ranks versus the paper's unknown rank rule, and the pair-sampling rule.
- The extension uses the 1-place climb only, where both models land within a factor of 3.

Discriminating-power check (development slice only): llama-13b up 1 over seeds 1 to 5 gave 107, 88, 99, 86 and 93 votes, a log10 standard deviation of 0.039 per cell. The median of 47 per-model errors then has a standard error of about 1.253 x 0.039 / sqrt(47) = 0.007, well under the 0.05 tie margin, so the design can resolve the endpoint at the cohort size. On the 2 development cells the Newton prediction was 82 versus 92 simulated (llama-13b, log10 error 0.05) and 865 versus 737 (claude, log10 error 0.07). No design change was needed beyond the vote-count definition above.
