# Does a treadmill with projected obstacles improve daily activity after hip fracture?

The van Ooijen trial randomized 70 older people in inpatient rehabilitation after a fall-related hip fracture. Twenty-four were offered adaptability treadmill training with projected stepping targets, 23 conventional treadmill training and 23 usual physiotherapy. Both treadmill groups also received usual physiotherapy over six weeks. The trial assessed mobility, kitchen tasks, domestic activity and leisure on the 22-item Nottingham Extended Activities of Daily Living (NEADL) scale, ranging from 0 to 66. This comparison evaluates the extra projected stepping practice. The sample was defined by its fracture and rehabilitation history. [Randomized trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5198499/) · [Participant workbook](https://ndownloader.figshare.com/files/7276397)

At ten weeks, 17 participants in each treadmill arm supplied an activity score, averaging 32.2 on adaptability and 36.9 on conventional training. The raw difference was −4.7 points (95% CI −16.1 to +6.7). Adjusting for baseline gave **−5.4 points (−16.5 to +5.7)**. The unadjusted sample difference could range from −21.7 to +14.8 when missing scores are allowed anywhere on the scale. As an exploratory description, 4/17 and 9/17 reached or exceeded their own recorded baseline activity score. The third arm averaged 33.4 points in 17/23 assessed participants. [Counts and activity levels](arms.csv) · [Contrasts](clinical.json)

Only 8/24 in the adaptability group and 12/23 in the conventional group provided a 12-month score. The observed mean difference was +0.9 points (−11.1 to +12.9). The trial reported no serious training-related adverse events. Actual median treadmill attendance was 11 sessions on adaptability and 12 on conventional training. These results give no clear everyday-activity advantage to adding projected obstacles. A closely matched independent comparison of the two treadmill programs would be needed to establish one. [Exposure and safety](https://pmc.ncbi.nlm.nih.gov/articles/PMC5198499/)

The larger FEMuR III trial assessed the same daily-activity scale after a different intervention, enhanced home rehabilitation following hip fracture. Its 52-week adjusted difference was −1.9 points (−3.7 to −0.1). A joint model accounting for missing measurements estimated +0.1 (−1.1 to +1.3). Pandemic restrictions affected delivery. Its sensitivity to missing follow-up is relevant to interpreting the much smaller treadmill comparison. [FEMuR III randomized trial](https://doi.org/10.1136/bmjopen-2024-091603)

## Can a baseline-only model predict the follow-up score?

Within each randomized arm, a salted hash of the participant key assigned people to two held-out folds. We fit both ParticleGAN settings to the pooled baseline and follow-up scores of complete participants in the other fold. Each fit was blinded to treatment assignment. The kernel readout used 4,096 generated pairs per fit to estimate the follow-up score conditional on baseline. We averaged seeds 22 and 251 within each setting. The empirical kernel uses the same readout on observed training records. All reported errors use actual participants. Lower root mean squared error (RMSE) is better.

| Method | Fold 1 RMSE | Fold 2 RMSE |
| --- | ---: | ---: |
| Training mean | 15.87 | 16.21 |
| Baseline carried forward | 16.59 | 19.42 |
| Linear regression | 14.54 | 15.85 |
| Empirical kernel | 14.81 | 15.40 |
| Primary | 15.23 | 16.79 |
| Challenger | 15.23 | 16.79 |

Neither ParticleGAN transport setting beat all four simple methods in both folds. The lowest-error simple methods were linear regression in fold 1 and empirical kernel in fold 2. Across the four matched seed-and-fold comparisons, 4 produced identical saved tensors when the transport settings changed. The primary model’s treatment-blinded residual contrast among 34 paired participants was -4.70 points, compared with -4.71 before adjustment. This cross-fitted contrast is exploratory. The clinical estimates above report their own sampling and missing-data uncertainty. [Protocol](PROTOCOL.md) · [Errors, coverage and absolute deviations](scores.csv) · [Residual contrasts](residuals.csv) · [Forecast hashes](prediction_hashes.csv) · [Training curves and weights](fits)

## Reproduce

Use the existing Python 3.11 [participant-outcomes environment](../participant_outcomes/requirements.txt), with the spreadsheet reader `openpyxl` for workbook sources. Run from the repository root. The trial reader downloads the published source, checks its SHA-256 and caches it under `PARTICIPANT_SOURCE_CACHE` when that variable is set.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/everyday_function/clinical.py
python -B research/everyday_function/score.py
```

To train one fit in a separate checkout, run `python -B research/everyday_function/forecast.py fit 0 primary 22`. The two folds, two shared transport settings and two seeds give eight fresh 3,000-update fits. The full treatment replay includes this study. [ALZ Unified v17 formulation](../patient_outcomes/formulation.json)
