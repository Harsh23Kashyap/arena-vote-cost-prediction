# Ideas

## Candidates

1. Closed-form attack cost: predict the votes needed for a 1-place climb from the clean fit (score gap to the next model over the one-step Newton score shift per adversarial vote) and compare it with the simulated count across many models. Cheap, CPU only, tests a mechanism the paper does not state.
2. Seed spread: rerun each Table 5 cell over 20 seeds and report the interquartile range of the vote count, to show how much of the table is sampling noise.
3. Confidence-interval ranks: repeat the Table 5 cells with FastChat-style rank (1 plus the number of models whose lower bound beats this model's upper bound) instead of point ranks, and measure how many more votes a CI-rank climb needs.
4. Non-uniform sampling: weight pair sampling by the historical interaction rate of each model, as the paper notes new models are sampled more often, and measure the change in interactions per cell.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Zhao, Rush and Goyal, Challenges in Trustworthy Human Evaluation of Chatbots (arXiv 2412.04363), which studies targeted voting at 55k votes and under 5 models; its content was not read here, so overlap with candidate 1 is unchecked.

## Chosen hypothesis

Candidate 1. Mechanism: each adversarial win moves the target's Bradley-Terry score by about H^-1 g, where H is the Hessian of the likelihood at the clean fit (it grows with the target's vote count and with how informative its matchups are, p(1-p) per game) and g is the gradient of one extra win. The votes needed to pass the next model are then the score gap divided by that per-vote shift.

Hypothesis: across an evaluation cohort of models, the Newton prediction matches the simulated 1-place climb cost more closely than a control that uses only the vote-count explanation (votes needed proportional to gap times own vote count, one constant fit on the development slice).

Outcomes that can be told apart:
- Supported: median absolute log10 error of the Newton prediction is lower than the control's by more than the equivalence margin.
- Tie: the two errors differ by less than the margin.
- Refuted: the control's error is lower by more than the margin.
