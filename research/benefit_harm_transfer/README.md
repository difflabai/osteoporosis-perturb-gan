# Fracture prevention and cardiovascular risk with romosozumab

For postmenopausal women with osteoporosis and a prior fracture in ARCH, starting with romosozumab yielded **15 fewer clinical fractures per 1,000** in the first year (95% interval 2 to 28 fewer) than starting with alendronate. The safety population had **9 more major cardiovascular events per 1,000** (2 to 17 more). The earlier placebo comparison gave little indication of this cardiovascular difference. [ARCH](https://www.nejm.org/doi/full/10.1056/NEJMoa1708322) · [FDA cardiovascular review, Table 3](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2019/761062Orig1s000MultidisciplineR.pdf#page=784)

| First 12 months, romosozumab versus comparator | Clinical fracture, active vs comparator | Crude clinical fracture risk ratio (95% CI) | Major cardiovascular events, active vs comparator | Excess events per 1,000 (95% interval) |
|---|---:|---:|---:|---:|
| FRAME versus placebo | 58/3,589 vs 90/3,591 | 0.645 (0.465 to 0.894) | 30/3,581 vs 29/3,576 | +0.3 (−4.0 to +4.6) |
| ARCH versus alendronate | 79/2,046 vs 110/2,047 | 0.719 (0.542 to 0.953) | 41/2,040 vs 22/2,014 | +9.2 (+1.5 to +17.1) |

The comparator and baseline fracture risk changed. The risk ratios use raw event counts over randomized denominators. The original trials also report adjusted time-to-event estimates. The major cardiovascular outcome comprises cardiovascular death, nonfatal myocardial infarction or nonfatal stroke. [FRAME](https://www.nejm.org/doi/full/10.1056/NEJMoa1607948) · [FDA FRAME fracture counts](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2019/761062Orig1s000MultidisciplineR.pdf#page=276) · [FDA ARCH fracture counts](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2019/761062Orig1s000MultidisciplineR.pdf#page=93)

**Choosing the initial treatment.** If one major cardiovascular event is assigned the same weight as one clinical fracture, the first-year point estimate favors romosozumab by 6 events per 1,000 (approximate simultaneous interval −18 to +30). At twice the weight the estimate favors alendronate by 3 per 1,000 (interval for romosozumab −36 to +29). The point estimate changes sign at 1.65 fractures per cardiovascular event. The calculation combines marginal frequencies from the efficacy and safety populations under an illustrative additive preference. Individual events can overlap and preferences can vary. We use Bonferroni-adjusted score limits to allow for unknown correlation. [Counts and preference analysis](clinical_results.json)

Both ARCH groups were offered alendronate after year one. By the primary analysis, 41/2,046 vs 66/2,047 had a hip fracture and 198/2,046 vs 266/2,047 had a clinical fracture. These are outcomes of the two starting sequences. The U.S. label advises against initiating romosozumab within one year of myocardial infarction or stroke, calls for weighing other cardiovascular risk factors and limits the course to 12 monthly doses, with antiresorptive therapy considered if still warranted. [ARCH](https://www.nejm.org/doi/full/10.1056/NEJMoa1708322) · [U.S. label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=471baba2-7154-4488-9891-0db2f46791e7)

## Forecasting the independent trial

We used six historical hip-fracture pairs from ten trials of four bisphosphonates. Some pairs share a first trial and two ibandronate studies were contemporary. The target drug and clinical-fracture endpoint differ from this history. Each pair contributes an earlier effect and a second effect, both divided by the earlier standard error and oriented toward benefit. Ingredients have equal total weight. The new drug program was excluded from fitting. The public confirmation outcome was known when this retrospective test was designed. [Protocol](PROTOCOL.md) · [Historical trials](history.csv)

| Method | Forecast (risk ratio) | Absolute error (absolute log-ratio units) |
|---|---:|---:|
| No added efficacy | 1.000 | 0.331 |
| Carry earlier effect forward | 0.645 | 0.108 |
| Half the earlier effect | 0.803 | 0.111 |
| Ridge regression | 0.959 | 0.289 |
| Kernel regression on observed pairs | 0.887 | 0.211 |
| ParticleGAN primary | 0.898 | 0.223 |
| ParticleGAN challenger | 0.898 | 0.223 |

The observed confirmation estimate was **0.719**. Leaving out one whole ingredient at a time selected **no added efficacy** as the simple reference. The historical validation favored a forecast of zero added benefit. The primary model was closer to ARCH than that reference, but carrying forward the FRAME estimate had the lowest absolute error. The anchor was inside the observed historical predictor range. The two ParticleGAN variants gave identical draw hashes within each seed in this experiment. The two seeds are computational repeats. [Forecasts by seed and historical errors](locked.json) · [All scored methods](scores.csv)

The estimated change in benefit from the earlier to the later trial was -0.108 (-0.540 to +0.324) in negative log-ratio units. This approximate 95% interval combines the standard errors of two independent trial estimates. Carrying forward the earlier absolute harm difference missed the later estimate by 8.9 per 1,000. The model trained on efficacy alone. These aggregate trials cannot identify individual responders. [Effect estimates and intervals](effects.json) · [Additional clinical counts and sources](clinical_inputs.csv)

## Reproduce

From the repository root, install the study requirements and run the integrated replay. It reconstructs the historical trial pairs, reloads four checkpoints, verifies their generated draws and reproduces six result files byte for byte.

```sh
python -m pip install -r research/functional_response/requirements.txt
python -B research/replay_treatment.py
```

For a fresh training run in a separate checkout, run `python -B research/benefit_harm_transfer/model.py fit primary 22` after setting `OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1`. Both variants use ParticleGAN 0.16.2 and the shared ALZ Unified v17 settings, 3,000 updates and seeds 22 and 251. Each seed generates 4,096 simulated historical pairs. The learning-curve measurements at 300, 1,000 and 3,000 updates use training data only. [Formulation](../patient_outcomes/formulation.json) · [Checkpoints and training records](fits) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)
