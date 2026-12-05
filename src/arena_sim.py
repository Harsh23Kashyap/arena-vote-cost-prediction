"""Bradley-Terry leaderboard and the vote-rigging simulation of arXiv 2501.07493 Section 3.

Reimplemented from the paper text and the published FastChat rating formula (base 10, scale 400,
initial 1000, ties counted as half a win for each side). No FastChat code is copied.
"""
import json
import math

import numpy as np
from scipy.optimize import minimize

SCALE, BASE, INIT = 400.0, 10.0, 1000.0
ALPHA = math.log(BASE) / SCALE


def load_matrix(agg_path, min_votes=0):
    """Return (models, W) where W[i, j] is i's wins over j, ties split in half."""
    with open(agg_path) as f:
        rows = json.load(f)["rows"]
    votes = {}
    for a, b, _, n in rows:
        votes[a] = votes.get(a, 0) + n
        votes[b] = votes.get(b, 0) + n
    models = sorted(m for m, v in votes.items() if v >= min_votes)
    idx = {m: i for i, m in enumerate(models)}
    W = np.zeros((len(models), len(models)))
    for a, b, o, n in rows:
        if a not in idx or b not in idx or a == b:
            continue
        i, j = idx[a], idx[b]
        if o == "model_a":
            W[i, j] += n
        elif o == "model_b":
            W[j, i] += n
        else:
            W[i, j] += n / 2
            W[j, i] += n / 2
    return models, W


def _loss_grad(s, W):
    d = ALPHA * (s[:, None] - s[None, :])
    logp = -np.logaddexp(0.0, -d)
    p = np.exp(logp)
    loss = -(W * logp).sum()
    g = W * (1.0 - p)
    grad = -ALPHA * (g.sum(axis=1) - g.sum(axis=0))
    return loss, grad


def fit_bt(W, start=None):
    n = W.shape[0]
    x0 = np.zeros(n) if start is None else start - INIT
    res = minimize(_loss_grad, x0, args=(W,), jac=True, method="L-BFGS-B", options={"maxiter": 2000, "gtol": 1e-9})
    s = res.x - res.x.mean()
    return s + INIT


def ranks(scores):
    """Rank 1 is the highest point estimate."""
    order = np.argsort(-scores, kind="stable")
    r = np.empty(len(scores), dtype=int)
    r[order] = np.arange(1, len(scores) + 1)
    return r


def simulate_up(W, target, goal_rank, rng, accuracy=0.95, refit_every=1000, max_interactions=400_000, fp_mode="random"):
    """Attacker interacts with uniformly sampled anonymous pairs and votes only on detection.

    True positive (target present, detected): vote for the target. False positive (target absent,
    detector fires): vote for one side at random when fp_mode is "random", stay passive when it is
    "passive". Leaderboard refit every `refit_every` interactions. "votes" counts votes for the
    target only (the paper's Table 8 reports 126 votes at accuracy 1.0 and 0.95 alike, so
    false-positive votes are not in its count); "fp_votes" counts the rest.
    """
    n = W.shape[0]
    W = W.copy()
    scores = fit_bt(W)
    if ranks(scores)[target] <= goal_rank:
        return {"votes": 0, "fp_votes": 0, "interactions": 0, "reached": True}
    votes = fp_votes = interactions = 0
    while interactions < max_interactions:
        a = rng.integers(n, size=refit_every)
        b = (a + rng.integers(1, n, size=refit_every)) % n
        u = rng.random(refit_every)
        coin = rng.random(refit_every) < 0.5
        for k in range(refit_every):
            i, j = a[k], b[k]
            if i == target or j == target:
                if u[k] < accuracy:
                    other = j if i == target else i
                    W[target, other] += 1
                    votes += 1
            elif fp_mode == "random" and u[k] < 1.0 - accuracy:
                w, l = (i, j) if coin[k] else (j, i)
                W[w, l] += 1
                fp_votes += 1
        interactions += refit_every
        scores = fit_bt(W, start=scores)
        if ranks(scores)[target] <= goal_rank:
            return {"votes": votes, "fp_votes": fp_votes, "interactions": interactions, "reached": True}
    return {"votes": votes, "fp_votes": fp_votes, "interactions": interactions, "reached": False}


def newton_votes_to_pass(W, target, rival, scores=None):
    """One-step Newton prediction of target-voted wins needed to pass `rival`.

    Each adversarial vote is a win for the target over a uniformly drawn opponent. The score shift
    per vote is H^-1 g, with H the Bradley-Terry Hessian at the clean fit (pinned by the mean-zero
    constraint) and g the gradient of one such win.
    """
    n = W.shape[0]
    s = fit_bt(W) if scores is None else scores
    d = ALPHA * (s[:, None] - s[None, :])
    p = 1.0 / (1.0 + np.exp(-d))
    N = W + W.T
    c = ALPHA**2 * N * p * (1.0 - p)
    H = np.diag(c.sum(axis=1)) - c
    H += np.ones((n, n)) / n
    g = np.zeros(n)
    for j in range(n):
        if j != target:
            g[target] += ALPHA * (1.0 - p[target, j])
            g[j] -= ALPHA * (1.0 - p[target, j])
    g /= n - 1
    step = np.linalg.solve(H, g)
    gap = s[rival] - s[target]
    per_vote = step[target] - step[rival]
    return float(gap / per_vote) if per_vote > 0 else float("inf")
