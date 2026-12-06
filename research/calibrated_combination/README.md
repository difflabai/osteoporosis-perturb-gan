# Did calcium and vitamin D change hip-fracture risk during hormone therapy?

The Women’s Health Initiative doubly randomized 16,089 postmenopausal women aged 50–79 to active or placebo hormone therapy and later to calcium plus vitamin D or supplement placebo. Hormone therapy used conjugated equine estrogen 0.625 mg/day with medroxyprogesterone acetate 2.5 mg/day for women with a uterus, or estrogen alone after hysterectomy. Supplements supplied 1,000 mg elemental calcium and 400 IU vitamin D₃ daily. Mean follow-up after supplement randomization was 7.2 years. [WHI design and primary tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC3830603/)

Hip fractures occurred in 61/3,957 on double placebo, 52/4,078 on hormone therapy alone, 70/4,015 on supplements alone and 31/4,039 on both. On hormone therapy, supplement assignment was associated with 5.1 fewer hip fractures per 1,000 women (pointwise crude 95% interval 0.7 to 9.6 fewer). The published analysis accounted for the later supplement randomization and time at risk. The supplement hazard ratio was 0.59 (95% CI 0.38 to 0.93) on hormone therapy and 1.20 (0.85 to 1.69) on hormone placebo. The interaction P was 0.01 through study closeout and 0.15 when follow-up ended with the hormone intervention. Relatively few hip fractures informed either estimate. [Published hazard ratios](published_effects.csv) · [Crude risk differences](whi/contrasts.csv) · [WHI primary and sensitivity analyses](https://pmc.ncbi.nlm.nih.gov/articles/PMC3830603/)

The add-on question applies to women already assigned hormone therapy. Initiating hormones solely to prevent hip fracture would require a different benefit–harm assessment. In the parent combined estrogen–progestin trial, estimated differences per 10,000 person-years included 5 fewer hip fractures alongside 7 more coronary events, 8 more strokes, 8 more pulmonary emboli and 8 more invasive breast cancers. These counts apply to that hormone regimen. In the parent supplement trial, calcium and vitamin D increased kidney stone risk (HR 1.17, 95% CI 1.02 to 1.34). That harm estimate includes women outside the hormone-therapy subgroup. [WHI combined hormone trial](https://pubmed.ncbi.nlm.nih.gov/12117397/) · [WHI calcium and vitamin D trial](https://pubmed.ncbi.nlm.nih.gov/16481635/)

## Forecasting the combination arm

The previous four-arm study, RECORD, supplied one development case. We used its combination outcomes to choose a ParticleGAN weight for each empirical rule. We locked these weights before training on the new trial arms. Only placebo and the two single-treatment arms entered the new fits and forecasts. Within each source arm, two seeds and two settings used the ALZ Unified v17 formulation on ParticleGAN 0.16.2 for 3,000 updates and 4,096 draws per fit. All comparisons use randomized participants as the unit of evidence. [Frozen protocol](PROTOCOL.md) · [Development losses and weights](calibration.csv) · [ALZ formulation](../patient_outcomes/formulation.json)

The additive rule sums each drug’s change in outcome probabilities. The odds rule multiplies the category odds ratios. The calibrated rule mixes predictions from observed counts and ParticleGAN. The guarded rule gives the model zero weight if it misses a documented source category or predicts a source event rate outside the Wilson interval for the observed proportion. Lower absolute event-rate error and lower multinomial log loss are better. All loss intervals condition on the frozen forecasts.

### Women’s Health Initiative

| Forecast | Model weight | Predicted event rate | Absolute error (percentage points) | Log loss |
| --- | ---: | ---: | ---: | ---: |
| Empirical, additive | 0 | 1.49% | 0.721 | 0.04718 |
| ParticleGAN, additive | 1 | 0.01% | 0.761 | 0.07454 |
| Calibrated, additive | 0.25 | 1.12% | 0.351 | 0.04565 |
| Guarded, additive | 0 | 1.49% | 0.721 | 0.04718 |
| Empirical, multiplicative odds | 0 | 1.45% | 0.687 | 0.04701 |
| ParticleGAN, multiplicative odds | 1 | 0.01% | 0.761 | 0.07454 |
| Calibrated, multiplicative odds | 0 | 1.45% | 0.687 | 0.04701 |
| Guarded, multiplicative odds | 0 | 1.45% | 0.687 | 0.04701 |

The observed combination event rate was 0.77%. For the double-placebo arm the model omitted documented hip fracture and predicted 0.00% versus 1.54% observed (Wilson interval 1.20% to 1.98%). For the hormone-only arm the model omitted documented hip fracture and predicted 0.00% versus 1.28% observed (Wilson interval 0.97% to 1.67%). For the supplement-only arm the model omitted documented hip fracture and predicted 0.00% versus 1.74% observed (Wilson interval 1.38% to 2.20%). Neither guarded forecast improved both metrics over its matched empirical rule. [All empirical benchmarks and both model settings](whi/scores.csv) · [Source-arm checks](whi/source_checks.csv) · [Paired loss differences](whi/matched.csv)

The 25% model mixture reduced absolute hip-fracture risk error from 0.721 to 0.351 percentage points and lowered log loss by 0.00153 against the additive benchmark. All three source arms actually contained hip fractures, yet the primary model generated zero in 24,576 draws across those arms. The guarded rule therefore retained the empirical forecast. The apparent gain from shrinking predicted risk toward zero offers no evidence that the model learned which treatment prevented fractures. A weight learned from one prior trial cannot establish a generally reliable treatment rule.

## Reproduce

From the repository root, use the [shared study environment](../clinical_response_replication/README.md). The calibration reads only the preceding study. Freeze reads the three source arms and their saved fits. Score opens the reserved combination outcomes.

```sh
python research/verify_formulation.py --check-pypi
python research/calibrated_combination/calibrate.py
python research/calibrated_combination/validate.py freeze
python research/calibrated_combination/validate.py score
```

To retrain a saved fit, run `python research/calibrated_combination/fit_regimen.py whi neither primary 22`. To verify the encoded counts, download the [primary article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC3830603.1/PMC3830603.1.xml) and pass its path to `python research/calibrated_combination/verify_source.py`.
