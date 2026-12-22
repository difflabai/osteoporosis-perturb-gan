# Could we predict the drop in spine fractures?

**Our forecasts came close for two medicines we previously couldn’t score.** A simple estimate from hip density was just as useful. Both treatments already have evidence on fractures.

## What happened to people?

* In [FREEDOM](https://pubmed.ncbi.nlm.nih.gov/19671655/), **2.3%** of postmenopausal women on denosumab had a new spine fracture on imaging over three years, compared with **7.2%** on placebo. That’s about five fewer per 100. [Very low blood calcium](https://www.fda.gov/drugs/drug-safety-communications/fda-adds-boxed-warning-increased-risk-severe-hypocalcemia-patients-advanced-chronic-kidney-disease) is a serious risk in advanced kidney disease. Interrupting denosumab can increase fracture risk.
* In the [Fracture Prevention Trial](https://pubmed.ncbi.nlm.nih.gov/11346808/), **5% and 4%** of women on the two teriparatide doses had a new spine fracture, compared with **14%** on placebo. These women had previous spine fractures. In [two separate comparisons with other medicines](COMPLETION.md), more people on teriparatide left after adverse events. Both differences were uncertain.

## How close was our forecast?

The change in hip density favored teriparatide by **5.26 percentage points** and denosumab by **5.35**. Using the drug’s target as well let us include both medicines, taking coverage from 12 to **14 of 14** comparisons. We left their drug families out of training.

![Lower spine fracture odds. Teriparatide forecast 70.9%, revised 69.7%, observed 71%. Denosumab forecast 71.5%, revised 70.3%, observed 69%.](../../../docs/target-forecast.svg)

The chart uses [SABRE’s study estimates](https://doi.org/10.1002/jbmr.4433). A 69% drop in odds means the fracture odds were 31% of the placebo group’s odds. The percentages of women with a fracture are above. These were separate placebo trials with different participants and follow-up. This comparison cannot tell us which drug to choose over the other.

## What changed when we tested the model again?

**One discontinued drug changed the conclusion.** Odanacatib development stopped after [a stroke signal](https://pubmed.ncbi.nlm.nih.gov/33200257/). We removed that study and trained again. For zoledronic acid the forecast changed from **66% to 78%** lower odds. The study reported **68%**. Across the ten remaining drugs the model missed by about **77% more** than hip density alone, mostly because of errors on four related medicines.

In [a separate trial](OUTSIDE.md) in men receiving hormone treatment for prostate cancer, the target model expected **74%** lower odds with denosumab. We calculated **63%** lower odds from 10/679 versus 26/673 with new spine fractures at three years. We kept this trial out of training and the overall score. The earlier model in that report made a different forecast.

**What to check next.** Test the simple estimate and the model in an independent drug family, with the same follow-up in both groups. Count painful fractures and loss of mobility separately from changes seen only on X-rays. For the strongest repeated evidence we matched, see [zoledronic acid at two years](MATCHED_EVIDENCE.md).

---

**What we tested.** We revisited published trials whose outcomes were already known. ParticleGAN learned from measured studies and generated examples for the first forecast. After seeing the errors we tried giving both sources equal weight in the final calculation. Neither approach cleared our threshold for a fresh validation study.

[Methods, controls and retest](TARGET_FORECAST_METHODS.md) · [Every forecast](target_forecast/mix/comparisons.csv) · [Earlier CellGemma structure test](MOLECULE_FORECAST.md) · [Back to the illustrated report](https://difflabai.github.io/osteoporosis-perturb-gan/#target-forecast)
