# False Lift

**The pilot worked in 10 branches. Should we roll it out to all of them?**

**[See the results page](https://youssefsaeed-portfolio.vercel.app/demos/false-lift/)**

Not on a before/after check alone. We ran thousands of pilots on real store data where nothing was changed.

- **Before/after** still said "it worked" in **28 of 100** pilots of 10 branches. A bigger pilot made it worse: **56 of 100** with 40 branches.
- **Matched branches** said it in **1 to 4 of 100** when the pilot branches were random, but need a large pilot to find a real lift.
- **No pilot we tested, up to 40 branches and 12 weeks, was enough to trust a +10% lift.**

![False lifts by pilot size, for before/after and matched branches](docs/false_lifts_by_size.svg)

## How big must a pilot be?

Version 2 tested 5, 10, 20 and 40 branches over 4, 8 and 12 weeks. This table is for 8 weeks and branches chosen at random, 1,000 pilots in each row.

| Pilot branches | Before/after: false lift | Matched: false lift | Matched: found +5% | +10% | +15% | +20% |
|---|---|---|---|---|---|---|
| 5 | 17.2% | 1.2% | 4.8% | 12.7% | 22.4% | 34.5% |
| 10 | 28.2% | 1.6% | 7.5% | 24.0% | 43.3% | 65.0% |
| 20 | 39.9% | 1.9% | 14.0% | 42.2% | 69.9% | 85.2% |
| 40 | 56.1% | 3.5% | 29.7% | 69.2% | 90.5% | 96.9% |

**Smallest lift the matched method can find** at least 80% of the time, with false lifts at 5% or less:

| Pilot branches | 4 weeks | 8 weeks | 12 weeks |
|---|---|---|---|
| 5 | none | none | none |
| 10 | none | none | none |
| 20 | +20% | +20% | +20% |
| 40 | +15% | +15% | +15% |

- **More branches help, more weeks don't.** With 40 branches, the matched method found a +10% lift in 70.2% of pilots after 4 weeks and 64.5% after 12.
- **Choosing strong branches makes it harder.** With 40 strong branches, the matched method went over the 5% limit for false lifts (5.2 to 6.8%), so none of those pilots counts.

| Prediction, written before the run | Outcome |
|---|---|
| More branches help the matched method find +10% | **Right**, 18 of 18 comparisons |
| 12 weeks find +10% less often than 4 weeks | **Partly right**, 7 of 8. Not for 5 random branches |
| Before/after gives more false lifts with 40 branches than with 5 | **Right**, 6 of 6 |
| No tested pilot is trusted, with any method | **Right** |

Version 2 uses the same branches and years as version 1, so it is not a fresh test. With S0097 included, there is still no trusted pilot, and the second prediction holds in all 8.

## Three methods, 10 branches, 8 weeks

This is version 1. Each share comes from 1,000 pilots of 10 branches, with 8 weeks before and 8 weeks after. The brackets are 95% ranges. Version 2 drew new pilots, so its numbers for this size are close but not the same.

![H0 and H1 curves for before/after and matched branches](docs/h0_h1.svg)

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

These two checks were not in the protocols.

- One week in August 2019 had about three times the usual revenue, mostly from one new product. Without the pilots that include this week, before/after still gives 24.7% false lifts with random choice (879 pilots).
- The same code run outside Databricks gives the same summary tables, to 8 decimal places, for both versions.

## What this means for a manager

1. Don't approve a rollout on a before/after result alone.
2. Compare the pilot with similar branches, not with all the others.
3. If you can, add branches before you add weeks.
4. Decide first which lift is worth finding. In this data, 20 random branches were enough for +20%, and 40 for +15%.
5. "Not proven" is not "no effect". With 10 branches and 8 weeks, a real +10% lift is usually missed.

## What is real, what we added

- **Real:** daily sales from a public Kaggle dataset, described as a Turkish retailer. The company is not named, so we can't confirm the source.
- **Added by us:** the pilot branches, the start dates, and the lifts of 5% to 20%.
- **Not claimed:** business impact, or a new method.

## Rules locked before the run

The methods, settings, success criteria and predictions are in [PROTOCOL.md](PROTOCOL.md), locked by the tag [`protocol-v1`](https://github.com/YoussefSaeed1/false-lift/tree/protocol-v1) before any pilot was run on the 2018 to 2019 data. Version 2 has its own rules in [PROTOCOL_V2.md](PROTOCOL_V2.md), locked by [`protocol-v2`](https://github.com/YoussefSaeed1/false-lift/tree/protocol-v2) before it was run on that data.

## Run it yourself

Download the data first: see [data/README.md](data/README.md).

**Without Databricks**, with Python 3.11 or later (about a minute):

```
pip install -r requirements.txt
python run_local.py --sales data/sales.csv --stores data/store_cities.csv
python run_local.py --version 2 --sales data/sales.csv --stores data/store_cities.csv
pytest
```

Each run compares its tables with the published ones and says if they match.

**On Databricks Free Edition:**

1. Create the schema `workspace.false_lift` and a volume in it called `raw`.
2. Upload `sales.csv` as `sales.csv.zip`, and `store_cities.csv`, to the volume.
3. Clone this repo as a Git folder, then run `databricks bundle deploy`, `databricks bundle run false_lift` and `databricks bundle run pilot_sizes` in its terminal.

```
PROTOCOL.md       the rules of version 1, locked by a tag
PROTOCOL_V2.md    the rules of version 2, locked by a tag
databricks.yml    the Databricks jobs
notebooks/        ingest, silver, pilots, gold, pilot sizes
pilot_sizes.py    the code of version 2
run_local.py      both versions without Databricks
make_chart.py     draws the two charts
tests/            checks on made-up data
results/          summary tables, no raw data
```

The job keeps the raw data in bronze tables, clean branch-weeks in silver, and the summaries in gold. It stops if a quality check fails.

## Limits

- One retailer, one country, 2018 to 2019.
- With 40 pilot branches, few are left for matching, so the same branch is used several times. That can add false lifts.
- The largest pilot was 40 of the 122 branches used (the data has 144). We can't say what a larger one would find.
- The added lifts are even and start at once. Real ones vary and build up, so they may be harder to find.
- The pilots share branches and weeks, so they are not independent.
- No method adjusts for prices or promotions.
