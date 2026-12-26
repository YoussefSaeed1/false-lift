# False Lift: test protocol, version 1

This file fixes the question, data, methods, settings and success criteria before the test period is analysed. It is locked by the Git tag `protocol-v1`. Any later change is listed under [Deviations](#deviations) with its reason.

## Question

A pilot worked in 10 branches. Should we roll it out to all of them?

To answer it, we measure two things:

1. **False lifts:** how often a pilot says "it worked" when nothing was changed.
2. **Lifts found:** how often a pilot finds an effect that we added ourselves.

The methods are standard. We do not claim any of them as new.

## What is real and what we added

- **Real:** the weekly branch sales.
- **Made up by us:** the pilots. No branch in this data ran them. Each one is a random start week and a set of 10 branches.
- **Added by us:** the +5% and +10% effects. We multiply the pilot branches' sales after the start week.

The results describe how the methods behave on this data. They are not the business impact of any real pilot.

## Data

| Item | Value |
|---|---|
| Source | [Retail Sales Data](https://www.kaggle.com/datasets/berkayalan/retail-sales-data) on Kaggle, labelled CC0 by the uploader |
| File | `sales.csv`, 19,454,838 rows |
| SHA-256 | `049021871734b9cf2382febd09d0397b667b65e367dab8ccd2874e8165a5384e` |
| Measure | Revenue per branch per week (Monday to Sunday), for the products in the file |
| Practice period | 2 Jan 2017 to 31 Dec 2017, 52 weeks |
| Test period | 1 Jan 2018 to 27 Oct 2019, 95 weeks |
| Eligible branches | Revenue above zero in at least 95% of the period's weeks |
| Main result | 122 branches in the test period, without S0097 |

The uploader describes the company as a Turkish retailer but does not name it, so we cannot confirm the source. The raw file is not stored in this repo.

**S0097** is left out of the main result because it has bulk-size sales. The whole test is repeated with S0097 included, using the same seed, and reported beside the main result.

**Unusual week kept in:** revenue in the week of 19 August 2019 is about three times the normal level. Most of the increase comes from one new product sold in 134 branches. We keep the week because real pilots meet weeks like this too.

**Weeks with no sales** count as zero. In the test period this affects one eligible branch, for one week.

## Settings

| Setting | Value |
|---|---|
| Pilot size | 10 branches |
| Length | 8 weeks before the start, 8 weeks from the start |
| Start weeks | 80 possible in the test period, drawn at random with equal chance |
| Random choice | 10 drawn from all eligible branches |
| Strong choice | 10 drawn from the 30 branches with the highest average revenue in the 8 weeks before |
| Added effect | 0%, +5%, +10% |
| Pilots | 1,000 per way of choosing, reused for every effect and method |
| Verdicts | 2 choices x 1,000 pilots x 3 effects x 3 methods = 18,000 |
| Seed | 20261227 |

## Methods

Each branch gets one number before and one after: the log of its average weekly revenue over the 8 weeks. Weeks of the same branch are therefore not counted as separate evidence.

| Name in the code | What it compares | 95% interval |
|---|---|---|
| `before_after` | The change in each pilot branch | One-sample t, 10 changes |
| `pilot_vs_others` | The level after the start, pilot branches against all other eligible branches | Welch t |
| `matched_did` | The change in each pilot branch, minus the average change of its 3 closest branches | One-sample t, 10 differences |

**Closest branches** have the smallest mean squared gap in log(1 + weekly revenue) over the 8 weeks before, within the same store type. Other pilot branches cannot be matches, and one branch can be a match for several pilot branches. If fewer than 3 branches of the same type are free, matches come from all types.

## Success criteria

- **"It worked":** the whole 95% interval is above zero. The rule is the same for all methods.
- **Expected from a sound method:** about 2.5 false lifts in 100.
- **Trusted:** at most 5% false lifts at 0% effect, and at least 80% of the +10% effects found. This is judged on the measured shares, separately for each method and way of choosing.

Also reported for every combination:

- **False failures:** the whole interval is below zero.
- **Average miss:** the mean absolute gap between the estimated effect and the true added effect.
- **95% range for each share:** 2,000 bootstrap draws that resample start weeks, because pilots that share weeks are not independent. The same seed is used.

## Predictions

| # | Prediction | How it is checked |
|---|---|---|
| 1 | Before/after gives more false lifts than matched branches | `said_worked` at 0%, compared within each way of choosing |
| 2 | Strong choice moves the estimate further from the truth than random choice | Average miss at 0%, compared within each method |
| 3 | Every method finds +10% more often than +5% | `said_worked`, compared within each method and way of choosing |

A prediction is **right** if it holds in every comparison, **partly right** if it holds in some, and **wrong** if it holds in none. All three outcomes are published, including if the simple method wins.

## What we had seen before locking

- **Practice period (2017):** the full code was run and its results were seen. No method met the trusted rule there. The settings and criteria were not changed. While writing the code we added one rule to the original plan: the matching fallback to all store types.
- **Test period (2018 to 2019):** only data checks were run: missing days, duplicates, prices, unusual weeks and branches, and the number of eligible branches. No pilot was run.

Practice results are not reported as findings.

## Limits

- One retailer, one country and one period.
- Only one pilot size and one length. Version 1 cannot say how many branches or weeks are enough.
- The added effect is the same percentage in every pilot branch and starts at once. Real effects vary and build up.
- Pilots overlap in weeks and branches, so 1,000 pilots carry less information than 1,000 independent ones.
- The file has price and promotion columns. No method adjusts for them. Branch closures and refits are not recorded.

Version 2 will test 5, 10, 20 and 40 branches over 4, 8 and 12 weeks. It will have its own protocol.

## Deviations

None.
