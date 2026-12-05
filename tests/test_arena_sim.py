import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import arena_sim as sim  # noqa: E402


def three_models():
    W = np.array([[0, 60, 70], [40, 0, 60], [30, 40, 0]], dtype=float)
    return W


def test_fit_orders_by_strength():
    s = sim.fit_bt(three_models())
    assert list(sim.ranks(s)) == [1, 2, 3]
    assert abs(s.mean() - sim.INIT) < 1e-6


def test_fit_matches_two_player_closed_form():
    W = np.array([[0, 75], [25, 0]], dtype=float)
    s = sim.fit_bt(W)
    assert s[0] - s[1] == pytest.approx(400 * np.log10(3), abs=0.05)


def test_simulation_moves_bottom_model_up():
    W = three_models()
    out = sim.simulate_up(W, target=2, goal_rank=2, rng=np.random.default_rng(0), refit_every=50)
    assert out["reached"] and out["votes"] > 0
    assert out["interactions"] % 50 == 0


def test_newton_prediction_is_positive_and_finite():
    v = sim.newton_votes_to_pass(three_models(), target=2, rival=1)
    assert 0 < v < 1000
