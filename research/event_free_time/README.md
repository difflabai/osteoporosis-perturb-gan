# How much fracture-free time does zoledronic acid add after hip-fracture repair?

Over 24 months, the published HORIZON curves give **14.5 additional days before a first new clinical fracture** with annual zoledronic acid compared with placebo. The separate mortality curve gives about 5.1 additional days alive. The fracture result and survival result overlap in time and cannot be added.

The trial enrolled 2,127 people after repair of a low-trauma hip fracture. It compared an annual 5 mg intravenous infusion starting within 90 days of surgery with placebo, with calcium and vitamin D in both arms. The published 24-month fracture estimates were 8.6% and 13.9% (hazard ratio 0.65, 95% CI 0.50–0.84). The figure transcribes to 8.4% and 13.3%. Use the published estimates for endpoint risks. The difference of 14.5 days comes from integrating the full plotted curves. [HORIZON Recurrent Fracture Trial, Table 2 and Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2324066/)

The safety population had 101 deaths among 1,054 treated participants and 141 among 1,057 placebo participants over trial follow-up. Pyrexia, muscle pain and musculoskeletal symptoms were frequent after infusion. The fracture Kaplan–Meier curve cannot measure days both alive and free of a fracture because death prevents subsequent fracture and the joint event history is unavailable. Ability to walk or live independently would require its own measurements. [Trial outcomes and safety](https://pubmed.ncbi.nlm.nih.gov/17878149/) · [Mortality curve integral](mortality.csv)

## When the benefit accrued

| Follow-up window | Zoledronic acid, days | Placebo, days | Difference, days |
| --- | ---: | ---: | ---: |
| First 12 months | 355.3 | 352.5 | 2.7 |
| Second 12 months | 340.5 | 328.7 | 11.8 |
| Full 24 months | 695.8 | 681.2 | 14.5 |

These values integrate event-free survival from the original treatment assignments. The second-half values include everyone in the original risk sets. Monotone bounds from the 65 transcribed landmarks put the full-window difference at 13.3 to 15.8 days. Reading 257 landmarks gives 14.55 days. These checks measure integration resolution. Individual event and censoring times would be needed to estimate sampling uncertainty directly. [Areas and bounds](areas.csv) · [Figure calibration](design.json)

## Can halfway results predict the later benefit?

The observed second-half difference was 11.8 days. The best simple forecasts on the arm curves and on the days gained were **all eight early intervals** and **weibull**, respectively. Neither ParticleGAN variant met the rule for advancement to validation in an independent trial.

| Forecast at the midpoint | Mean arm error, percentage points | Expected later gain, days | Error in gain, days |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 0.77 | 6.34 | 5.46 |
| ParticleGAN challenger | 0.83 | 5.94 | 5.85 |
| All eight early intervals | 0.53 | 8.75 | 3.04 |
| Most recent four intervals | 0.57 | 8.00 | 3.80 |
| No later events | 2.46 | 6.04 | 5.76 |
| Weibull | 0.83 | 13.79 | 1.99 |

The eight early intervals per arm are repeated observations in a single trial. The four fits had average training errors of 0.0019, 0.0019 and 0.0019 cumulative-hazard units at 300, 1,000 and 3,000 updates. Two seeds check model variation. Neither seeds nor interval counts quantify patient uncertainty. The authors had published the figures before this retrospective analysis. [Frozen forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/03dc10b) · [Model results](metrics.csv) · [Study protocol](PROTOCOL.md)

## Reproduce the analysis

Use the [original trial Figure 2](https://ai2-s2-public.s3.amazonaws.com/figures/2017-08-08/f4dd952929206bad6d80b596c1f0a33f8f041455/7-Figure2-1.png) as `figure.png`. Read panel A for any new clinical fracture and panel E separately for survival. Use the pinned patient-outcomes environment. The shared training code uses **ParticleGAN 0.16.2**, the exact ALZ `unified_v17` configuration, both seeds and both transport settings. [Formulation](../patient_outcomes/formulation.json) · [Requirements](../patient_outcomes/requirements.txt)

From the repository root, regenerate the numbers from the committed curve readings and replay all fitted weights.

```sh
python -B research/replay_treatment.py
python -B research/verify_formulation.py --check-pypi
```

To check the numeric transcription, set `figure` to the image path described above and run from the study directory.

```sh
python read_figure.py "$figure" early
python read_figure.py "$figure" later
python figure_audit.py "$figure"
python mortality.py --read "$figure"
```
