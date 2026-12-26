# False Lift

**The pilot worked in 10 branches. Should we roll it out to all of them?**

Not on a before/after check alone. We ran 1,000 pilots on real store data where nothing was changed, with branches chosen at random. Before/after still said "it worked" in **32 of 100**. Comparing with matched branches cut that to **2 of 100**, but it found only **24 of 100** real +10% lifts.

No method met our rule for trust with 10 branches and 8 weeks.

![H0 and H1 curves for before/after and matched branches](docs/h0_h1.svg)

## Results

Each share comes from 1,000 pilots of 10 branches, with 8 weeks before and 8 weeks after. The brackets are 95% ranges.

| Branches chosen | Method | False lift (0% added) | Found +5% | Found +10% | Average miss at +10% |
|---|---|---|---|---|---|
| At random | Before/after | **31.9%** (23.7 to 40.2) | 45.0% | 58.4% | 16.0 points |
| At random | Pilot against others | **2.0%** (1.3 to 2.8) | 2.9% | 4.0% | 27.6 points |
| At random | Matched branches | **2.1%** (1.2 to 3.1) | 8.4% | 23.5% | 6.4 points |
| Strong ones | Before/after | **28.9%** (20.5 to 38.0) | 40.9% | 52.2% | 15.7 points |
| Strong ones | Pilot against others | **100.0%** (100.0 to 100.0) | 100.0% | 100.0% | 304.1 points |
| Strong ones | Matched branches | **2.5%** (1.6 to 3.5) | 9.7% | 26.1% | 6.8 points |

"False lift" means the method said "it worked" when nothing was changed. A sound method does that about 2.5 times in 100. We called a method **trusted** if it had at most 5% false lifts and found at least 80% of the +10% lifts. None did.

- **Before/after** gives credit to the pilot for anything else that moved sales in those weeks.
- **Pilot against other branches** always says "it worked" when the pilot branches are the strong ones, because they were already selling more.
- **Matched branches** rarely report a false lift, but miss about three of every four real +10% lifts.

### What we predicted

| Prediction, written before the run | Outcome |
|---|---|
| Before/after gives more false lifts than matched branches | **Right** |
| Strong branches move the estimate further from the truth | **Partly right.** True for two methods, not for before/after |
| +10% is found more often than +5% | **Partly right.** Not for pilot against others with strong branches, which said yes every time |

### With branch S0097

The main result leaves out one branch with bulk-size sales. With it included, still no method is trusted: before/after gives 30.4% false lifts and matched branches 1.8% with random choice. The one difference is that the second prediction then holds for all three methods. See [`results/`](results/).

### Checked after the run

These two checks were not in the protocol.

- One week in August 2019 had about three times the usual revenue, mostly from one new product. Without the pilots that include this week, before/after still gives 24.7% false lifts with random choice (879 pilots).
- The same code run outside Databricks gives the same summary tables, to 8 decimal places.

## What this means for a manager

1. Don't approve a rollout on a before/after result alone.
2. Compare the pilot with similar branches, not with all the others.
3. "Not proven" is not "no effect". With 10 branches and 8 weeks, a real +10% lift is usually missed.

## What is real, what we added

- **Real:** daily sales from a public Kaggle dataset, described as a Turkish retailer. The company is not named, so we can't confirm the source.
- **Added by us:** the pilot branches, the start dates, and the lifts of 5% and 10%.
- **Not claimed:** business impact, or a new method.

## Rules locked before the run

The methods, settings, success criteria and predictions are in [PROTOCOL.md](PROTOCOL.md), locked by the tag [`protocol-v1`](https://github.com/YoussefSaeed1/false-lift/tree/protocol-v1) before any pilot was run on the 2018 to 2019 data.

## Run it yourself

Download the data first: see [data/README.md](data/README.md).

**Without Databricks**, with Python 3.11 or later (about a minute):

```
pip install -r requirements.txt
python run_local.py --sales data/sales.csv --stores data/store_cities.csv
pytest
```

It compares its tables with the published ones and says if they match.

**On Databricks Free Edition:**

1. Create the schema `workspace.false_lift` and a volume in it called `raw`.
2. Upload `sales.csv` as `sales.csv.zip`, and `store_cities.csv`, to the volume.
3. Clone this repo as a Git folder, then run `databricks bundle deploy` and `databricks bundle run false_lift` in its terminal.

```
PROTOCOL.md       the rules, locked by a tag
databricks.yml    the Databricks job
notebooks/        ingest, silver, pilots, gold
run_local.py      the same functions without Databricks
make_chart.py     draws the chart above
tests/            checks on made-up data
results/          summary tables, no raw data
```

The job keeps the raw data in bronze tables, clean branch-weeks in silver, and the summaries in gold. It stops if a quality check fails.

## Limits

- One retailer, one country, 2018 to 2019.
- One pilot size and length. We can't yet say how many branches or weeks are enough. That is version 2.
- The added lifts are even and start at once. Real ones vary and build up, so they may be harder to find.
- The pilots share branches and weeks, so they are not independent.
- No method adjusts for prices or promotions.
