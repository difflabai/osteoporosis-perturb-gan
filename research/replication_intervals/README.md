# Does lighter sedation during hip-fracture repair prevent delirium?

In STRIDE, delirium occurred in **34/100** people assigned lighter propofol sedation and **39/100** assigned heavier sedation. The difference was five fewer cases per 100, compared with 21 fewer in the pilot. One-year mortality was 14/100 in each arm.

## What the trials measured

The first trial randomized 114 older adults having hip-fracture repair under spinal anesthesia. The lighter propofol group had 11/57 cases of postoperative delirium and the deeper group had 23/57. The protocol used processed EEG targets and assessed delirium from the second postoperative day. It excluded severe dementia and preoperative delirium. [Pilot trial](https://pubmed.ncbi.nlm.nih.gov/20042557/)

STRIDE randomized a separate cohort of 200 at the same academic center. It used observer-rated lighter and heavier sedation targets and assessed delirium on postoperative days one through five or until discharge. The benefit was **5.0 fewer cases per 100 (unadjusted 95% CI −8.2 to +18.0)**. Ten fewer cases per 100 remains plausible. The observed advantage was 16.1 percentage points smaller than the pilot’s, but the approximate 95% interval for that change ranged from 37.1 points smaller to 5.0 larger. Sampling variation and differences in sedation targets and assessment schedules limit explanations for the change. [STRIDE randomized trial](https://jamanetwork.com/journals/jamasurgery/fullarticle/2695519) · [Difference between the two trial estimates](sensitivity.csv)

The prespecified subgroup analysis found more delirium with heavier sedation among people with a Charlson Comorbidity Index of zero (HR 2.3, 95% CI 1.1–4.9, interaction P=0.04). That subgroup signal warrants independent testing. STRIDE found similar complication experience through 30 days. At one year 14 people in each arm had died, and the adjusted odds ratio for regaining prefracture ambulation with lighter sedation was 0.76 (95% CI 0.24–2.40). The data do not establish a general recovery advantage or settle the sedation choice for patients with severe dementia. These trials studied people undergoing hip-fracture repair without requiring an osteoporosis diagnosis. [Complications and subgroup findings](https://pmc.ncbi.nlm.nih.gov/articles/PMC6583071/) · [One-year mortality and walking](https://pubmed.ncbi.nlm.nih.gov/30857604/) · [Absolute contrasts](clinical.csv)

## How well did the pilot predict the next trial?

The primary model forecast 17.0 fewer cases per 100, compared with the five observed. Its interval covered both substantial benefit and harm. Predicting no difference gave lower absolute error and a narrower interval that also covered the observed effect.

All entries below are in percentage points. Positive estimates favor treatment. The 80% range predicts the later trial estimate. A lower interval score rewards a narrower range and penalizes missing the observation.

| Method | Forecast | 80% range | Absolute error | Interval score |
| --- | ---: | ---: | ---: | ---: |
| No effect | 0.0 | -17.5 to 17.5 | 5.0 | 35.0 |
| Repeat pilot effect | 21.1 | -5.2 to 47.3 | 16.1 | 52.5 |
| Half the pilot effect | 10.5 | -10.3 to 31.4 | 5.5 | 41.6 |
| Linear regression | 20.9 | -11.9 to 53.6 | 15.9 | 65.6 |
| Observed-data kernel | 16.7 | -14.4 to 47.8 | 11.7 | 62.3 |
| ParticleGAN primary | 17.0 | -14.0 to 48.0 | 12.0 | 62.0 |
| ParticleGAN challenger | 17.0 | -14.0 to 48.0 | 12.0 | 62.0 |
| ParticleGAN with range check | 17.0 | -14.0 to 48.0 | 12.0 | 62.0 |

The model used four existing ParticleGAN 0.16.2 checkpoints from the ALZ Unified v17 training workflow, with two settings and seeds 22 and 251. Eight drug programs from the other two disease areas supplied the training examples. Four historical drug programs in this disease supplied the calibration errors. The largest absolute error sets the 80% range. Four programs cannot support a finite 90% range by the same rank calculation. The nominal percentage assumes the new program and calibration programs have comparable error distributions. The intervals cover estimates in other trials, which include sampling error. They do not describe variation in individual treatment benefit. [Training and calibration design](PROTOCOL.md) · [Four calibration programs](calibration.csv) · [Frozen forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/090b4a1c251c570868bf88b5e1586ea4ec324ee7)

We also applied the widths to the earlier vitamin D and provision of hip protectors validation results. The summary gives each program equal weight and averages multiple cohorts within a program first. These three programs per disease provide a retrospective check on calibration. They cannot establish a reliable long-run coverage rate. Neither ParticleGAN setting beat every simple method on both point error and interval score for the new trial. [All external estimates](external_checks.csv) · [Program-weighted summary](external_summary.csv) · [Clinical decision thresholds](decisions.csv)

## Reproduce

From the repository root, run the following commands. The forecast reads calibration outcomes from earlier programs. It runs without the new trial outcome file.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/replication_intervals/forecast.py
python -B research/replication_intervals/evaluate.py
python -B research/replication_intervals/sensitivity.py
python -B research/verify_formulation.py --check-pypi
```
