# Does extra knee-extension training improve recovery after hip fracture?

Adding knee-extension training to usual physiotherapy produced a larger average gain in the fractured-to-other-leg strength ratio. Independent mobility by day seven occurred in 33 of 45 people in each group.

## What participants experienced

Kronborg and colleagues randomized 90 people after hip-fracture surgery. Strength at discharge or postoperative day ten was available for 41/45 given extra knee-extension training and 39/45 given usual physiotherapy. The fractured-leg force increased by 24.0 versus 16.2 newtons. The opposite-leg force also rose, by 10.6 versus 22.7 newtons. The average strength ratio rose 8.05 percentage points with training and fell 2.43 with usual physiotherapy. Both numerator and denominator influence that difference. The original imputed intention-to-treat analysis estimated an 8.1-point advantage (95% CI −2.3 to 18.4). Its baseline-adjusted sensitivity analysis estimated 3.4 points (−4.8 to 11.7). [Kronborg trial and source workbook](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0179867) · [Arm-level measurements](clinical.csv)

Among measured patients, 20/41 versus 11/39 improved their strength ratio by at least ten points. All 31 gained force in the fractured leg. The responder difference was 20.6 percentage points (95% CI −0.7 to 39.4). The range allowing all possible response statuses for the ten missing outcomes was 6.7 to 28.9 points in the randomized sample. Excluding one baseline ratio of 153%, attributed by the investigators to a motor block on the comparison leg, reduced the complete-case mean change contrast from 10.48 to 7.52 points. Day-seven mobility was identical by group. The investigators reported no protocol-related adverse events. [Responder contrasts and missing-data bounds](responder_contrasts.csv) · [Original trial](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0179867)

For mobility after hip fracture, there is also direct randomized evidence for comprehensive geriatric ward care. Home-dwelling people aged 70 or older who could walk 10 metres before fracture scored 0.74 points higher on the Short Physical Performance Battery at four months with geriatric ward care than with usual orthopaedic care (95% CI 0.18 to 1.30). This was a different care program and population. The strength trial leaves the incremental effect of extra knee-extension work on everyday independence uncertain. Neither trial required a diagnosis of osteoporosis. [Prestmo randomized trial](https://pubmed.ncbi.nlm.nih.gov/25662415/)

## Can baseline prediction improve the treatment comparison?

Ridge regression had the lowest held-out prediction error, 19.08 versus 19.48 strength-ratio percentage points for ParticleGAN. Baseline ANCOVA (HC3) gave the smallest standard error for the treatment comparison (3.58 versus 4.40). Both ParticleGAN settings produced the same forecasts at the recorded precision. Neither passed the predeclared rule. Each participant’s forecast used the baseline endpoint and one additional baseline measure from that person, with all model parameters fitted on the other fold’s participants. The model learned change without treatment assignments. All forecasts were frozen before scoring. The two fits per setting used seeds 22 and 251. Each ran 3,000 updates on ParticleGAN 0.16.2 with the ALZ Unified v17 recipe and adapter. These are participant splits within a single trial. [Protocol](PROTOCOL.md) · [Frozen forecasts and weights](https://github.com/difflabai/osteoporosis-perturb-gan/commit/4be70fde57f6ef4318d4a7100a12d8db8cd019c7) · [Results by fold](folds.csv)

In the table, prediction error (RMSE), benefit and standard error (SE) are in strength-ratio percentage points. Positive contrasts favor the add-on. The residual contrasts and 95% intervals treat the forecasts as fixed. ANCOVA fits a common baseline slope and uses an HC3 standard error. It does not supply an independent prediction for a held-out participant.

| Method | RMSE | Benefit (95% CI) | SE | Analyzable per arm, normal / t |
| --- | ---: | ---: | ---: | ---: |
| Unadjusted follow-up | — | 1.16 (-8.56 to 10.88) | 4.88 | 75 / 76 |
| Change from baseline | 23.44 | 10.48 (0.09 to 20.86) | 5.19 | 84 / 85 |
| Training-fold mean change | 23.95 | 10.63 (-0.10 to 21.36) | 5.36 | 89 / 90 |
| Ridge regression | 19.08 | 6.54 (-2.01 to 15.08) | 4.28 | 58 / 59 |
| Observed-data kernel | 19.83 | 4.97 (-3.94 to 13.87) | 4.47 | 63 / 64 |
| ParticleGAN primary | 19.48 | 5.31 (-3.46 to 14.08) | 4.40 | 61 / 62 |
| ParticleGAN challenger | 19.48 | 5.31 (-3.46 to 14.08) | 4.40 | 61 / 62 |
| Baseline ANCOVA (HC3) | — | 5.52 (-1.61 to 12.66) | 3.58 | — |

The final column assumes equal allocation, two-sided 5% testing and 80% power for a 10-percentage-point strength-ratio difference. The pilot gives 61 per arm from the ParticleGAN-adjusted variance under the normal approximation. Its conditional 95% bootstrap range is 29 to 102 after resampling participants within each arm 4,000 times. It excludes uncertainty from fitting in new participants, changes between trials and attrition. Using the trial’s planning SD of 30 points gives 142 analyzable patients per arm for ten points and 36 for its design target of 20 points under the equal-allocation normal approximation. The investigators considered ten points worthwhile. The endpoint and time of assessment would also need to match a future mobility decision. [Pilot-based counts](planning.csv) · [Published design assumptions](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0179867) · [Reference calculations](reference_planning.csv)

## Reproduce

From the repository root, install the study dependencies and run the commands below. The projection fetches the checksum-verified public source and stores participant records under the ignored local input directory. The freeze step loads the eight saved fits. For a fresh fit, run `train.py fit FOLD SETTING SEED` in place of the freeze step for each fold (0 or 1), setting (primary or challenger) and seed (22 or 251), then run the freeze step.

```sh
python -m pip install -r research/meaningful_change/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/prognostic_adjustment/project.py
python -B research/prognostic_adjustment/train.py freeze
python -B research/prognostic_adjustment/evaluate.py
python -B research/prognostic_adjustment/clinical.py
python -B research/prognostic_adjustment/linked.py
python -B research/verify_formulation.py --check-pypi
```
