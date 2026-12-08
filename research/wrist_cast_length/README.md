# Would a higher-risk wrist fracture benefit from a cast above the elbow?

**The evidence favors keeping the elbow free when closed reduction and casting are appropriate for an older adult with a displaced distal radius fracture.** In the 29 older Brazilian patients our model ranked highest for poor wrist alignment, the long cast had 5/15 wrists with residual dorsal tilt over 10° versus 2/14 with the short cast. Across all 58 older patients, the long-cast group reported 18.4 points more early arm disability on a 100-point scale. A separate Italian trial found that the short cast preserved alignment within its predefined margins. These results cover the types of wrist fractures studied. [Brazilian randomized trial](https://doi.org/10.1371/journal.pone.0252667) · [Italian randomized trial](https://doi.org/10.5312/wjo.v13.i9.802)

## What happened to the older adults?

Brazil randomized 128 adults equally to above- or below-elbow immobilization after reduction. The external model used only age and injury X-rays recorded before reduction. Of 58 people aged 65 or older, 48 had fallen from standing height or less. Bone density and a diagnosis of osteoporosis were unavailable. The model ranked the 58 before their outcomes were opened. The groups below retain their randomized assignments. [Frozen risk forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/47803d3f388f5b51237671ef2ebf1eefe76f2adf) · [Brazilian patient workbook](https://doi.org/10.1371/journal.pone.0252667.s003)

| Higher-risk half, 29 people | Above elbow | Below elbow | Above minus below (95% interval) |
| --- | ---: | ---: | ---: |
| Residual dorsal tilt >10° at 12 weeks | 5/15 | 2/14 | +19.0 per 100 (−12.4 to +46.0) |
| Loss of reduction by the trial’s criteria | 12/15 | 7/14 | +30.0 per 100 (−4.2 to +56.6) |
| Recorded complication | 8/15 | 4/14 | +24.8 per 100 (−10.2 to +52.4) |
| Two-week DASH disability, mean (measured) | 65.0 (13) | 48.3 (14) | +16.6 points (−2.4 to +35.7) |
| 24-week DASH disability, mean (measured) | 8.5 (15) | 9.2 (14) | −0.6 points (−8.7 to +7.5) |

Higher DASH means more difficulty using the arm. A policy of putting only the higher-risk half in a long cast missed both prespecified requirements for adoption. Compared with short casts for everyone, estimated changes across all eligible older adults were +9.5 cases of residual tilt per 100 (95% CI −6.2 to +23.0) and +8.3 points of two-week disability (−1.2 to +17.8). The estimates weight the randomized difference in the selected half by its population share. The small groups leave room for both benefit and harm. [Randomized outcomes by risk group](cast_effects.csv) · [Policy comparison](selective_long_vs_short.csv)

![Randomized cast-length differences in alignment and early disability](cast_outcomes.png)

Across all 58 older participants, the mean early disability difference was **+18.4** points (7.3 to 29.6) for above-elbow casting and the 24-week difference was +2.6 (−3.1 to +8.3). In the 48 older participants with a low-energy fall, the early difference was +19.7 (6.7 to 32.7). At 12 weeks the older cohort’s dorsal tilt had little association with patient-rated wrist pain and function (Spearman 0.06, 56 paired assessments). In the entire trial the workbook records complications in 19/64 versus 9/64, including 17 versus 9 shoulder-pain codes. The authors report subsequent surgery for loss of reduction in six versus five. Final alignment reflects the care people actually received, including rescue procedures. [Individual observations](observations.csv) · [Alignment and wrist function](alignment_and_function.csv) · [Trial report](https://pubmed.ncbi.nlm.nih.gov/34111160/)

**Source check.** Five two-week DASH entries exceed the scale maximum of 100, including three in older participants. We excluded these from the main means and retained their original values. Capping them at 100 gives an older-adult difference of +21.4 points. Treating only those entries as unconverted 30-item raw totals gives +18.6. Neither alternative can establish how the source was scored. In the higher-risk group, assigning any valid values to both unavailable long-cast scores gives a sample difference from +8.0 to +21.3. The trial used multiple imputation; our primary estimates use the available valid observations. One complication code, 1.2, falls outside the supplied integer dictionary. It counts toward any complication and is excluded from the shoulder-only count. [Flagged rows](invalid_dash.csv) · [Scoring sensitivities](dash_sensitivity.csv) · [Missing-data bounds](missing_bounds.csv)

## What did the model learn?

The development trial randomized wrist position in a cast in 105 Finnish adults aged at least 65. Of 93 with a three-month film, 53 had dorsal tilt over 10°. Eight of those 93 had undergone surgery during follow-up. The target threshold describes wrist alignment. Individual loss of reduction and function were assessed separately. We fit models using age, pre-reduction dorsal tilt, radial inclination and ulnar variance. The Brazilian validation has 12-week films for 56 of 58 older patients, of whom 11 (19.6%) crossed the same threshold. The source and target trials differed in case mix, management and country. [Finnish trial and data](https://doi.org/10.1371/journal.pone.0232153) · [Development records](development.csv) · [Frozen protocol](PROTOCOL.md)

| Frozen model, older Brazilian participants | Mean predicted risk | Brier error | AUC | Actual cases among the 29 prioritized |
| --- | ---: | ---: | ---: | ---: |
| Finnish incidence | 57.0% | 0.297 | 0.500 | 5.5 expected under ties |
| Pre-reduction tilt alone | 54.6% | 0.274 | 0.674 | 7 |
| Four-feature logistic regression | 48.0% | 0.237 | 0.628 | 8 |
| ParticleGAN-augmented logistic regression | 45.0% | 0.223 | 0.626 | 7 |

Mixing observed and generated patients reduced Brier error by 0.013 (paired bootstrap 95% interval for augmented minus real-only error −0.023 to −0.003). It still predicted more than twice the observed risk. Its ranking found seven cases, compared with eight using the real patients alone. Fresh draws gave a Brier error of 0.221. Including all 128 Brazilian adults, the augmented model had *higher* error, 0.257 versus 0.247. The generator reproduced 78–101% of the observed per-feature spread in the lower-tilt development class and 16–67% in the higher-tilt class across the two primary seeds. Synthetic participants add no precision to the randomized treatment comparison. [Held predictions and scores](held_scores.csv) · [Generated feature spread](spread.csv)

After seeing the calibration error we tested a local correction. Six of 57 younger Brazilian participants with a film crossed the threshold. We adjusted each model’s intercept using those younger participants and tested it on the same older validation group. The augmented model then predicted 7.9% where 19.6% was observed. Its Brier error fell to 0.168, versus 0.164 for locally adjusted ordinary logistic regression and 0.165 for the younger cohort’s smoothed rate alone. This exploratory check used separate people for recalibration. A third population would be needed to prospectively validate the correction. [Local calibration](local_calibration.csv)

## When alignment is lost

The independent Italian SLA-VER study randomized 353 adults and analyzed 280. The between-cast difference in loss of volar tilt was 0.59° (95% CI −1.39 to +2.57), within its prespecified three-degree noninferiority margin. This supports the cast-length result in a larger population and leaves uncertainty from attrition. [SLA-VER](https://doi.org/10.5312/wjo.v13.i9.802)

Plate fixation after an unsatisfactory reduction is a separate treatment decision. In the Nordic DRIFT trial of adults aged 65 or older, the 124 patients with immediately unacceptable alignment had a 9.6-point mean 12-month wrist pain/function advantage with plating (95% CI 1.7 to 17.4). The trial's predefined important difference was 11 points. Among 86 who lost initially acceptable alignment after 5–10 days, the estimated advantage was 6.2 points (−3.0 to +15.4). Recruitment in this second stratum ended early. These are directly randomized comparisons of surgery and continued nonoperative care. [DRIFT trial](https://doi.org/10.1371/journal.pmed.1004728)

## Reproduce the result

The fitter verifies the latest PyPI wheel and the installed ParticleGAN Python sources. We used version 0.16.2, the ALZ Unified v17 formulation, both settings and seeds 22/251. Each alignment class has four archived generator, critic and prior fits. The commands check the workbooks by checksum, refit all eight models, compare every archived array, restore the generators and replay fresh inference. [ALZ specification](../replication_priorities/inputs/formulation.json) · [Released wheel](https://pypi.org/project/particlegan/0.16.2/)

```sh
python -m pip install -r research/wrist_cast_length/requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/wrist_cast_length/fit.py /tmp/wrist-casts --jobs 8
python -B research/wrist_cast_length/predict.py /tmp/wrist-casts
python -B research/wrist_cast_length/evaluate.py /tmp/wrist-casts
python -B research/wrist_cast_length/calibrate.py
python -B research/wrist_cast_length/plot.py /tmp/cast-outcomes.png
```
