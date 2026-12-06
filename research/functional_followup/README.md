# Who is still walking independently after hip-fracture rehabilitation?

Ten weeks after starting rehabilitation, 16 of 23 people assigned conventional treadmill training and 14 of 23 assigned usual physical therapy had documented independent walking on level ground. Six in each arm lacked that assessment. The resulting 9-percentage-point difference is too uncertain to establish which program preserves independence better.

## What the participants experienced

The trial randomized 70 people recovering from a fall-related hip fracture to conventional treadmill practice, treadmill practice with projected obstacles, or usual physical therapy. The treadmill groups replaced 15 of 30 usual therapy sessions. A Functional Ambulation Category of 4 or 5 denotes walking independently on level surfaces. At the end of six-week training, 17 conventional treadmill participants met that threshold. Four weeks later, 16 still met it and one had fallen below. All six without a six-week assessment in that arm also lacked the ten-week assessment. In usual care, 11 of the 14 independent walkers at six weeks retained documented independence and three had missing assessments. Three other participants progressed from dependence to independence. [Trial and follow-up schedule](https://doi.org/10.1186/s12877-016-0388-x) · [Public participant data](https://doi.org/10.6084/m9.figshare.c.3653957_D2.v1) · [Visit transitions](transitions.csv)

The documented ten-week difference for conventional treadmill versus usual care was +8.7 percentage points (95% interval −17.9 to +33.7). Accounting for all missing outcomes in opposite directions allows −17.4 to +34.8 points at the observed sample sizes. In the adaptability treadmill group, 15 of 24 had documented ten-week independence and seven lacked an assessment. These findings support reassessing walking after program completion. They offer weak support for preferentially allocating one treadmill modality. [Randomized contrasts](clinical_differences.csv)

Among participants known to be dependent before therapy, 15/22 assigned conventional treadmill, 12/21 assigned adaptability treadmill and 7/18 assigned usual care had documented independence at both follow-ups. Two-visit recovery was unknown in six, six and five of those people, respectively. The arms began with different numbers already walking independently. Across programs, 46 participants contributed at least six months of falls monitoring and 18 reported at least one fall. The investigators found no statistically clear difference in fall rates across programs. These data concern recovery after fracture and cannot establish prevention of future fractures. [Baseline dependence and repeated recovery](clinical.json) · [Falls and exposure time](../functional_response/README.md)

## Can a forecast identify people likely to fall short?

We forecast the risk of missing the functional goal using the six-week walking category and its distance from independent walking and the assigned treatment arm. Three folds held out whole people. All fitting, scaling and estimation of change distributions used the other two folds. The two ParticleGAN variants and the empirical reference learned how much the measurement typically changes within each arm. Logistic regression also used the person’s current distance to the goal. All 57 eligible participants received forecasts. The Brier score uses the 51 with follow-up outcomes. Lower scores indicate more accurate probabilities. [Prespecified design](PROTOCOL.md) · [Scores by held-out fold](fold_scores.csv)

The primary ParticleGAN Brier score was 0.0718. ParticleGAN primary had the lowest mean score (0.0718). The primary model did not beat both statistical references in every fold and overall. At a review capacity of one in three, each method selected the highest-risk participants in each fold, rounding the number of places up. Missing future assessments are counted explicitly among those selected. Tied forecasts use an outcome-independent ordering.

| Forecast | Brier score | People flagged | Documented shortfalls captured | Missing outcomes among flagged |
|---|---:|---:|---:|---:|
| Current measurement carried forward | 0.0980 | 20 | 5 of 6 | 2 |
| Distribution of observed changes by arm | 0.0754 | 20 | 5 of 6 | 1 |
| Ridge logistic regression | 0.0761 | 20 | 5 of 6 | 1 |
| ParticleGAN primary | 0.0718 | 20 | 5 of 6 | 1 |
| ParticleGAN challenger | 0.0731 | 20 | 5 of 6 | 1 |

The primary model’s yield among people flagged ranges from 25.0% to 30.0% depending on outcomes missing among those selected. This is an estimate of how many flagged participants fell short. No trial randomized extra follow-up on the basis of these scores, so there is no measured benefit from acting on a flag. Allowing each missing final outcome to take either value, the primary model’s mean Brier error minus the empirical reference ranges from -0.005 to -0.002 across everyone eligible. Negative values favor ParticleGAN. These missing-outcome bounds condition on the fitted forecasts and omit sampling uncertainty. Three overlapping training samples from one trial provide internal validation only. [Bounds for paired prediction errors](missing_score_bounds.csv) · [Flag counts by fold](review_folds.csv) · [Overall results](overall.csv)

## Reproduce

This study uses ParticleGAN 0.16.2 and the identical ALZ `unified_v17` formulation. The primary and challenger each use seeds 22 and 251 with 3,000 updates in each of three folds. Each seed supplies 512 changes per treatment arm. The public trial files are fetched and checked by SHA-256. The repository stores training receipts and hashes of the out-of-fold forecast series. [Release](https://pypi.org/project/particlegan/0.16.2/) · [Formulation](../patient_outcomes/formulation.json) · [Saved fits](fits) · [Forecast receipts](forecast_receipts.csv)

```sh
python -m pip install -r research/functional_response/requirements.txt
python research/replay_treatment.py
```

For one fresh fit run `python research/functional_followup/train.py fit 0 primary 22` in the pinned environment with single-threaded CPU math. The full replay checks all twelve fits and regenerates the ten study outputs.
