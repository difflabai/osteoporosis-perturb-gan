# Can walking at six weeks rule out mobility restrictions a year after hip fracture?

Among 34 people assessed one year after hip-fracture rehabilitation, all could walk independently on level ground, but 17 still needed help or supervision on stairs or uneven surfaces. A six-week screen based only on level-ground walking would have missed 12 of those 17. Another 36 randomized people lacked the one-year assessment.

## What the treatment evidence shows

Van Ooijen and colleagues randomized 70 older adults after a fall-related hip fracture to six weeks of adaptability treadmill training, conventional treadmill training or usual physiotherapy. A Functional Ambulation Category (FAC) of 4 indicates independent level walking, while 5 includes independent walking on stairs and uneven surfaces. The six-week FAC and Tinetti mobility score were available before the one-year outcome. Only four people had both inputs and already scored 5 at six weeks. All four remained at 5 among the measured outcomes. The one-sided 95% lower limit on the proportion with a reassuring later result was 47%, even using the full cohort. [Original trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5198499/) · [Direct screen](policies.csv)

One-year FAC was available for 8/24 in adaptability training, 12/23 in conventional treadmill training and 14/23 in usual therapy. Of those measured, 4/8, 7/12 and 6/14, respectively, still scored below 5. A level-ground-only rule would omit follow-up for 47 people, including 12 with documented later restrictions and 19 whose outcome is unknown. Attrition limits both prognosis and comparisons among therapies. FAC does not measure walking distance or new fractures. [Arm counts](arm_counts.csv) · [Level-ground and unrestricted walking](clinical_screens.csv)

A separate trial randomized 232 people with persistent functional limitations after conventional hip-fracture rehabilitation. Six months of home exercise built around functional tasks improved the Short Physical Performance Battery by 0.8 points more than education (95% CI 0.4 to 1.2) and daily activity by 3.5 points on the AM-PAC scale (0.9 to 6.0). In the CAP trial, 22/96 in multicomponent home training and 18/101 in active control met the distinct goal of walking at least 300 metres in six minutes at 16 weeks. The 5.1-percentage-point difference was uncertain (one-sided P=.19). The treatment evidence supports measuring the task a patient aims to regain, including stairs, daily activity or walking endurance. [Latham trial](https://jamanetwork.com/journals/jama/fullarticle/1829991) · [CAP trial](https://jamanetwork.com/journals/jama/fullarticle/2749599)

## Screening results in held-out participants

A person-level split yielded 16 development participants with both predictors and a recorded endpoint. We reserved 35 people for evaluation. Of these, 29 had both predictors, and 18 had both predictors and a measured outcome for probability scoring. We froze all predictions before the scoring step. Missing predictors trigger assessment. A predicted risk below 10% would omit a visit. With the direct rule, a negative early screen would omit it. [Frozen design](PROTOCOL.md) · [Forecast hashes at 474532b](https://github.com/difflabai/osteoporosis-perturb-gan/blob/474532b/research/followup_screen/forecast_hashes.csv)

| Held-out rule | Proposed skips | Later events missed | Unknown outcomes among skips | Sensitivity lower limit | Negative predictive value lower limit | Brier loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early threshold | 2 | 0 | 0 | 74.1% | 22.4% | 0.333 |
| Development event rate | 0 | 0 | 0 | 74.1% | — | 0.260 |
| Event rate by early screen | 0 | 0 | 0 | 74.1% | — | 0.225 |
| Penalized logistic regression | 0 | 0 | 0 | 74.1% | — | 0.222 |
| Observed-data kernel | 2 | 0 | 0 | 74.1% | 22.4% | 0.281 |
| ParticleGAN primary | 2 | 0 | 0 | 74.1% | 22.4% | 0.265 |
| ParticleGAN challenger | 2 | 0 | 0 | 74.1% | 22.4% | 0.265 |

The columns show **one-sided 95% lower confidence limits**. Sensitivity counts the share of later events flagged. Negative predictive value counts the share of skipped assessments without a later event. We treated every missing skipped outcome as an event and every missing flagged outcome as a nonevent for these limits. A dash means no assessments were skipped. The research criterion required both limits to reach 90%. Even a perfect record needs at least 29 independent observations in each denominator to pass. No rule qualified. [Observed and conservative counts](policies.csv) · [Early and later outcomes](transitions.csv)

Lower Brier loss indicates more accurate probabilities. Here logistic regression scored 0.222 and ParticleGAN scored 0.265. The paired difference (ParticleGAN minus logistic) was +0.043, with a participant-bootstrap 95% interval of -0.001 to +0.087. Both ParticleGAN settings produced identical risks on these participants. The bootstrap holds the fitted rules fixed. The split is internal to a previously studied public cohort. A policy that actually withheld assessment would need a prospective comparison measuring patient outcomes and burdens. [Probability scores](scores.csv) · [Frozen study decisions](decision.json)

## Reproduce from the repository root

```sh
python -m pip install -r research/functional_followup/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/followup_screen/project.py inputs
python -B research/followup_screen/train.py freeze
python -B research/followup_screen/project.py outcomes
python -B research/followup_screen/evaluate.py
python -B research/followup_screen/clinical.py
python -B research/verify_formulation.py --check-pypi
```

The input step verifies the public file by SHA-256 and masks the evaluation outcomes. The freeze step replays four saved fits and the five reference rules. To refit, run `python -B research/followup_screen/train.py fit SETTING SEED` after preparing inputs for each of `primary` and `challenger` with seeds 22 and 251, then freeze and evaluate. Each fit uses 3,000 updates under the shared ALZ Unified v17 formulation on ParticleGAN 0.16.2. The saved receipts include training participant counts, learning-curve measurements, optimizer rates and forecast digests. [Formulation](../patient_outcomes/formulation.json) · [Fit receipts and weights](fits/fold-1)
