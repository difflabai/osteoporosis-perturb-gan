# Does earlier hip-fracture union translate into better walking?

**The trial supports earlier X-ray union with teriparatide after pertrochanteric fracture fixation. It leaves the functional benefit uncertain.** In 50 randomized patients, mean union time was 7.44 weeks with teriparatide and 10.56 weeks with placebo. At 12 weeks all 50 had a Harris Hip Score (HHS). The averages were 69.8 and 68.6 out of 100, a difference of **+1.2 points (95% CI −7.8 to +10.2)**. Five patients in each arm were recorded walking in the community. A ParticleGAN rule based on age and pre-injury hip function did not earn a role in choosing patients for this adjunct. [Thai randomized trial](https://doi.org/10.1038/s41598-025-03720-2) · [Trial registration](https://clinicaltrials.gov/study/NCT03133195) · [Measured outcomes](randomized_outcomes.csv)

![Observed differences in hip function through 24 weeks and model predictions compared with actual held patient scores.](hip_recovery.png)

## What happened to everyday function?

The Thai trial randomized 25 people per arm after fixation. Participants received daily teriparatide 20 µg or placebo starting 48 hours after surgery, with calcium and vitamin D in both arms. The registered course was 12 weeks. The report describes the pre-injury hip score as assessed on the unaffected hip before surgery. It excluded 46 people with elevated parathyroid hormone, ten with renal impairment, and seven already on osteoporosis therapy. The workbook reports function by patient. It provides no individually labeled union times to link a person's X-ray result to their walking. [Trial and supplementary workbook](https://www.nature.com/articles/s41598-025-03720-2#Sec16)

| Observation | Teriparatide | Placebo | Difference (teriparatide minus placebo) |
| --- | ---: | ---: | ---: |
| 12-week HHS, higher is better | 69.76 (25) | 68.60 (25) | +1.16 points (95% CI −7.85 to +10.17) |
| 12-week Timed Up and Go, lower is faster | 36.70 s (25) | 36.90 s (25) | −0.20 s (−7.35 to +6.96) |
| 12-week five chair stands, lower is faster | 36.69 s (25) | 38.80 s (25) | −2.11 s (−9.13 to +4.91) |
| 24-week HHS among survivors assessed | 74.88 (25) | 75.00 (22) | −0.12 points (−9.18 to +8.94) |
| 24-week Timed Up and Go among survivors assessed | 28.70 s (25) | 36.41 s (22) | −7.70 s (−15.47 to +0.06) |
| 24-week five chair stands among survivors assessed | 28.01 s (25) | 36.40 s (22) | −8.39 s (−15.91 to −0.87) |

The 12-week hip-score difference after adjustment for age and baseline HHS was +0.37 points (95% CI −8.94 to +9.67). The final chair-stand result favors teriparatide among assessed survivors. Three placebo patients died between weeks 12 and 24. Time-specific intervals are unadjusted for the multiple endpoints and visits. At 12 weeks, community walking was documented for 5/25 in each arm, with two unclassified on teriparatide and three on placebo. At 24 weeks the number alive and walking in the community was between 5 and 9 on teriparatide and between 6 and 9 on placebo, allowing every unresolved classification. The workbook records timed-test results for two people categorized as bedridden at 12 weeks, which limits comparisons across these measures. [Ambulation categories and test availability](mobility_counts.csv) · [Alive-and-walking bounds](community_bounds.csv) · [Baseline adjustment](baseline_adjusted.csv)

## Did the model identify a group with better recovery?

We fit a separate joint distribution of age, pre-injury HHS and week-12 HHS on 15 participants in each randomized arm. We predicted outcomes under both assignments for the other 20 people before opening their individual outcomes. The trial's group means and published conclusions were already visible. The model used latest verified ParticleGAN 0.16.2, ALZ Unified v17, both reference settings, seeds 22 and 251, and 3,000 updates. At a given seed the settings produced identical archives. New final draws selected the same 11 individuals. [Protocol](PROTOCOL.md) · [Frozen forecasts, scoring code and eight fits](https://github.com/difflabai/osteoporosis-perturb-gan/commit/c15fc41464220fc1eb60fe8d02bd64a210d5583d) · [Shared formulation](../replication_priorities/inputs/formulation.json)

| Method | Assigned-arm mean absolute error, HHS points | Offers at an eight-point predicted gain |
| --- | ---: | ---: |
| Training mean in each arm | 13.03 | 0/20 |
| Ridge regression | 13.70 | 0/20 |
| Five nearest training patients | 13.71 | 0/20 |
| ParticleGAN, 3,000 updates | 19.89 | 11/20 |

The eight-point margin was chosen for this analysis. To advance, the model needed to lower error by two points relative to the best baseline and show a positive lower confidence limit for its treatment rule. It missed both criteria. Its errors at 750, 1,500 and 3,000 updates were 15.65, 17.93 and 19.89. Its final estimated individual gains ranged from −56.8 to +28.9 points. Each treatment arm's observed training ranges covered 17/20 baseline profiles on both inputs. The final synthetic ranges covered 17/20 for placebo and 14–15/20 for teriparatide. Range coverage alone did not predict accuracy. [Errors](held_errors.csv) · [Individual forecasts](forecasts.csv) · [Training and synthetic support](support.csv)

Among the 11 offered treatment by the frozen rule, the six actually assigned teriparatide averaged 77.0 and the five assigned placebo averaged 62.6. That subgroup difference was +14.4 points (95% CI −14.5 to +43.3). Across all 20 held patients, the prespecified inverse-probability estimate for applying the rule versus offering placebo to everyone was +14.9 points (arm-stratified bootstrap interval −17.5 to +46.6). With six treated and five controls among the offers, the raw estimate is sensitive to assignment imbalance. A secondary adjustment using the frozen ridge forecasts gave +7.0 points (−4.0 to +19.8). These estimates are too imprecise for treatment selection. [Treatment rules at all margins](policy_values.csv) · [Observed subgroups](offer_groups.csv) · [Adjusted estimate](adjusted_policy.csv)

## What changes the treatment decision?

Use functional recovery and new-fracture prevention as separate decisions. The Thai trial supports a shorter time to radiographic union in its selected patients. It gives little basis for adding teriparatide solely to restore mobility, or for choosing that adjunct with this model. No serious drug-related adverse event was reported. One treated participant reported an injection-site bruise and one control reported itching. The deaths were attributed by investigators to underlying medical conditions. [Trial results](https://doi.org/10.1038/s41598-025-03720-2)

An independent trial in pertrochanteric fractures compared teriparatide with risedronate. Participants on teriparatide finished the Timed Up and Go 4.4 seconds faster at 12 weeks. Walking ability and walking-aid use showed no clear difference, and mild hypercalcemia and hyperuricemia occurred more often with teriparatide. In a separate femoral-neck fixation program, the combined outcome of healing, avoiding revision, pain control and ambulation occurred in 46/78 versus 46/79 on placebo. Thus a timed-test signal deserves measurement alongside the ability to walk outside and the need for repeat surgery. [Active-comparator trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5551693/) · [Femoral-neck placebo comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC4814417/)

For prevention of another fracture after low-trauma hip repair, the HORIZON trial measured a direct benefit. Annual zoledronic acid initiated within 90 days resulted in 8.6% new clinical fractures versus 13.9% with placebo over a median 1.9 years. Delayed union of the original fracture was reported in 3.2% versus 2.7% (risk ratio 1.17, 95% CI 0.72–1.90). The small teriparatide recovery trial does not compare these drugs for prevention. [HORIZON Recurrent Fracture Trial](https://www.nejm.org/doi/full/10.1056/NEJMoa074941)

## Workbook reconciliation and replay

The placebo sheet contains four extra rows carrying active codes. Their first 68 cells match four participants already on the active sheet. Later fields differ, including entries outside the valid HHS range, and the 12- and 24-week HHS cells on the extra rows are blank. We excluded these rows before splitting the 50 matching-code records. The retained arm averages reproduce the publication. Excluding the four people altogether in a sensitivity analysis gave the same 12-week difference to two decimals (+1.16), and −1.10 points at 24 weeks. Derived records use new numeric study IDs. We retained the randomized assignment, visit, recorded outcomes and missingness. [Sensitivity results](omit_repeated_ids.csv) · [Visits used for scoring](visits.csv)

Use Python 3.11. From the repository root, run the following commands. The fitter checks the installed Python source against the current published wheel and compares all eight refits to the frozen archives. The forecaster restores the generators, verifies archived draws, and regenerates their estimates. The scoring and sensitivity commands compare fresh output with each committed table.

```sh
python -m pip install -r research/hip_healing/requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/hip_healing/fit.py /tmp/hip-healing --jobs 4
python -B research/hip_healing/forecast.py /tmp/hip-healing
python -B research/hip_healing/score.py /tmp/hip-healing
python -B research/hip_healing/checks.py /tmp/hip-healing
python -B research/hip_healing/figure.py /tmp/hip-recovery.png
```

Data adapted from Tanavalee and colleagues (2025), Supplementary Information. The extraction resolves the four extra rows, renumbers the records and derives the scores and comparisons above. [Source workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC12134263.1/41598_2025_3720_MOESM1_ESM.xlsx) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
