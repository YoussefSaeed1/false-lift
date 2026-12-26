"""Rerun False Lift without Databricks.

Uses the functions and the summary code from the notebooks, so there is one copy
of the logic. The start and end of the steps, which need Spark, are done with DuckDB.

    python run_local.py --sales data/sales.csv --stores data/store_cities.csv
    python run_local.py --version 2 --sales data/sales.csv --stores data/store_cities.csv
"""
import argparse
import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

import pilot_sizes

ROOT = Path(__file__).parent
SHA256 = "049021871734b9cf2382febd09d0397b667b65e367dab8ccd2874e8165a5384e"
WINDOWS = {"practice": ("2017-01-02", "2017-12-31"), "test": ("2018-01-01", "2019-10-27")}


def cell(notebook, starts_with):
    """Source of the one notebook cell that starts with this text."""
    cells = json.loads((ROOT / "notebooks" / notebook).read_text(encoding="utf-8"))["cells"]
    found = ["".join(c["source"]) for c in cells if "".join(c["source"]).startswith(starts_with)]
    assert len(found) == 1, f"{notebook}: expected one cell starting with {starts_with!r}"
    return found[0]


def load_methods():
    """The settings and the functions of 03_pilots."""
    ns = {}
    exec(cell("03_pilots.ipynb", "import numpy").split("dbutils.widgets")[0], ns)
    exec(cell("03_pilots.ipynb", "def plan_pilots"), ns)
    return ns


def branch_weeks(sales, stores, window):
    """Same as the silver table: revenue per branch and week, with the store type."""
    start, end = WINDOWS[window]
    return duckdb.execute(
        """
        SELECT s.store_id, date_trunc('week', s.date::DATE)::DATE AS week_start,
               sum(s.revenue::DOUBLE) AS revenue, any_value(b.storetype_id) AS storetype_id
        FROM read_csv(?, header = true, all_varchar = true) s
        LEFT JOIN read_csv(?, header = true, all_varchar = true) b USING (store_id)
        WHERE s.date::DATE BETWEEN ?::DATE AND ?::DATE
        GROUP BY ALL
        """,
        [str(sales), str(stores), start, end],
    ).df()


def matrix(w):
    """Eligible branches x weeks, their store types and the week names."""
    Y = w.pivot(index="store_id", columns="week_start", values="revenue").fillna(0)
    Y = Y[(Y > 0).mean(axis=1) >= 0.95].sort_index()
    types = w.drop_duplicates("store_id").set_index("store_id")["storetype_id"].loc[Y.index].to_numpy()
    return Y.to_numpy(), types, [str(c)[:10] for c in Y.columns]


def run_pilots(w, m):
    """Every pilot, method and effect: one row per verdict."""
    M, types, weeks = matrix(w)
    rows = [
        (c, i, weeks[t], method, e, float(np.exp(est) - 1), float(np.exp(lo) - 1),
         float(np.exp(hi) - 1), bool(lo > 0), bool(hi < 0))
        for c, i, t, pilot in m["plan_pilots"](M, np.random.default_rng(m["SEED"]))
        for e, method, est, lo, hi in m["run_pilot"](M, types, t, pilot)
    ]
    print(f"{M.shape[0]} branches, {M.shape[1]} weeks, {len(rows):,} verdicts")
    return pd.DataFrame(rows, columns=["choice", "pilot_id", "start_week", "method", "effect",
                                       "estimate", "low", "high", "said_worked", "said_failed"])


def summarise(res):
    """The summary table of 04_gold."""
    res = res.sort_values(["choice", "method", "effect", "pilot_id"])
    res["miss"] = (res["estimate"] - res["effect"]).abs()
    ns = {"np": np, "pd": pd, "res": res, "BOOT": 2000, "SEED": 20261227, "display": lambda *_: None}
    exec(cell("04_gold.ipynb", "weeks = "), ns)
    return ns["gold"]


def curves(res):
    """Test statistics behind the H0/H1 chart: random choice, the two methods with a t-test on 10 numbers.

    The bin edges include the cut-off, so the bins past it add up to the share that said "it worked".
    """
    cut = stats.t.ppf(0.975, 9)
    r = res[(res["choice"] == "random") & res["effect"].isin([0.0, 0.10]) & (res["method"] != "pilot_vs_others")]
    est, high = np.log1p(r["estimate"]), np.log1p(r["high"])
    r = r.assign(t=est / ((high - est) / cut))
    assert ((r["t"] > cut) == r["said_worked"]).all()
    k = np.arange(-9, 22)
    out = [pd.DataFrame({"method": m, "effect": e, "from_t": k[:-1] * cut / 3, "to_t": k[1:] * cut / 3,
                         "pilots": np.histogram(g["t"], k * cut / 3)[0]})
           for (m, e), g in r.groupby(["method", "effect"])]
    out = pd.concat(out, ignore_index=True)
    assert (out.groupby(["method", "effect"])["pilots"].sum() == 1000).all()
    return out


def compare(name, table, keys):
    """Say if a table is the same as the published one."""
    published = ROOT / "results" / f"{name}.csv"
    if published.exists():
        ref = pd.read_csv(published)
        cols = ref.columns[keys:]
        same = ref.iloc[:, :keys].equals(table.iloc[:, :keys]) and np.allclose(ref[cols], table[cols], rtol=0, atol=1e-8)
        print(f"{name}: {'same as the published results' if same else 'DIFFERENT from the published results'}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sales", type=Path, required=True)
    p.add_argument("--stores", type=Path, required=True)
    p.add_argument("--window", choices=WINDOWS, default="test")
    p.add_argument("--version", type=int, choices=[1, 2], default=1)
    p.add_argument("--out", type=Path, default=ROOT / "local_results")
    a = p.parse_args()
    if a.version == 2:
        assert a.window == "practice" or pilot_sizes.RULES_LOCKED, "Lock the rules before using the test period"

    with open(a.sales, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA256, "Not the file we tested"

    w = branch_weeks(a.sales, a.stores, a.window)
    a.out.mkdir(exist_ok=True)
    for tag, part in ((a.window, w[w["store_id"] != "S0097"]), (f"{a.window}_with_s0097", w)):
        if a.version == 1:
            res = run_pilots(part, load_methods())
            if tag == "test":
                curves(res).to_csv(a.out / "test_curves.csv", index=False)
            name, gold, keys = f"{tag}_summary", summarise(res), 3
        else:
            res = pilot_sizes.run_all(*matrix(part))
            print(f"{len(res):,} verdicts")
            name, gold, keys = f"v2_{tag}_summary", pilot_sizes.summarise(res), 5
            pilot_sizes.trust(gold).to_csv(a.out / f"v2_{tag}_trust.csv", index=False)
        gold.to_csv(a.out / f"{name}.csv", index=False)
        compare(name, gold, keys)


if __name__ == "__main__":
    main()
