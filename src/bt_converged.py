"""Converged Bradley-Terry fit for AMENDMENT-1.

Same model and objective as arena_sim.fit_bt (base 10, scale 400, mean 1000, ties as half wins).
The sealed fit stops on L-BFGS-B's relative-reduction rule with a max gradient near 0.01. This fit
runs L-BFGS-B with that rule disabled, then Newton steps on the full Hessian, and refuses to return
unless the max absolute gradient is at most GRAD_TOL.
"""
import numpy as np
from scipy.optimize import minimize

import arena_sim as sim

GRAD_TOL = 1e-8
MAX_NEWTON = 50
STATS = {"fits": 0, "max_grad_seen": 0.0, "newton_steps": 0}


def _hessian(s, W):
    n = W.shape[0]
    d = sim.ALPHA * (s[:, None] - s[None, :])
    p = 1.0 / (1.0 + np.exp(-d))
    c = sim.ALPHA**2 * (W + W.T) * p * (1.0 - p)
    # The loss is flat along the all-ones direction; the rank-one term pins the mean.
    return np.diag(c.sum(axis=1)) - c + np.ones((n, n)) / n


def fit_bt_converged(W, start=None):
    n = W.shape[0]
    x0 = np.zeros(n) if start is None else start - sim.INIT
    res = minimize(sim._loss_grad, x0, args=(W,), jac=True, method="L-BFGS-B",
                   options={"maxiter": 20000, "maxfun": 40000, "ftol": 0.0, "gtol": 1e-11})
    s = res.x - res.x.mean()
    _, g = sim._loss_grad(s, W)
    steps = 0
    while np.abs(g).max() > GRAD_TOL and steps < MAX_NEWTON:
        s = s - np.linalg.solve(_hessian(s, W), g)
        s = s - s.mean()
        _, g = sim._loss_grad(s, W)
        steps += 1
    gmax = float(np.abs(g).max())
    if gmax > GRAD_TOL:
        raise RuntimeError(f"Bradley-Terry fit not converged: max |grad| {gmax:.3e} > {GRAD_TOL}")
    STATS["fits"] += 1
    STATS["newton_steps"] += steps
    STATS["max_grad_seen"] = max(STATS["max_grad_seen"], gmax)
    return s + sim.INIT
