# Paper selection

Checked 2026-12-01. Quick depth: at most 2 candidates, first one that passes the feasibility gate is chosen.

## Candidate 1: Exploring and Mitigating Adversarial Manipulation of Voting-Based Leaderboards

- Venue and year: arXiv preprint 2501.07493v1, 13 Jan 2025 (ICLR 2025 style file in the source; venue acceptance not checked)
- Open access: https://arxiv.org/abs/2501.07493v1
- Authors (13): Yangsibo Huang, Milad Nasr (lead authors, Google), then alphabetical: Anastasios Angelopoulos (UC Berkeley), Nicholas Carlini (Google), Wei-Lin Chiang (UC Berkeley), Christopher A. Choquette-Choo (Google), Daphne Ippolito (Carnegie Mellon University), Matthew Jagielski (Google), Katherine Lee (Google), Ken Ziyu Liu (Stanford University), Ion Stoica (UC Berkeley), Florian Tramer (ETH Zurich), Chiyuan Zhang (Google).
- Professor's position: author 11 of 13, in the alphabetical block; affiliation UC Berkeley as printed on page 1. His homepage lists Chatbot Arena, the system studied, as a current project.
- Code: no code release is linked from the paper or its source bundle. The Bradley-Terry fit Chatbot Arena uses is public in FastChat (https://github.com/lm-sys/FastChat, LICENSE read: Apache License 2.0), file fastchat/serve/monitor/rating_systems.py. The attacker simulation must be reimplemented from the paper text.
- Data: the paper uses an anonymized, deduplicated Chatbot Arena vote set (1,670,250 votes, 477,322 users, 6,895 model pairs) that is not released. Public substitutes:
  - clean_battle_20240814_public.json from https://storage.googleapis.com/arena_external_data/public/ (2,131,976,365 bytes; fields model_a, model_b, winner, anony, dedup_tag). No license is stated at the download URL, so it stays in the shared cache and is never redistributed. Its date and model names match the paper's leaderboard (chatgpt-4o-latest, gemini-1.5-pro-exp-0801, gpt-4o-mini-2024-07-18).
  - lmarena-ai/arena-human-preference-140k on Hugging Face, license cc-by-4.0, not gated: the licensed fallback, at a smaller scale.

### Feasibility gate
- Authorship: pass (verified on the arXiv page and the PDF title page).
- Access: pass (arXiv PDF and LaTeX source downloaded).
- Artifact: partial. No official code; the rating fit is Apache-2.0 pip code (scipy, numpy, pandas), and the simulation loop is short enough to reimplement from Section 3.1.
- Data: pass with a caveat. A public vote file from the same date exists but is not the paper's exact deduplicated set and has no stated license; a cc-by-4.0 set exists as fallback.
- Compute fit: pass. Bradley-Terry over about 7,000 aggregated (pair, outcome) rows is a small L-BFGS problem; the paper refits every 1,000 interactions, and the largest table cell is 237,000 interactions, so at most 237 refits per objective. Conservative estimate for the primary experiment (Table 5, 5 low-ranked models): under 10 minutes on CPU, plus a one-time streaming parse of the 2.1 GB file (needs ijson or a chunked reader; json.load of the whole file is not safe on memory). Clean rerun fits in the 30-minute budget once the parsed votes are cached.
- Scale: the effect (a few hundred to a few thousand adversarial votes move a model by 1 to 4 ranks) depends on the vote counts per model, which the public file preserves at full scale. No GPU and no wall-clock claim.
- Result: PASS.

### Substance scores
- Scientific value: 22 of 30 (a count result on how cheap leaderboard manipulation is; directly checkable)
- Centrality to the professor: 18 of 25 (Chatbot Arena is his listed project; he is a middle, alphabetical author)
- Headroom: 15 of 20 (unreleased code and data leave room for an independent replay, sensitivity to tie handling, and the paper's untested assumptions such as 95% symmetric detector error)
- Scale invariance: 12 of 15 (public data at the same scale and date; exact counts may differ because the deduplication differs)
- Application and fit: 8 of 10 (CPU only, pip tools, minutes not hours)
- Total: 75 of 100

## Candidate 2: S*: Test Time Scaling for Code Generation (arXiv 2502.14382)

Not evaluated. Candidate 1 passed the gate first, and the speed-first rule says to take the first paper that passes.

## Chosen paper

Chosen paper: Exploring and Mitigating Adversarial Manipulation of Voting-Based Leaderboards (arXiv 2501.07493v1).

Why it won: it passed the gate first, and its primary result (votes and interactions needed to move a model's rank, Tables 4 and 5) is a count from a Bradley-Terry simulation that can be replayed on public Chatbot Arena vote data. That is the trace-and-count kind of systems result the brief prefers over GPU serving or timing claims.
