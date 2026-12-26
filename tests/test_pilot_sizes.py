"""Checks on version 2, on small made-up data."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
import pilot_sizes as ps  # noqa: E402
from run_local import load_methods  # noqa: E402


@pytest.fixture(scope="module")
def data():
    rng = np.random.default_rng(1)
    level = rng.lognormal(8, 0.5, (90, 1))
    return level * rng.lognormal(0, 0.1, (90, 40)), np.repeat(["A", "B", "C"], 30)


def test_same_verdicts_as_version_1(data):
    Y, types = data
    v1 = load_methods()
    pilot = np.arange(0, 90, 9)
    old = {(m, e): x for e, m, *x in v1["run_pilot"](Y, types, 12, pilot)}
    for method, *x in ps.run_pilot(Y, types, 12, pilot, weeks=8):
        for effect in (0.0, 0.05, 0.10):
            assert np.add(x, np.log1p(effect)) == pytest.approx(old[method, effect])


@pytest.mark.parametrize("choice", ps.CHOICES)
@pytest.mark.parametrize("size", ps.SIZES)
def test_plan(data, choice, size):
    Y, _ = data
    plan = list(ps.plan_pilots(Y, choice, size))
    assert len(plan) == ps.PILOTS
    for _, t, pilot in plan:
        assert ps.PRE <= t <= Y.shape[1] - max(ps.LENGTHS)
        assert len(np.unique(pilot)) == size
        if choice == "strong":
            sales = Y[:, t-ps.PRE:t].mean(axis=1)
            assert (sales[pilot] >= np.median(sales)).all()


def test_tables(data, monkeypatch):
    monkeypatch.setattr(ps, "PILOTS", 40)
    res = ps.run_all(*data, [f"w{i:02}" for i in range(40)])
    gold = ps.summarise(res)
    trust = ps.trust(gold)
    assert (len(res), len(gold), len(trust)) == (360 * 40, 360, 72)
    assert (gold["low"] <= gold["said_worked"]).all() and (gold["said_worked"] <= gold["high"]).all()
    assert trust.loc[trust["false_lift"] > 0.05, "smallest_lift_found"].isna().all()
