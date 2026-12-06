# Does starting with teriparatide prevent further vertebral fractures?

For Japanese women aged 75 or older at high fracture risk, JOINT-05 provides randomized evidence that 72 weeks of weekly teriparatide 56.5 µg followed by 48 weeks of alendronate reduces new radiographic vertebral fractures compared with 120 weeks of alendronate. The primary 72-week adjusted rate ratio was 0.78 (95% CI 0.61 to 0.99). The trial counted 56 newly fractured vertebrae over 419.9 person-years and 96 over 553.6 person-years, respectively. Radiographs were assessed blinded to treatment. [JOINT-05 primary report, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8563544/)

The patient-level comparison for the model asks how many people had at least one new vertebral fracture on available films. In the earlier Hadji trial of daily teriparatide versus weekly risedronate, 16/317 versus 33/309 people with evaluable films had a fracture over up to 18 months (risk ratio 0.47, approximate 95% CI 0.27 to 0.84). JOINT-05 recorded 45/351 versus 73/427 through week 72 (risk ratio 0.75, approximate 95% CI 0.53 to 1.06). That is roughly 43 fewer people per 1,000 imaged. The two drugs, schedules, participants and observation times differ across trials. Hadji’s primary pain outcome showed a 30% reduction in worst back pain for 59% versus 57% at six months. [Hadji trial](https://pubmed.ncbi.nlm.nih.gov/22159672/) · [Imaging denominators and fracture counts](https://pmc.ncbi.nlm.nih.gov/articles/PMC8563544/)

Outcome ascertainment changes the interpretation. JOINT-05 randomized 505 and 506 women. Only 351 and 427 contributed data to the primary fracture analysis. By week 72, 238 versus 139 discontinued the study, including 42 versus 18 who discontinued treatment for safety reasons. As a sensitivity calculation on all randomized participants, if none of the 79 controls without evaluable imaging had a fracture, 28 fractures among the 154 women without evaluable imaging on teriparatide would erase the observed patient-risk advantage. If 14 missing controls had a fracture, the corresponding number is 42. These are hypothetical completions of missing outcomes. They also assume participants with some imaging had complete event ascertainment. [JOINT-05 participant flow and safety](https://pmc.ncbi.nlm.nih.gov/articles/PMC8563544/)

At 120 weeks the adjusted morphometric fracture rate ratio was 0.69 (95% CI 0.54 to 0.88). During weeks 72–120, when both groups were assigned alendronate, it was 0.41 (0.24 to 0.71) among observed follow-up. The full-period nonvertebral fracture ratio was 1.27 (0.84 to 1.93), with little precision for a benefit. The trial supports prevention of further radiographic vertebral fractures in this population. Persistence through the injectable phase and evidence on symptomatic fractures, pain and mobility matter when weighing the added treatment burden. [JOINT-05 final report, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC9813198/)

## Can the effect in a second trial be forecast?

Eight drug programs in the other two diseases supplied the training data. Four programs in this disease and the primary clinical comparison were held out. Each trial pair contributed one observed difference in treatment effect, scaled by the uncertainty of the two estimates. The model learned a single distribution of those differences, with one common condition. It had no patient features, dose or regimen inputs. The reference forecast carries forward the index trial effect and adds independent sampling uncertainty. This benchmark assumes approximate normality and independence of the estimates within a pair. Selective trial reporting, different patient populations and endpoint definitions limit transportability. The target trial’s reported precision is used retrospectively.

The table scores the entire predictive distribution with the continuous ranked probability score (CRPS). Lower scores and lower absolute median errors are better. Both are expressed in units of the combined standard error. No model was chosen using the target disease. The primary ParticleGAN failed the prespecified promotion rule on both the four-program average and the named clinical comparison. Four historical comparisons are too few to establish a general ranking. [Prespecified methods](PROTOCOL.md) · [Scores by trial, 80% intervals and coverage](scores.csv) · [Promotion decision](decision.csv)

| Forecast | Mean CRPS, four programs | CRPS, JOINT-05 | Absolute median error, JOINT-05 |
| --- | ---: | ---: | ---: |
| Unchanged effect | 0.664 | 0.867 | 1.349 |
| Empirical distribution | 0.948 | 1.257 | 1.622 |
| Predictive Student t | 0.908 | 1.171 | 1.703 |
| ParticleGAN primary | 0.987 | 1.305 | 1.661 |
| ParticleGAN challenger | 0.963 | 1.279 | 1.563 |

For JOINT-05, the primary model predicted a patient-level fracture risk ratio of 0.42 (central 80% interval 0.25 to 0.57). The observed ratio was 0.75. Carrying forward the earlier risk ratio of 0.47 also overestimated benefit, by less.

## Reproduce the comparison

From the repository root, use the treatment study environment. To refit, run `python research/confirmation_drift/train.py fit VARIANT SEED` for each of `primary` and `challenger` and both seeds (22 and 251). Then run the two commands below. The repository-wide replay checks both against the recorded outputs.

```sh
python research/confirmation_drift/train.py freeze
python research/confirmation_drift/score.py
```

The installed ParticleGAN sources, original ALZ Unified v17 formulation and saved weights can be checked with `python research/verify_formulation.py --check-pypi`. Development data and held-out effect estimates are available as trial-level rows. [Development pairs](development.csv) · [Historical panel sources and file hashes](panel_sources.json) · [Clinical trial inputs and citations](clinical_trials.csv)
