# Exposure ledger

What data was looked at, and when, relative to the seal.

| When | What was seen | Purpose |
|---|---|---|
| 2026-12-01, before seal | First 1,500 bytes of the public battle file (2 records) and its HTTP headers | Learn the record layout for the streaming parser |
| 2026-12-01, before seal | Aggregated counts: totals, per-model votes and ranks for the 10 models named in Tables 4 and 5 | Baseline data check |
| 2026-12-01, before seal | 4 development cells: llama-13b up 1 and up 4, claude-3-5-sonnet-20240620 up 1 and up 4 | Baseline ordering check and control constant (run 1: all votes counted; run 2: target and false-positive votes split, 2 false-positive rules) |
| 2026-12-01, before seal | llama-13b up 1 over seeds 1 to 5; Newton predictions for the 2 development models | Discriminating-power check |

No evaluation-cohort model was simulated or had its Newton prediction computed before the seal.
