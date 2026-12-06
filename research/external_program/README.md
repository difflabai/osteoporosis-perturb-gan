# Did oral clodronate prevent hip fractures in older community-dwelling women?

In a three-year community trial, 56 women on clodronate and 58 on placebo sustained a hip fracture. ParticleGAN forecast a 41% relative reduction. The trial found a lower incidence of any clinical fracture, while its hip-specific estimate remained uncertain.

## What the randomized trials measured

The early trial recruited 593 women with postmenopausal or secondary osteoporosis. With 800 mg oral clodronate daily plus calcium, one hip fracture was recorded among 292 women, versus six among 301 women on placebo plus calcium. About a third of each arm withdrew. The primary vertebral fracture outcome favored clodronate. The seven hip fractures left substantial uncertainty about effects at that site. [Osteoporosis trial](https://doi.org/10.1359/jbmr.040116)

The larger study recruited community-dwelling women aged 75 or older without a bone-density requirement. Using the 5,579 participants with follow-up, the crude hip-fracture risk ratio was 0.96. The reported age- and weight-adjusted hazard ratio was 1.02 (95% CI 0.71 to 1.47). Any clinical fracture occurred in 264 women on clodronate and 337 on placebo, about 26 fewer per 1,000 over three years (HR 0.80, 95% CI 0.68 to 0.94). Adverse events led 593 versus 471 women to stop study drug during safety follow-up, commonly for gastrointestinal symptoms. The broader fracture result supports a different decision from selecting the drug specifically to prevent hip fractures. [Community trial, Results and Figure 3](https://doi.org/10.1359/jbmr.061008)

## Could the earlier trial predict the later result?

Carrying the early clodronate trial forward predicted a hip-fracture risk ratio of 0.17. The historical prior moderated this to 0.59. A forecast of equal risk was closer to the observed 0.96. At the measured placebo risk the model implied roughly nine fewer hip fractures per 1,000, while the trial recorded fewer than one per 1,000 difference. The reference risk was available only after prediction. Both studies followed participants for three years but used different recruitment criteria. The historical priors use four trial effects from other drugs and update their forecasts using the earlier result for the new drug. The zero-benefit and own-trial forecasts serve as direct references. [Frozen numerical forecasts](frozen.csv) · [Trial-level errors](scored.csv)

| Forecast | Hip-fracture risk ratio | Mean absolute error¹ |
| --- | ---: | ---: |
| Zero benefit | 1.0000 | 0.03617 |
| Earlier trial of the same drug | 0.1718 | 1.72524 |
| Gaussian historical prior | 0.5817 | 0.50555 |
| Four observed historical effects | 0.5881 | 0.49465 |
| ALZ unified_v17 primary | 0.5881 | 0.49462 |
| ALZ unified_v17 challenger | 0.5881 | 0.49462 |

¹ Errors use the log risk ratio. Both frozen transport settings produced the same forecasts to the recorded precision. The table averages within one external drug program. Public results were available when we selected this program, which limits inference about future trials. [Comparison](comparison.csv) · [Prespecified computation](PROTOCOL.md)

## Reproduce the comparison

Each project uses the same ALZ unified_v17 formulation and the released ParticleGAN 0.16.2. We reused both seeds from each of four historical training folds for each transport setting. Every historical drug appears in three of the four folds. We weighted the resulting distribution by the likelihood of the new drug’s early-trial estimate. The empirical reference applies the same weighting directly to the four observed historical effects. These draws all come from four historical trials. [Formulation](../patient_outcomes/formulation.json) · [Historical anchors](../trial_replication/anchors.csv) · [Checkpoint and draw hashes](checkpoint_receipts.csv)

From the repository root, use the pinned patient-outcomes environment and run the following commands. The first reads only the historical fit inputs, weights and early-trial observation. The second joins the frozen forecasts to the later outcomes. The integrated replay checks the generated files against the committed versions. [Early trial](early_trial.json) · [Later trials](later_trials.json)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/external_program/freeze.py
python research/external_program/score.py
```
