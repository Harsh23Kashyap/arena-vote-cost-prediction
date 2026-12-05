# Predicting the cost of vote manipulation on a Bradley-Terry leaderboard

An independent study of the paper "Exploring and Mitigating Adversarial Manipulation of Voting-Based Leaderboards" (arXiv 2501.07493v1). It uses the public Chatbot Arena battle file of 14 August 2024.

## Question

The paper simulates an attacker who adds votes for one model until it climbs the ranking. Can a closed-form number, the score shift per adversarial vote taken from the clean Bradley-Terry fit, predict how many votes a 1-place climb costs? It is compared with a vote-count control: predicted cost = c x (score gap to the next model) x (the model's clean vote count).

## Finding

The primary result comes from the amended run (AMENDMENT-1.md), with actual local execution, separately implemented local validation and a clean rerun.

- On 47 of 47 cohort models, the median |log10(predicted / simulated)| is 0.0820 for the Newton prediction and 0.1147 for the control. The gap is 0.0327. The registered target was 0.05, so it is missed by 0.017.
- Sign test: Newton is better for 30 models, the control for 12, with 5 ties. That is 42 discordant pairs, two-sided p = 0.0079. The median paired difference is -0.0247, inside the registered 0.05 tie margin.
- The first, sealed run reported a gap of 0.0561. Its validation failed because its fit stopped before the maximum (largest gradient 0.011), so 2 of 47 ranks were off. The amendment replaced the fit with a converged one (every one of 2,323 fits ended with a largest gradient of at most 3.0e-12) without editing sealed code. The sealed-run result is superseded.

## What was reproduced, extended and built

- Reproduced: the data counts (1,670,250 of 1,670,250 votes, 477,322 of 477,322 judges) and the paper's simulated climb costs for the low-ranked model (llama-13b up 1: 92 votes here, 126 in the paper; up 4: 326 against 381). For the high-ranked model they differ: claude-3-5-sonnet-20240620 up 1 needs 737 votes against 322, and up 4 is not reached in 400,000 interactions against 3,127. The paper does not state its rank or pair-sampling rule, so this is a difference in setup.
- Extended and measured: the Newton prediction against the control on a cohort of 47 models drawn before the run (PROTOCOL.md, sealed in results/freeze.json).
- Application: website/ shows the result, lets a reader pick a cohort model, compares the two predictions against the simulated cost and exports the selected rows with a data hash.

## Run it

```
cd environment && uv sync --frozen && cd ..
uv run --project environment pytest -q tests
PYTHONPATH=../../toolkit python3 -B -m prt check-seal .
python3 validate/validate_amendment_1.py            # needs the aggregated battle file, see environment/README.md
python3 validate/compare_rerun_amendment_1.py
cd website && npm ci && npm run build && npm run check && npm run preview
```

The full simulation is `scripts/run_amendment_1.py` (72 seconds here, both parts). A rerun into a new directory is `scripts/rerun_amendment_1.py <output root> <part>`. The input data is not in this repository; environment/README.md gives its URL, size and md5 and the command that reduces it to per-pair counts.

## Evidence labels

actual local execution; separately implemented local validation; clean rerun; unrun. Each claim in claims.json carries one.

## Limits

One simulation seed per model; seed spread per cohort cell is unrun. Refits every 1,000 interactions make the cost of short climbs coarse. The 47 models share one leaderboard, so they are not fully independent. Only uniform pair sampling and point-estimate ranks were tested.

## Licenses and credits

Our code is MIT (LICENSE). Data and third-party terms are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors.
