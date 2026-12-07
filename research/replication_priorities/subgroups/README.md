# Can age alone guide risedronate selection for hip-fracture prevention?

In HIP, estimated three-year hip-fracture risk fell by 1.3 percentage points in women aged 70–79 selected for osteoporosis. The estimate fell by 0.9 points in the older cohort, whose enrollment relied mainly on nonskeletal risks. Assuming the same relative benefit in both groups would predict a larger absolute benefit in the older group because its placebo risk was higher.

| HIP cohort | Total | Risedronate vs placebo at 3 years | Observed fewer fractures per 1,000 | ParticleGAN projection per 1,000 | Same-drug baseline projection |
| --- | ---: | ---: | ---: | ---: | ---: |
| Age 70–79, recruited for osteoporosis | 5,445 | 1.9% vs 3.2% | 13 | 14.0 | 6.3 |
| Age ≥80, recruited mainly for nonskeletal risk | 3,886 | 4.2% vs 5.1% | 9 | 22.3 | 10.0 |
| Across ages, femoral-neck T-score ≤−2.5 and an existing vertebral fracture | 1,656 | 3.8% vs 7.4% | 36 | 32.3 | 14.6 |

The first two rows are disjoint enrollment cohorts. The third is a later, overlapping analysis of participants from the same trial. The publication reported similar proportions with adverse events, serious adverse events and withdrawals for adverse events in the established-osteoporosis subgroup. The trial supports evaluating bone density and prior vertebral fracture when assessing preventable fractures. The available estimates leave the separate contribution of age unresolved. [HIP original trial](https://doi.org/10.1056/NEJM200102013440503) · [Investigator analysis of established osteoporosis, Tables 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC2785868/)

The reported relative effects in the two enrollment cohorts were 0.6 (95% CI 0.4 to 0.9) and 0.8 (0.6 to 1.2). Their ratio is 0.75. Combining the marginal limits conservatively gives a range of 0.33 to 1.50 for that interaction, with at least 90% simultaneous coverage before source rounding if each original interval achieves 95%. The post hoc group’s reported relative effect was 0.54 (0.32 to 0.91). Counting it as an independent replication would reuse patients. [Reported effects](observed.csv) · [Interaction calculation](contrasts.csv)

Each model made one relative-risk forecast for risedronate from earlier trials. The absolute projection gives every forecast the actual placebo risk in each HIP group and multiplies it by one minus the predicted risk ratio. This isolates the error from carrying the same relative effect across groups. A new clinic would also need a reliable estimate of its untreated risk. The HIP percentages are published cumulative risks. Its reported time-to-event relative effects are used separately for the interaction. A participant-level analysis with age, bone density and prior fracture available together would be needed to test an eligibility rule.

## Reproduce

The forecasts are the archived ParticleGAN 0.16.2 ALZ Unified v17 results used in the [program review](../README.md). The subgroup analysis reuses those fits. From the repository root, run both checks with Python 3.

```sh
python3 research/replication_priorities/audit.py --check
python3 research/replication_priorities/subgroups/score.py --check
```
