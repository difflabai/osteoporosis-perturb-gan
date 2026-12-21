# Did hip density predict fewer broken bones in the spine?

**Yes, in one additional trial. A simple estimate was just as useful.** We held out every denosumab result, then used the change in hip density in men on hormone therapy for prostate cancer to predict the difference in new spine fractures. ParticleGAN expected **1.62 in 100** with denosumab given the placebo rate. Similar trials suggested **1.59**. The observed rate among men with follow-up X-rays was **1.47**, compared with **3.86** on placebo.

![New spine fractures by year three. The placebo rate was 3.86%. With denosumab, ParticleGAN predicted 1.62%, similar trials suggested 1.59% and 1.47% were observed.](../../../docs/outside.svg)

## What mattered for people

In [HALT](https://clinicaltrials.gov/study/NCT00089674?tab=results), 1,468 men with nonmetastatic prostate cancer on androgen deprivation therapy were assigned to denosumab or placebo. The trial studied 60 mg injected under the skin every six months. Both groups received calcium and vitamin D. [Denosumab is already used in men in this setting at increased fracture risk](https://www.ema.europa.eu/en/medicines/human/EPAR/prolia). This was a test of our method.

| Through 36 months | Denosumab | Placebo | Difference per 100, 95% interval |
|---|---:|---:|---:|
| People with a new spine fracture on X-ray | 10/679 | 26/673 | 2.39 fewer (0.67 to 4.25 fewer) |
| At least one serious event | 253/731 | 222/725 | 3.99 more (0.83 fewer to 8.78 more) |
| Did not complete the study | 267/734 | 289/734 | 3.00 fewer (7.94 fewer to 1.96 more) |
| Left because of an adverse event | 29/734 | 23/734 | 0.82 more (1.92 fewer to 3.59 more) |

* **Scans.** The analysis required a baseline X-ray and at least one usable follow-up. It omitted 55 and 61 randomized men respectively. Follow-up need not reach three years. The [paper](https://www.nejm.org/doi/full/10.1056/NEJMoa0809003) gives a risk ratio of 0.38 (0.19 to 0.78). The [registry analysis](outside/registered.csv) gives an odds ratio of 0.37 (0.18 to 0.78). New findings on X-rays can be painless. These counts alone cannot establish protection from hip fractures, better mobility or repair.
* **Harms.** Safety followed actual exposure. Five men assigned placebo received denosumab in error. Serious events have many causes. The comparison leaves room for an increase. Departures follow the randomized groups and include 43 deaths in each. Individual risk matters, particularly [severely low blood calcium in advanced kidney disease and fracture risk after interruption](https://www.fda.gov/drugs/drug-safety-communications/fda-adds-boxed-warning-increased-risk-severe-hypocalcemia-patients-advanced-chronic-kidney-disease). This analysis cannot guide starting or stopping treatment.
* **Uncertainty.** [Our counts](outside/people.csv) use unadjusted percentage differences and two independent Wilson intervals combined by Newcombe’s method. This measures sampling error. Missing scans and differences in follow-up create additional uncertainty.

## What did ParticleGAN add?

We needed a measured hip result from the trial. The [registered hip advantage](outside/predictors.csv) was **5.7 percentage points** (5.4 to 6.1) at month 36, based on 701 and 706 men. We used this adjusted difference instead of subtracting rounded changes of +3.2 and −2.6. The largest change in the remaining training trials was **5.26** points. The model had to extrapolate from 13 comparisons involving 10 other treatments.

| Forecast | Spine fracture odds relative to placebo | With the observed placebo rate, per 100 |
|---|---:|---:|
| ParticleGAN with small variations in training | 0.409 | 1.62 |
| Similar measured trials | 0.401 | 1.59 |
| Straight line through zero | 0.293 | 1.16 |
| Straight line fitted to generated pairs | 0.289 | 1.15 |
| ParticleGAN without added variation | 1.000 | 3.86 |
| ParticleGAN with unrelated hip and fracture results | 1.033 | 3.98 |
| **Observed** | **0.372** | **1.47** |

The [locked forecasts](outside/forecasts.csv) predict a difference on the log odds scale. The [percentages](outside/translated.csv) use the observed placebo rate afterward. That rate is unavailable before a trial. The error was **0.096** for ParticleGAN and **0.076** for the simple comparison. The training change rescued an otherwise flat forecast here. One drug cannot show a general advantage.

## Why only one more test?

Of 418 registry records, we [reviewed 17](outside/review.csv) after screening and removing earlier panels. For example, [immediate versus delayed zoledronic acid](https://clinicaltrials.gov/study/NCT00171314?tab=results) reported year-three spine fracture percentages by treatment actually received. We couldn’t verify counts by original assignment or a precise randomized comparison. [Another study](https://clinicaltrials.gov/study/NCT01611571?tab=results) counted fractures, which can recur in one person. We kept both out. Extensions enrolling the same people cannot validate a model trained on the original trial.

The best way to expand this check is to recover randomized scan counts and matching hip changes. Another way to write the compound cannot provide those outcomes.

[Design and replay](OUTSIDE_METHODS.md) · [Earlier fracture comparisons](RECOVERY.md) · [Model changes](LINKED.md)
