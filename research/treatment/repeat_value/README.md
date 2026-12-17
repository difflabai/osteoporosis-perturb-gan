# Can we skip some repeat tests for osteoporosis?

**Cutting repeats in half lost about a third of the signals. A limit of ten worked better, but it still lost at least one in 29% of replays.** Of 158 medicines, 13 looked promising on a first plate. Nine did again on a second plate. Only azacitidine also cleared the growth check here.

For a [stricter comparison](../repeat_pattern/README.md), we held out entire lab plates as well as drug families. This left 126 medicines at 10 µM. Adapalene, colchicine, midostaurin, sunitinib and tirbanibulin repeated at 10 µM. All five had growth warnings. None was covered by the earlier blood estimate.

![Keep every positive, up to ten or half. Retained 100%, 96%, 66% of double positives respectively.](../../../docs/repeat-value.svg)

[Look up the medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#repeat-value) · [First and second readings](medicines.csv) · [Change the budget](expected.csv)

We measured how often a change in gene activity in cells used to study bone loss showed up again. We compared medicines at the same concentration, 10 micromoles per litre (µM). This amount may exceed what reaches the blood. A positive means the gene change passed the lab threshold.

**Seven of the nine had growth warnings and one lacked a growth result. Other tests of azacitidine disagreed. Among all 155 with repeated readings within the blood estimate, only pralatrexate reached the target twice at the same level. The highest of those levels had a growth warning. The lower readings failed a second bone comparison.** The lab checks don’t show that a medicine prevents fractures. [See the earlier growth and concentration checks](../equal_repeats/README.md).

## Would ten tests really be enough?

Choosing the ten strongest first readings in our original replay caught all 9 double positives. That depended on which plate came first. We varied the order of the plates 5,000 times, keeping shared plates together. Each time we repeated only the strongest positive first readings up to the stated limit.

| Rule | Average repeat tests | Double positives kept | Replays missing at least one |
|---|---:|---:|---:|
| Check every positive | 11.5 | 100% | 0% |
| Up to ten | 9.9 | 96.0% | 29.36% |
| Stronger half | 6.0 | 66.0% | 99.94% |

Each replay uses the same experiments. We also calculated the answer directly if each medicine draws its plates independently. Taking up to ten retained 96.1% of double positives. [All the replays by rule](shuffles.csv) · [How we varied the order](SENSITIVITY.md)

## What did the models add?

Learning how much to trust the first reading reduced average squared error by **19%** compared with copying it. Combining all the inputs increased error by 21% compared with the simple forecast. For the two ParticleGAN runs the increases were 27% and 46%. Neither ParticleGAN run beat both regressions. A more accurate forecast across all medicines doesn’t guarantee that we can find the few repeat positives.

| Forecast | Error × 1,000 ↓ | Double positives in first ten | Kept when repeating half |
|---|---:|---:|---:|
| Use the first score | 2.364 | 9 of 9 | 66.0% |
| First score and concentration | 1.924 | 9 of 9 | 66.0% |
| Other data only | 2.893 | 2 of 9 | 53.4% |
| Combine all inputs | 2.335 | 4 of 9 | 53.4% |
| Use measured replacements | 2.336 | 4 of 9 | 53.4% |
| ParticleGAN, precision check | 2.448 | 5 of 9 | 55.2% |
| ParticleGAN, second run | 2.805 | 1 of 9 | 53.3% |

The error uses **every possible first and next plate** at 10 µM, giving equal weight to each medicine. The ten choices use the one original order, including first negatives if fewer than ten passed. The last column uses the 5,000 replays. The method with other data only uses chemical features and predictions from other cells, including CellGemma. We tested ParticleGAN as a way to combine those with the first plate and drug concentration. The two runs used seeds 22 and 251.

The first run failed twice on the released library. We show a separate precision check with a more accurate matrix calculation. Only the second run finished on the unmodified release. We kept the failures and tested each run with generated inputs replaced by their measured counterparts.

[All forecasts and paired uncertainty](metrics.csv) · [Budgets and misses](budget.csv) · [Model checks](REPLAY.md)

## How much could we compare?

Of **258 medicines** with repeats somewhere, 161 had all the inputs for these models. At 10 µM, 158 had two or more plates, including 16 with plates from at least two archive projects. Below 10 µM, we could compare 158 medicines at 1,099 measured drug levels. Within the blood estimates the common set covered 99 medicines and 419 drug levels. The sets overlap.

These results let us compare forecasts today. They add no missing measurements to the [two-level treatment screen](../parent_levels/current.csv) and do not show that a medicine helps people. [Full counts](coverage.csv) · [Plan](PLAN.md) · [Replay and limitations](REPLAY.md)
