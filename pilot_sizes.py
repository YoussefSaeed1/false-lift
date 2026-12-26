"""Version 2: how many branches and weeks does a pilot need?

The rules are in PROTOCOL_V2.md. The three methods are the ones of version 1. The only
differences are the pilot size, the pilot length, the added effects and the pool of strong branches.
"""
import numpy as np
import pandas as pd
from scipy import stats

RULES_LOCKED = False                    # becomes True only after PROTOCOL_V2.md is tagged

PRE, MATCHES, PILOTS, BOOT, SEED = 8, 3, 1000, 2000, 20261227
SIZES = [5, 10, 20, 40]                 # pilot branches
LENGTHS = [4, 8, 12]                    # weeks after the start
EFFECTS = [0.0, 0.05, 0.10, 0.15, 0.20]
CHOICES = ["random", "strong"]
KEYS = ["choice", "method", "branches", "weeks", "effect"]


def plan_pilots(Y, choice, size):
    """Start week and pilot branches of 1,000 pilots. All lengths use the same pilots."""
    n_branches, n_weeks = Y.shape
    rng = np.random.default_rng([SEED, CHOICES.index(choice), size])
    for i in range(PILOTS):
        t = int(rng.integers(PRE, n_weeks - max(LENGTHS) + 1))
        pool = np.arange(n_branches)
        if choice == "strong":          # the half with the highest sales in the 8 weeks before
            pool = np.argsort(-Y[:, t-PRE:t].mean(axis=1), kind="stable")[:n_branches // 2]
        yield i, t, np.sort(rng.choice(pool, size, replace=False))


def closest(Y, types, t, pilot):
    """The 3 most similar non-pilot branches for each pilot branch."""
    L = np.log1p(Y[:, t-PRE:t])
    free = np.setdiff1d(np.arange(len(Y)), pilot)
    out = []
    for p in pilot:
        pool = free[types[free] == types[p]]
        pool = pool if len(pool) >= MATCHES else free
        gap = ((L[pool] - L[p]) ** 2).mean(axis=1)
        out.append(pool[np.argsort(gap, kind="stable")[:MATCHES]])
    return np.array(out)


def interval(x, y=None):
    """Estimate and 95% interval (one-sample t, or Welch t if y is given)."""
    est, v, df = x.mean(), x.var(ddof=1) / len(x), len(x) - 1
    if y is not None:
        vy = y.var(ddof=1) / len(y)
        df = (v + vy) ** 2 / (v ** 2 / (len(x) - 1) + vy ** 2 / (len(y) - 1))
        est, v = est - y.mean(), v + vy
    half = stats.t.ppf(0.975, df) * np.sqrt(v)
    return est, est - half, est + half


def run_pilot(Y, types, t, pilot, weeks):
    """The three methods on one pilot, before any effect is added."""
    before = np.log(Y[:, t-PRE:t].mean(axis=1))
    after = np.log(Y[:, t:t+weeks].mean(axis=1))
    change = after - before
    others = np.setdiff1d(np.arange(len(Y)), pilot)
    match = closest(Y, types, t, pilot)
    yield "before_after", *interval(change[pilot])
    yield "pilot_vs_others", *interval(after[pilot], after[others])
    yield "matched_did", *interval(change[pilot] - change[match].mean(axis=1))


def run_all(Y, types, week_names):
    """One row per verdict. An added effect moves the estimate and its interval by log(1 + effect)."""
    rows = [(choice, method, size, weeks, i, week_names[t], est, lo, hi)
            for choice in CHOICES for size in SIZES
            for i, t, pilot in plan_pilots(Y, choice, size)
            for weeks in LENGTHS
            for method, est, lo, hi in run_pilot(Y, types, t, pilot, weeks)]
    base = pd.DataFrame(rows, columns=KEYS[:4] + ["pilot_id", "start_week", "est", "lo", "hi"])
    parts = []
    for effect in EFFECTS:
        shift = np.log1p(effect)
        parts.append(base[KEYS[:4]].assign(
            effect=effect, pilot_id=base["pilot_id"], start_week=base["start_week"],
            estimate=np.expm1(base["est"] + shift), low=np.expm1(base["lo"] + shift),
            high=np.expm1(base["hi"] + shift),
            said_worked=base["lo"] + shift > 0, said_failed=base["hi"] + shift < 0))
    return pd.concat(parts, ignore_index=True)


def summarise(res):
    """Shares with a 95% range from resampling start weeks, as in version 1."""
    week_names = np.sort(res["start_week"].unique())
    k = len(week_names)
    draws = np.random.default_rng(SEED).multinomial(k, np.full(k, 1 / k), size=BOOT)
    out = []
    for key, g in res.groupby(KEYS, sort=True):
        by = g.groupby("start_week")["said_worked"].agg(["size", "sum"]).reindex(week_names, fill_value=0)
        share = (draws @ by["sum"].to_numpy()) / (draws @ by["size"].to_numpy())
        out.append((*key, len(g), g["said_worked"].mean(), *np.percentile(share, [2.5, 97.5]),
                    g["said_failed"].mean(), (g["estimate"] - g["effect"]).abs().mean()))
    return pd.DataFrame(out, columns=KEYS + ["pilots", "said_worked", "low", "high", "said_failed", "avg_miss"])


def trust(gold):
    """The rule of version 1 for every size, length, method and way of choosing."""
    p = gold.pivot(index=KEYS[:4], columns="effect", values="said_worked")
    out = pd.DataFrame({"false_lift": p[0.0], "found_10": p[0.10],
                        "trusted": (p[0.0] <= 0.05) & (p[0.10] >= 0.80)})
    found = p[EFFECTS[1:]] >= 0.80
    out["smallest_lift_found"] = [      # only for methods that keep false lifts at 5% or less
        next((e for e in found.columns if r[e] and ok), np.nan)
        for (_, r), ok in zip(found.iterrows(), p[0.0] <= 0.05)]
    return out.reset_index()
