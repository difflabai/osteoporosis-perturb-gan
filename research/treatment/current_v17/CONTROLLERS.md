# Did we get better at spotting low bone cell activity?

**Seven warnings in 20 checks, the same number as before.** The new ParticleGAN rule caught seven of 13. Making small random changes to the starting rules caught seven too. We can’t yet tell which method would work in another lab.

![In 20 checks, the first ParticleGAN search caught 7 warnings, the full reading with retention 7, the best starting rule 6 and reverse average 4.](../../../docs/controller-check.svg)

Verify the actual test exposure, then measure viable cells, mineral deposition and bone breakdown in independent human samples. A low reading can reflect changes in metabolism. No fracture outcome follows from this comparison. [Regrouping these 79 compounds](REPEATS.md) changed the original result from seven to about five warnings on average.

## What changed?

We tried two changes to [the first search](WARNINGS.md). We taught it how far the reading fell instead of giving it only a warning label. We also let the best starting rule stay when none of the new proposals did better on the training data. Each change got its own check.

The 79 compounds came from 50 chemical families. We set aside whole families in four groups. Each rule chose five compounds per group. A warning meant a low reading in the lab. Metabolic activity was below 70% of control on either reading of the MTS assay. We took the lower fraction. We used 3 µM for model inputs. The test amount for each compound remains uncertain. Across the full set there were **13 warnings**. A random selection of 20 would average 3.3.

| How we chose | Found in 20 | Correct order | 95% interval |
|---|---:|---:|---:|
| Warning only, replace the starter | 7 | 76.1% | 58.0% to 91.4% |
| Warning only, keep a better starter | 7 | 76.7% | 56.3% to 92.1% |
| Full reading, replace the starter | 7 | 78.9% | 63.1% to 92.5% |
| **Full reading, keep a better starter** | 7 | 79.4% | 64.0% to 92.7% |
| Same rule, seed 22 | 6 | 77.8% | 60.7% to 90.9% |
| Same rule, seed 251 | 6 | 79.4% | 63.8% to 92.6% |
| Best starting rule | 6 | 73.3% | 55.9% to 89.0% |
| Average of the best 24 starters | 6 | 72.8% | 55.0% to 87.7% |
| Average of generated proposals | 7 | 75.6% | 57.9% to 90.2% |
| Small random changes | 7 | 78.9% | 64.0% to 92.1% |
| New random rules | 6 | 71.1% | 54.5% to 86.5% |
| Regression on full readings | 4 | 62.2% | 42.3% to 79.1% |
| Regression on warnings | 3 | 55.6% | 35.7% to 76.3% |
| Reverse average | 4 | 77.8% | 62.6% to 90.3% |

Correct order means a drug with a warning ranked ahead of a drug without one. Chance is 50%. Ties get half credit. The 180 comparisons share compounds. We compared different families in the same held group, then resampled whole families 10,000 times, keeping predictions fixed. Giving each family equal weight gave 79.3% for the new search. Removing the largest family gave 79.6%. The reverse average puts the lowest average of 16 inputs first.

## Did either change help?

| Change | Extra warnings | Change in order, percentage points (95% interval) |
|---|---:|---:|
| Keep the starter, warning only | 0 | +0.6 (−10.6 to +10.0) |
| Keep the starter, full reading | 0 | +0.6 (−2.2 to +4.0) |
| Use the reading, replace the starter | 0 | +2.8 (−11.3 to +15.8) |
| Use the reading, keep the starter | 0 | +2.8 (−13.5 to +21.0) |
| Both changes together | 0 | +3.3 (−11.0 to +16.5) |
| New search vs. starting rule | +1 | +6.1 (−2.9 to +17.5) |
| New search vs. reverse average | +3 | +1.7 (−11.6 to +15.3) |

Both changes together left 13 of the original 20 choices in place. The new ranking met the minimum for this lab exercise. Neither change met our [rule for a convincing advantage](CONTROLLER_PLAN.md) over the other ways to choose. A fixed result on a small list can change even when the overall order barely moves.

| Training families used | Original order | New order | New rule, found in 20 | Training pairs before → after |
|---|---:|---:|---:|---:|
| 25.0% | 48.9% | 56.7% | 3 | 36 → 126 |
| 50.0% | 41.1% | 61.7% | 6 | 108 → 426 |
| 100.0% | 76.1% | 79.4% | 7 | 540 → 1,893 |

The pair counts are sums over the four training groups, with repeated use of training compounds. The number of independent observations did not grow.

## Does ParticleGAN produce useful alternatives?

We ran ParticleGAN 0.19.0 Unified v21 on the same [16 inputs](WARNING_PLAN.md), including measured RNA, images and the existing [CellGemma responses](CONTEXT.md). We started with 64 rules and used the best 24 as examples. Each seed generated 24 proposals after 1,200 updates. We gave random search and small random changes the same number of attempts. The combined rule averages the two selected sets of weights.

On full readings the 24 proposals made an average of 18.6 distinct five-drug lists. In 5 of eight fits a proposal beat the best starting rule in training, compared with 4 using the original warning. These are choices made on training data.

| Full readings | Training starter | Training proposal | Proposal on held drugs¹ | Hindsight ceiling¹ |
|---|---:|---:|---:|---:|
| ParticleGAN | 66.5% | 66.7% | 78.1% | 85.8% |
| Random search | 66.5% | 65.1% | 56.1% | 84.7% |
| Local search | 66.5% | 65.2% | 70.0% | 88.1% |

¹ The last two columns score the selected proposal and the best available proposal if we could see the answer in advance. They average the two seeds separately after weighting groups by their test pairs. We never used those hindsight results to pick drugs. The earlier table scores the combined rule. The training columns average eight fits equally and refer to continuous ordering. The test columns use the warning labels.

## Sanity check with a known answer

We made a score from its 16 inputs using alternating positive and negative weights. The generated rules got 89.3% of the artificial pairs right. The starting rule got 90.9%. The search kept its starting rule in 8 of eight fits. We therefore report both the proposals alone and the rule that can keep the starter.

| Artificial score | Correct order |
|---|---:|
| Starting rule | 90.9% |
| ParticleGAN 22 | 85.0% |
| ParticleGAN 251 | 89.9% |
| ParticleGAN | 89.3% |
| ParticleGAN with retention 22 | 90.9% |
| ParticleGAN with retention 251 | 90.9% |
| Regression | 97.3% |

This checks whether a simple signal can be recovered **after** features have been made. The test cannot say whether the measurements contain enough information about real growth or cell function. Regression has an advantage on a constructed linear score.

## Check the work

20 December 2026 · Retrospective. We knew the earlier screen. We froze [the rules](https://github.com/difflabai/osteoporosis-perturb-gan/blob/0e541902a16dd363ced4973d0e8bb8e35d2a5399/research/treatment/current_v17/CONTROLLER_PLAN.md) and [the predictions](https://github.com/difflabai/osteoporosis-perturb-gan/tree/19a0341a3bb493ce04d8c9bdb2245ac251a86f44/research/treatment/current_v17/controllers) before evaluating this comparison.

[Choices and observed warnings](controllers/results.csv.gz) · [Scores](controllers/summary.csv) · [Paired comparisons](controllers/paired.csv) · [All training runs](controllers/training.csv) · [Proposal checks](controllers/limits.csv) · [Artificial task](controllers/known.csv) · [Decision](controllers/decision.json)

Use the [warning study environment](WARNINGS.md) here. The first command reuses the archived proposals. Add `--refit` to train all 72 fits again, including the 24 from the original study.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B controller_fit.py --check
python -B controller_eval.py --check
python -B controller_chart.py --check
python -B -m unittest test_controller
```
