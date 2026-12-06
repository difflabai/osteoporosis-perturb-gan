# Can intermittent high-dose vitamin D prevent recurrent falls?

High-dose vitamin D increased falls in two high-risk settings. Annual 500,000 IU produced **83.4 versus 72.7 falls per 100 person-years** in older women. In a separate long-term care trial, monthly 100,000 IU produced **147 versus 63**. The larger community D-Health study found a less precise rate ratio of 1.13 (95% CI 0.89–1.43) in its fall diaries.

## What changes with dose and setting

Sanders and colleagues randomized 2,256 community-dwelling women aged at least 70 and at increased fracture risk to 500,000 IU orally each year or placebo for three to five years. The active group reported 2,892 falls among 837 women versus 2,512 among 769 controls. The fall rate ratio was 1.15 (95% CI 1.02–1.30). The active arm had 171 fracture events versus 135. Recurrent falls, people who fell and fractures count different outcomes. [Sanders et al.](https://pubmed.ncbi.nlm.nih.gov/20460620/)

D-Health assigned 60,000 IU monthly or placebo in community-dwelling Australians aged 60–84. In the complete-covariate three-month diary analysis, 159/1,045 versus 153/1,048 people fell. The recurrent-event rates were 82.0 versus 72.8 falls per 100 person-years. The adjusted rate ratio of 1.13 spans a reduction of 11% through an increase of 43%. On its primary annual-survey measure, the odds of a fall in the prior month were similar (OR 1.02, 95% CI 0.95–1.10). Annual questionnaires contributed repeated observations. The diary comparison was a subset of the 21,315 randomized participants. Hypercalcemia and kidney stone rates were similar between groups. [D-Health, Table 2](https://doi.org/10.1002/jcsm.12759)

In 107 Colorado long-term care residents, the 100,000-IU monthly group recorded 70 falls in 20/55 residents versus 27 in 15/52 residents on standard-dose vitamin D. The fall rate ratio was 2.33 (1.49–3.63). Falls were a safety outcome in a trial designed for respiratory infection prevention. Baseline fall history was unmeasured, so an imbalance in people prone to repeated falls could have contributed to the large rate difference. There were five versus eight fractures and no recorded kidney stones or hypercalcemia. The comparison of monthly high dose with standard dose differs from the community placebo trials. At the control rate, the adjusted interval corresponds to approximately 31 to 166 more falls per 100 person-years. These results argue against a large bolus as a fall-prevention intervention in comparable high-risk people. [Ginde et al.](https://pubmed.ncbi.nlm.nih.gov/27861708/) · [Absolute rates](absolute_rates.csv)

## Did more residents fall, or did falls recur?

The long-term care trial’s crude difference in the proportion of residents with at least one fall was **+7.5 percentage points** (95% CI −10.1 to +24.4). Subtracting one first fall per faller leaves **50 additional falls after the first in the high-dose arm versus 12** on standard dosing. The event-rate signal is consequential for care, while the trial is much less precise about how many additional residents would fall. The available totals cannot identify which individuals had repeated falls. [Person and episode counts](clinical_contrast.csv) · [Trial safety table](https://pubmed.ncbi.nlm.nih.gov/27861708/)

## A prevention program with a measured fall outcome

In a separate trial, adults aged 70 or older who had fallen and attended a fall-prevention clinic received usual care with or without a physiotherapist-delivered home strength and balance program. The groups of 172 recorded 236 and 366 falls respectively over approximately one year (IRR 0.64, 95% CI 0.46–0.90). This provides a tested option for follow-up research in community-dwelling patients with previous falls. Its applicability to frail long-term care residents requires direct evidence. [Liu-Ambrose et al.](https://pubmed.ncbi.nlm.nih.gov/31162569/)

## Could the model predict the independent trial?

The model forecast a fall rate ratio of 0.87, reversing the direction of the earlier safety result. The high-dose anchor lay outside the range of all eight training programs. Neither ParticleGAN setting passed the comparison against all five simple forecasts. A ratio below one favors vitamin D. The last column is mean absolute error in units of each earlier trial’s standard error. [Forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/82d81b5df65e7e5ff0de46def4a8092bee34dbed) · [Holdout outcomes](holdout.csv) · [Protocol](PROTOCOL.md)

| Forecast | Predicted supplement ratio | Error in log ratio | Error across four held-out drug programs |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 0.868 | 0.264 | 1.690 |
| ParticleGAN challenger | 0.868 | 0.264 | 1.690 |
| No effect | 1.000 | 0.122 | 1.322 |
| Earlier estimate | 1.150 | 0.018 | 1.388 |
| Half the earlier log effect | 1.072 | 0.052 | 0.958 |
| Linear regression | 0.947 | 0.176 | 1.826 |
| Kernel on measured programs | 0.851 | 0.283 | 1.833 |

Each model trained on eight drug programs from the other two diseases. A drug with multiple confirmation trials contributed one precision-weighted summary. No program from this disease entered training. Both settings used ParticleGAN 0.16.2 with the ALZ Unified v17 training implementation, two seeds, 3,000 updates and 4,096 generated draws per fit. Those draws add no clinical observations. The receipt field `training_patients` counts **eight drug programs** here. Earlier and later labels identify the anchor and validation studies, including some sister trials that ran concurrently. The source trials cover selected drug programs with different clinical endpoints. [Source trial rows](development_trials.csv) · [Independent estimates](vitamin_d_outcomes.csv)

As an illustration of precision, a study resembling the D-Health diaries analysis would require approximately 2.3 times its information to detect a 20% relative reduction with 80% power at two-sided 0.05. At the same event rate, follow-up and dispersion this corresponds to roughly 4,830 participants. This scales the published uncertainty and does not account for changes in recruitment or care. [Assumptions and sensitivity to effect size](precision.csv)

## Reproduction

Use the participant-model environment and run the following from the repository root. The first command verifies the development tables against their published commits and the primary clinical estimate against the source article. Forecasting uses only the stored earlier estimates, the eight development programs, and four saved checkpoints.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/vitamin_d_transfer/snapshots.py
python -B research/vitamin_d_transfer/forecast.py
python -B research/vitamin_d_transfer/score.py
python -B research/vitamin_d_transfer/rates.py
python -B research/vitamin_d_transfer/clinical_contrast.py
python -B research/verify_formulation.py --check-pypi
```

For a fresh fit, use `research/vitamin_d_transfer/train.py fit SETTING SEED` with each of `primary` and `challenger` and seeds 22 and 251 in a separate checkout. The repository-wide replay reproduces forecasts and scores with `python -B research/replay_treatment.py`.
