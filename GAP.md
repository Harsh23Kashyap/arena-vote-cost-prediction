# Gap

Paper: Exploring and Mitigating Adversarial Manipulation of Voting-Based Leaderboards (arXiv 2501.07493v1).

## Demonstrated

- An attacker who can tell which model wrote a response (identity probing above 90% for all evaluated models; bag-of-words detector above 95% for most of 22 models) can vote only when the target appears.
- In an offline replay on 1,670,250 deduplicated Chatbot Arena votes, with a Bradley-Terry refit every 1,000 interactions and a 95% accurate detector, moving a model up 1 place takes under 1,000 adversarial votes, and up to 4 places rarely over 5,000 (Tables 4 and 5).
- Low-ranked models are cheaper to move: llama-13b up 4 places takes 381 votes, the rank-5 model up 4 places takes 3,127.
- Assumptions: near-uniform pair sampling, no bot protection, passive attacker on non-detection, point ranks (the paper does not say whether confidence intervals are used).

## Reproducible here

- The vote replay, on the public 20240814 battle file streamed into aggregated counts (the paper's own deduplicated set is not released), with a reimplemented Bradley-Terry fit and attacker loop. CPU only.
- Not reproducible here: the detector experiments (they need 22 model APIs and paid calls) and the defenses that depend on Arena's private user logs.

## Weakness

- The paper reports vote counts per cell but gives no account of why a given cell costs what it costs. Its text points at vote count per model ("models with many votes are often harder to displace"), but vote count alone cannot explain why claude-3-5-sonnet-20240620 needs 322 votes to climb 1 place while gpt-4o-mini-2024-07-18, with fewer votes (19,307 versus 47,703), needs 1,236 for its 1-place climb.
- Each cell is a single simulation with no reported seed spread, so the run-to-run variation of a count is unknown.

## Prior work

- Zhao, Rush and Goyal, Challenges in Trustworthy Human Evaluation of Chatbots (arXiv 2412.04363), cited in the paper as concurrent work: targeted voting on 55k votes and fewer than 5 models. Not read in this package.
- No search for later work at quick depth.

## Outcomes

- Useful: a closed-form prediction from the clean leaderboard (score gap divided by the score shift each adversarial vote causes, from the Bradley-Terry Hessian) ranks and sizes the simulated costs better than the vote-count explanation. That gives a cheap per-model vulnerability score with no simulation.
- Tie: both predictors land within the stated equivalence margin of each other.
- Failure: the closed form is worse than vote count alone, or the baseline does not show the paper's ordering, in which case the extension is not run.
