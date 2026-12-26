"""Checks on small made-up data, where the right answer is known."""
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

sys.path.insert(0, str(Path(__file__).parents[1]))
from run_local import load_methods  # noqa: E402

M = load_methods()


def sales(growth=0.0, seed=1, branches=60, weeks=40):
    rng = np.random.default_rng(seed)
    level = rng.lognormal(8, 0.5, (branches, 1))
    trend = np.exp(growth * np.arange(weeks))
    types = np.repeat(["A", "B", "C"], branches // 3)
    return level * trend * rng.lognormal(0, 0.1, (branches, weeks)), types


def share_worked(Y, types, method, effect, pilots=300):
    rng, hits = np.random.default_rng(2), 0
    for _ in range(pilots):
        t = int(rng.integers(M["PRE"], Y.shape[1] - M["POST"] + 1))
        pilot = np.sort(rng.choice(len(Y), M["SIZE"], replace=False))
        hits += next(lo > 0 for e, m, _, lo, _ in M["run_pilot"](Y, types, t, pilot) if (e, m) == (effect, method))
    return hits / pilots


def test_interval_matches_scipy():
    x, y = np.random.default_rng(3).normal(size=10), np.random.default_rng(4).normal(size=50)
    one, two = stats.ttest_1samp(x, 0).confidence_interval(), stats.ttest_ind(x, y, equal_var=False).confidence_interval()
    assert M["interval"](x)[1:] == pytest.approx((one.low, one.high))
    assert M["interval"](x, y)[1:] == pytest.approx((two.low, two.high))


def test_growth_fools_before_after_but_not_matched():
    Y, types = sales(growth=0.01)
    assert share_worked(Y, types, "before_after", 0.0) > 0.5
    assert share_worked(Y, types, "matched_did", 0.0) < 0.08


def test_large_quiet_lift_is_found():
    Y, types = sales()
    assert share_worked(Y, types, "matched_did", 0.10) > 0.8


def test_matches_are_never_pilots_and_share_the_type():
    Y, types = sales()
    pilot = np.arange(0, 60, 6)
    match = M["closest"](Y, types, 10, pilot)
    assert not np.isin(match, pilot).any()
    assert (types[match] == types[pilot][:, None]).all()


def test_plan_is_repeatable_and_inside_the_window():
    Y, _ = sales()
    a, b = (M["plan_pilots"](Y, np.random.default_rng(M["SEED"])) for _ in range(2))
    assert len(a) == 2 * M["N"]
    assert all(x[:3] == y[:3] and (x[3] == y[3]).all() for x, y in zip(a, b))
    assert all(M["PRE"] <= t <= Y.shape[1] - M["POST"] for _, _, t, _ in a)
