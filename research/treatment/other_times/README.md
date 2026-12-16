# Can an early test fill a missing result for osteoporosis?

**No. All three early signals fell short later. The six-hour test missed the one later signal.** We kept the [original decisions](../parent_levels/current.csv). These are gene measurements in a lab. This check found no new medicine to pursue.

![Of 35 matching drug levels, 3 met the gene target only at six hours, 0 at both times, 1 only at 24 hours and 31 at neither time.](../../../docs/times.svg)

We matched 35 tests of 20 medicines at six and 24 hours. Each match uses the same drug, amount and cell type. This first count includes levels higher than we’d expect in blood. Some drugs appear at more than one level.

## What fit our blood estimates?

**Only two of the 168 incomplete medicines had any readings within our blood estimates at another time.** Everolimus had one at three hours and bortezomib had one at six hours. Neither supplied a pair.

| Medicine | What we found within the original estimate |
|---|---|
| Edaravone | At 0.0391 µM the six-hour result crossed the target on one plate. At 0.625 µM it missed. At 24 hours neither level met the target. We lack the growth check at the first level. |
| Bortezomib | The one six-hour level missed the target and raised a growth warning. |
| Everolimus | The three-hour level missed the target. |

The one early edaravone signal agreed with the second gene reference, but there was no repeat plate and too few solvent controls for correction. The [separate disagreement about azacitidine](../outside_growth/README.md) remains.

Across all times other than 24 hours, **13 medicines** had at least one reading in range. 4 had two levels far enough apart at the same time. None met the target at both levels. At six hours, we could match 13 readings in range with a 24-hour result. One passed at six hours. None passed at 24 hours.

[Look up the 13 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#other-times) · [Download the 21 readings](medicines.csv) · [Compare other estimates](available.csv)

**What to do next.** [Mebendazole and triclabendazole](../outside_growth/README.md) still need two new gene measurements each. These cells didn’t tell us whether a medicine prevents fractures.

## Could six hours help us choose ten medicines?

**The available test cannot separate the methods by hits.** The 13 medicines have a 24-hour result at 10 µM and all the inputs we need. None met the 24-hour target. Every method would find zero, even with perfect information.

We had only 11 development compounds. We kept the previous ParticleGAN rankings, added the early results and checked 39 ways of choosing ten. We skipped fitting a new model. The minimum is 24 for regression. A new ParticleGAN search also needs separate groups to select among proposals.

| How we chose ten | Later gene hits | Mean score |
|---|---:|---:|
| Previous ParticleGAN, run 1 | 0 | 0.0080 |
| Previous ParticleGAN, run 2 | 0 | 0.0155 |
| Chemical similarity | 0 | 0.0312 |
| Six-hour result alone | 0 | 0.0195 |

Chemical similarity had the largest average. We would need a larger panel with positive results to learn which method can find them.

We scored 39 methods on the same 13 medicines at 10 µM. The score measures how far the gene pattern moved in the direction we wanted. A large change can also occur when cells are harmed. For the split check we required a hit on one preselected plate and on the other plates taken together. Plates are technical repeats. No new patients or tissue donors entered this comparison.

[All methods](methods.csv) · [Ten choices each](picks.csv) · [Outcomes by medicine](observed.csv) · [How ParticleGAN combined the models](REPLAY.md)

## What else did we check?

We also compared 16 readings at three hours and six at four hours. Each comparison included a single later signal that the earlier test missed. A drug can appear at more than one time.

Only 11 other drugs were available at the high level, too few for our planned calibration. Across lower levels, carrying over the earlier measurement had more error than using a single training average.

The direct score uses the pattern measured in the disease study. We also used a pattern generated with ParticleGAN. Both rely on the same drug measurements. We cannot count them as independent evidence. The generated pattern also flagged three readings and missed the later signal.

[All time comparisons](transfer.csv) · [Measurements for each match](matched.csv.gz) · [Solvent and repeat checks](plate_checks.csv) · [Plan](PLAN.md) · [Reproduce or audit](REPLAY.md)
