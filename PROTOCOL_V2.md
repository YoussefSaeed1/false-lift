# False Lift: test protocol, version 2

This file fixes the rules of version 2 before it is run on the test period. It is locked by the Git tag `protocol-v2`. Any later change is listed under [Deviations](#deviations) with its reason. Everything not written here is the same as in [PROTOCOL.md](PROTOCOL.md).

## Question

How many branches and weeks does a pilot need before a manager can trust it?

## What is the same as version 1

- The data, the checksum, the practice and test periods, and the eligible branches.
- The three methods, their 95% intervals and the matching rule.
- "It worked" means the whole 95% interval is above zero.
- **Trusted** means at most 5% false lifts at 0% effect, and at least 80% of the +10% effects found.
- S0097 is left out of the main result. The test is repeated with it and reported beside the main result.

## What is different

| Setting | Value |
|---|---|
| Pilot size | 5, 10, 20 and 40 branches |
| Length | 4, 8 and 12 weeks from the start |
| Weeks before the start | 8, for every length |
| Start weeks | 76 possible in the test period, the same for every length |
| Random choice | Drawn from all eligible branches |
| Strong choice | Drawn from the half of the branches with the highest average revenue in the 8 weeks before |
| Added effect | 0%, +5%, +10%, +15%, +20% |
| Pilots | 1,000 for each size and way of choosing, reused for every length, effect and method |
| Verdicts | 2 choices x 4 sizes x 3 lengths x 1,000 pilots x 5 effects x 3 methods = 360,000 |
| Seed | 20261227, with a separate stream for each size and way of choosing |

The strong choice is different from version 1, which drew from the top 30. A pilot of 40 branches needs a larger pool, so the strong results of the two versions are not directly comparable.

## The answer for the manager

The answer comes from the matched method, which had few false lifts in version 1.

1. **Smallest trusted pilot:** the fewest branches, then the fewest weeks, that are trusted with both random and strong choice. If no tested pilot is trusted, that is the answer.
2. **Smallest lift found:** for each size and length, the smallest added effect that is found at least 80% of the time. It is reported only where false lifts are at most 5%.

## Predictions

| # | Prediction | How it is checked |
|---|---|---|
| 1 | More branches help: the matched method finds +10% more often at each step from 5 to 40 branches | 18 comparisons: 3 steps, 3 lengths, 2 ways of choosing |
| 2 | Longer pilots don't help: the matched method finds +10% less often with 12 weeks than with 4 | 8 comparisons: 4 sizes, 2 ways of choosing |
| 3 | More branches don't fix before/after: it gives more false lifts with 40 branches than with 5 | 6 comparisons: 3 lengths, 2 ways of choosing |
| 4 | No tested pilot is trusted, with any method | 72 combinations. Right if none is trusted, wrong if any is |

Predictions 1 to 3 are **right** if they hold in every comparison, **partly right** if they hold in some, and **wrong** if they hold in none.

## What we had seen before locking

- **Version 1 on the test period (2018 to 2019).** Version 2 uses the same branches and weeks, so it is not a fresh test. We already knew the results for 10 branches and 8 weeks.
- **Version 2 on the practice period (2017).** The full code was run and its results were seen. The predictions come from it. The effects of +15% and +20% were added to the plan before that run. One reporting rule was added after it: the smallest lift found is shown only where false lifts are at most 5%.
- **Version 2 on the test period was not run.**

## Limits

- With 40 pilot branches, about 80 are left for matching, so the same branch is often a match for several pilot branches. The t-test treats the 40 differences as independent, which can add false lifts.
- Sizes and lengths between the tested ones are not covered.
- The limits of version 1 also apply.

## Deviations

None.
