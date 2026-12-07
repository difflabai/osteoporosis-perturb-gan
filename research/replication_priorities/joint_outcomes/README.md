# How many women avoided both a clinical fracture and a major cardiovascular event?

In ARCH, fewer women starting romosozumab than alendronate had a clinical fracture in year one, and more had a major cardiovascular event. After reconciling randomized and safety populations, the available counts are consistent with **0.88 fewer to 4.20 more women per 100** assigned romosozumab avoiding both recorded events. The trial did not publish their overlap in the tables used here. Counting either event once addresses a different question from weighting a hip fracture, stroke, infarction or cardiovascular death by its importance to an individual. [ARCH clinical outcomes](https://doi.org/10.1056/NEJMoa1708322) · [First-year fracture counts, slide 58](https://www.nice.org.uk/guidance/ta791/documents/1#page=58) · [Adjudicated cardiovascular events](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=471baba2-7154-4488-9891-0db2f46791e7)

| First-year recorded outcome | FRAME, romosozumab vs placebo | ARCH, romosozumab vs alendronate |
| --- | ---: | ---: |
| Clinical fracture by assignment | 58/3,589 vs 90/3,591 | 79/2,046 vs 110/2,047 |
| Major cardiovascular event by safety group | 30/3,581 vs 29/3,576 | 41/2,040 vs 22/2,014 |
| Possible difference per 100 with neither event | −0.34 to +2.12 | −0.88 to +4.20 |
| Conservative 95% sampling interval for that difference | −1.57 to +3.32 | −3.25 to +6.54 |

Six placebo-assigned participants in FRAME and two alendronate-assigned participants in ARCH received romosozumab and entered its safety analysis. Their cardiovascular event counts were unpublished. We allowed every feasible allocation, put each person back in her assigned arm and allowed either cardiovascular status for assigned participants outside the safety set. For ARCH this left 8 people in the romosozumab arm and 31 in the alendronate arm outside the two reassigned safety groups. We then allowed every possible overlap with a recorded clinical fracture. These ranges apply to events as captured by the trial through the first year. [FRAME registry safety population](https://clinicaltrials.gov/study/NCT01575834?tab=results) · [ARCH registry safety population](https://clinicaltrials.gov/study/NCT01631214?tab=results) · [FRAME fracture publication](https://doi.org/10.1056/NEJMoa1607948)

**Forecast check.** Taking the ARCH fracture proportions as known and assuming fracture and cardiovascular status were independent, the FRAME cardiovascular rates predicted 1.47 extra women per 100 with neither event on romosozumab. ParticleGAN trained on the same historical safety counts predicted 1.51. The possible joint outcomes permit either forecast to be closer. The clinical decision still has separate first-year estimates for benefit and harm, about 15 fewer women with a clinical fracture and 9 more with a major cardiovascular event per 1,000. An assigned-arm cross-tabulation of these events, with follow-up for people excluded from the safety analysis, would resolve more than another fit to the same margins. [Published marginal effects and uncertainty](../cardiovascular_events/README.md) · [Model checks](forecasts.csv) · [Joint outcome bounds](contrasts.csv)

## Reproduction

The offline scorer reads this study’s linked counts and the historical primary arm fits. ParticleGAN used the released 0.16.2 wheel and the identical ALZ Unified v17 formulation across projects, enriched sampling with correction back to the source prevalence, seeds 22 and 251 and 3,000 updates. Both forecasts receive the observed efficacy margin in the evaluation trial. The quoted sampling intervals use simultaneous exact binomial intervals across arms and allow the feasible event allocations. They address a single comparison at a time. [Analysis protocol](https://github.com/difflabai/alz-perturb-gan/blob/6e13fe9ce16c2c8cf6453fa0d591b62952168d8d/research/replication_priorities/joint_outcomes/PROTOCOL.md) · [Sources and populations](studies.csv) · [ParticleGAN formulation and environment](../risk_readout/README.md)

From the repository root, check the stored results with the first command block. The second reproduces each source fit in the treatment environment and checks the installed release against PyPI.

```sh
root=research/replication_priorities
python3 -B "$root/joint_outcomes/evaluate.py" --fit-dir "$root/cardiovascular_events"
```

```sh
root=research/replication_priorities
for seed in 22 251; do
  python3 -B "$root/clinical_events/train_arms.py" enriched primary "$seed" --data-dir "$root/cardiovascular_events" --check-pypi || exit 1
done
```
