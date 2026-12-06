# Does a faster mobility test after hip fracture identify independent walking?

Only **7/51** assessed people reduced their Timed Up and Go time by more than 31% from week six to week ten. Three of those seven still needed supervision or physical assistance to walk on level ground. Of the 44 below the improvement threshold, 41 walked independently on level ground.

Record walking supervision and falls directly. The timed change alone missed most independent walkers as potential successes and a source-only model did not improve the prediction of timed change.

## What counts as detectable change

Kristensen and colleagues assessed 50 people about ten days after hip-fracture surgery. Two raters tested each person on the same day using a rollator and the fastest of three trials. Their smallest real difference was 6.8 seconds or 31%. The rehabilitation trial took the average of two walks at each visit in a later recovery phase. Detectable change and independence have different meanings for a patient. [Reliability study](https://doi.org/10.1111/j.1532-5415.2010.03293.x) · [Rehabilitation trial and data](https://pmc.ncbi.nlm.nih.gov/articles/PMC5198499/)

The rehabilitation trial randomized 70 people. From the end of six weeks of training to four weeks later, 1/17 in each treadmill arm and 5/17 in usual physiotherapy exceeded 31% improvement. The adaptability versus conventional treadmill difference in shortfalls was 0 percentage points (95% CI −21.6 to 21.6). Seven adaptability, six conventional and six usual-care participants lacked a paired test. Assigning missing results in opposite directions gives a difference from −29.0 to +26.3 points between treadmill arms. At the alternative absolute threshold, 6/17, 2/17 and 6/17 respectively improved by more than 6.8 seconds. The trial reported no serious training-related adverse events. [All thresholds and denominators](arms.csv) · [Randomized contrast](contrasts.csv)

## What happened outside the timed test

Fall calendars started at week six, overlapped the four-week change interval and continued to the 12-month follow-up visit. Forty-six participants had eligible diaries. Adaptability participants recorded 11 falls over 13.51 person-years, conventional participants 11 over 15.14, and usual physiotherapy participants 20 over 15.50. Among diary contributors, 4/7 with a greater-than-31% mobility gain and 12/37 with a smaller gain fell, as did both diary contributors lacking a paired timed test. These overlapping measurements cannot validate a prediction of falls occurring strictly after week ten. [Linked outcomes](collateral.csv) · [Diary exposure](diaries.csv)

The anchored model also ranked people using only their six-week scores. The higher-risk half of those with scores included 11 fallers among 22 diary contributors, versus 7 among 24 in the lower-risk group. Seven higher-risk and four lower-risk participants lacked diaries. None of the 13 without a starting time had usable diaries. The forecast targeted later mobility change and has no calibrated probability for falling. A fall-prevention decision needs prospective fall ascertainment for people unable to complete the timed test.

## Could the model identify who would fall short?

The observed adverse outcome rate was 86.3% among 51 measured trial participants. Brier score is the average squared error of the probability forecast, where lower is better. A model predicting the same risk for everyone has AUROC 0.5. [All scores](scores.csv) · [Paired uncertainty versus each comparator](comparisons.csv)

| Forecast | Average predicted risk | Brier score | AUROC |
| --- | ---: | ---: | ---: |
| ParticleGAN, direct | 68.1% | 0.1876 | 0.610 |
| ParticleGAN, anchored | 59.5% | 0.1998 | 0.461 |
| ParticleGAN challenger, direct | 68.1% | 0.1876 | 0.610 |
| ParticleGAN challenger, anchored | 59.5% | 0.1998 | 0.461 |
| Source logistic regression | 74.3% | 0.1261 | 0.610 |
| Observed source events, weighted | 73.6% | 0.1245 | 0.607 |
| Observed source changes, weighted | 64.9% | 0.1561 | 0.575 |
| Source prevalence | 68.9% | 0.1485 | 0.500 |

Neither primary readout passed the rule requiring lower Brier error than every simple comparator with the paired intervals excluding zero. Both ParticleGAN settings yielded the same recorded probabilities here. Training used measured pairs in a separate cohort. We reused the four published forward checkpoints, two settings and two seeds, on ParticleGAN 0.16.2 with the byte-identical Alzheimer’s Unified v17 formulation. The anchored readout transfers generated within-person changes to a participant’s actual starting score. These are model draws from the training data distribution. The patient counts above come from the trials. [Original fits and source studies](../functional_transport/README.md) · [Frozen probabilities](https://github.com/difflabai/osteoporosis-perturb-gan/commit/94254a82c0490ff4107f177226afdb64785b4fac) · [Protocol](PROTOCOL.md)

## Reproduce

From a Python 3.11 environment, install the pinned study dependencies with `python -m pip install -r research/meaningful_change/requirements.txt`. Run `python -B research/replay_treatment.py` for the complete audit. To reproduce this analysis alone with the checked-in development pairs and target inputs, run the following commands. The score step retrieves and checks the public clinical data by SHA-256.

```sh
python -B research/meaningful_change/forecast.py
python -B research/meaningful_change/score.py
```
