# Could we tell how many spine fractures a drug would prevent?

**We got the direction right in seven more studies. We missed the size of some of the biggest effects.** With abaloparatide we forecast about half the odds of a new spine fracture compared with placebo. The trial found about one eighth the odds. Among people in the scan analysis, 4 of 690 on the drug had a new spine fracture, against 30 of 711 on placebo. That is about **3.6 fewer per 100** over 18 months.

**What this changes.** Keep hip density as a way to select drugs for a closer look. Check fracture outcomes before comparing treatments. Simply expecting every treatment to help would also get all seven directions right here. The studies had different people, drugs and follow-up times. They cannot tell us which of these drugs works best.

![The model predicted lower odds of a new spine fracture in three trials with direct hip density measurements. Each trial showed a larger difference than predicted.](../../../docs/other-trials.svg)

## Where the forecast was most useful

We had [eight more placebo comparisons](../fractures/TRIALS.md) outside [the first study set](LINKED.md). Seven had a usable estimate. We kept all of them. The three studies in the chart measured total hip density directly. Each showed a bigger reduction in fracture odds than we predicted.

| Drug against placebo | Density site | Difference in density change | Follow-up for fractures | Predicted odds ratio | Trial odds ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| [Abaloparatide](https://clinicaltrials.gov/study/NCT01343004?tab=results) | Hip | +4.25 points | 18 months | 0.49 | 0.13 |
| [Parathyroid hormone 1–84](https://pubmed.ncbi.nlm.nih.gov/17339618/) | Hip | +2.11 | 18 months | 0.62 | 0.38 |
| [Zoledronate](https://pubmed.ncbi.nlm.nih.gov/30575489/) | Hip | +3.30 | 72 months | 0.54 | 0.45 |
| [Clodronate](https://doi.org/10.1359/JBMR.040116) | Hip, interpolated | +3.00 | 36 months | 0.56 | 0.48 |
| [Etidronate](https://pubmed.ncbi.nlm.nih.gov/2113611/) | Femoral neck | +2.90 | 24 months | 0.57 | 0.45 |
| [Sodium fluoride](https://pubmed.ncbi.nlm.nih.gov/2407957/) | Femoral neck | +4.50 | 48 months | 0.48 | 0.75 |
| [Calcitonin](https://doi.org/10.1016/S0002-9343%2800%2900490-3) | Spine | +0.70 | 60 months | 0.80 | 0.73 |

Density is a difference in percentage points, usually at 24 months. Both hormone studies used 18 months. The odds ratio compares the odds of at least one new spine fracture. One means equal odds. Some estimates come from published counts, others from rounded percentages. The [source notes](../fractures/TRIALS.md) document definitions, missed scans, time points and reconstructed values. Tiludronate had separate results by dose with no defensible combined count. Every input lies within the numerical range after mirroring the earlier studies, but transferring a hip model to the neck or spine is an additional assumption.

* In [ACTIVE](https://pubmed.ncbi.nlm.nih.gov/27533157/), the published risk ratio of 0.14 and the odds ratio of 0.13 from the counts describe the same comparison. The study also tracked elevated calcium. This result concerns a known therapy and people with follow-up scans. It gives no reason to expect the same absolute reduction in someone at a different starting risk.
* The [sodium fluoride study](https://doi.org/10.1056/NEJM199003223221203) is a warning. The femoral neck density gain was large. The estimate for people with a new spine fracture comes from rounded rates under one definition. The trial reported **more fractures outside the spine** with fluoride. A favorable sign in this table does not establish net benefit or support using fluoride.

## Why a strong connection still gave weak predictions

In the training studies the correlation between density and fewer fractures was **0.976** after including both directions of each comparison. The two ParticleGAN runs produced correlations of 0.968 and 0.965. The model reproduced this pattern. It also pulled very different outcomes toward the middle. The spread of our seven forecasts was only 30% of the spread in the studies.

On the **three direct hip measurements** alone the average error was 0.657 for ParticleGAN and 0.579 for a straight line. Including the interpolated measurement gave 0.532 and 0.460. These small checks use different study populations. Neither is large enough to establish a performance advantage. The important next comparison would use similar baseline fracture risk, a common time point and the same scan definition.

## Did ParticleGAN add value?

We held out the other trials and excluded the test drugs from the [first training set](LINKED.md). That left **13 trials of 10 medicines**. We counted both directions of each comparison so reversing the order should reverse the prediction. This adds no patients. Every training medicine had equal weight. We measured the absolute miss in log odds of a new spine fracture, averaging within treatment groups before averaging across them. The test has **7 trials in 7 groups**.

| Approach | Average miss, lower is better |
| --- | ---: |
| Predict a tie | 0.846 |
| Average similar real comparisons | 0.402 |
| Straight line through real measurements | 0.408 |
| ParticleGAN v17 before smoothing | 0.588 |
| **ParticleGAN v17 with smoothing, main test** | **0.416** |
| v21 with smoothing | 0.412 |
| Straight line through smoothed v17 examples | 0.415 |
| Smoothed v17 with the measurements unpaired | 0.864 |

Smoothing reduced the original error by 29%. The main model still missed by 0.014 more than averaging similar real trials (95% interval 0.0002 to 0.0221). Its runs scored 0.418 and 0.414. Earlier checkpoints scored 0.410 and 0.403. The straight line through generated examples trailed the line through real measurements by 0.007 (−0.002 to +0.014).

The [plan](OTHER_TRIALS_PLAN.md) required at least 10% lower error than every comparison rule, a paired interval below zero against the strongest rule, both runs ahead and a loss of accuracy when the two measurements were unpaired. **The main forecast did not pass.** The intervals come from 10,000 resamples of treatment groups with forecasts fixed. They omit variation from retraining and uncertainty within each study. We compared the [two straight lines](other_trials/slopes.csv) in more detail after scoring. These are small retrospective checks on public studies we already knew. We used group measurements only. Our CellGemma results play no part in this test.

[Selection rules](OTHER_TRIALS_REVIEW.md) · [All inclusions and exclusions](other_trials/review.csv) · [Training drugs](other_trials/training.csv) · [Trial data](other_trials/pairs.csv) · [Predictions](other_trials/predictions.csv) · [Learning curves](other_trials/runs.csv) · [Errors](other_trials/errors.csv) · [Leaving each group out](other_trials/leave_one_out.csv)

## Reproduce this test

[Plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/d86e96b2e001df1d9ef36c1f7836354dbf124e30) · [Inputs](https://github.com/difflabai/osteoporosis-perturb-gan/commit/a4537df6e0bc034082f65bd312c18fb7069c1d83) · [Forecasts before grading](https://github.com/difflabai/osteoporosis-perturb-gan/commit/dc09feb88afdc43811f915b0f8df8ac9409f381f)

Use the [0.19.1 environment](RELEASE.md) and [Alzheimer’s settings](../formulation.active.json) in this directory. The main model uses unified_v17, adding independent variation of 0.10 training standard deviations on each axis. Each run uses 3,000 steps, with checks at 750, 1,500 and 3,000. Each checkpoint has 4,096 generated examples. The main forecast averages nearby examples using a width of half a training standard deviation, takes half the difference between forward and reverse directions and averages the two seeds. These commands check the saved results and independently repeat all 8 fits with the verified wheel in `W`.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B other_trials_fit.py --check
python -B other_trials_eval.py --check
python -B other_trials_lines.py --check
python -B -m unittest test_other_trials
cache=$(mktemp -d)
python -B other_trials_fit.py "$cache" --wheel "$W" --index $(seq 0 7)
python -B other_trials_fit.py "$cache" --check
```

Check the source table with `python -B other_trials_data.py --check` using the committed fracture records.
