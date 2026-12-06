# What fracture benefit transfers to men starting or continuing androgen deprivation?

In HALT, men receiving androgen-deprivation therapy for nonmetastatic prostate cancer were randomized to denosumab 60 mg subcutaneously every six months or placebo. New vertebral fractures through three years occurred in 10/679 and 26/673 men with evaluable spine images. That is **24 fewer men with a new vertebral fracture per 1,000** (95% interval 7 to 43 fewer). The trial’s primary endpoint was spine bone density at two years. The fracture finding came from a prespecified secondary endpoint. [Randomized trial](https://doi.org/10.1056/NEJMoa0809003) · [Registry outcomes](https://clinicaltrials.gov/study/NCT00089674?tab=results)

Imaging and symptomatic fracture answer different treatment questions. Across all 734 randomized men per group, any qualifying fracture occurred in 38 versus 53 (20 fewer per 1,000, 95% interval 46 fewer to 4 more). For time to first clinical fracture, the three-year Kaplan–Meier estimates were 4.7% versus 5.2% and the hazard ratio was 0.94 (0.57 to 1.55). Serious adverse events were reported in 253/731 exposed denosumab recipients and 222/725 placebo recipients. These were all-cause events. Advanced kidney disease and continuity of six-month dosing also affect the decision to start treatment. [Registry definitions and safety populations](https://clinicaltrials.gov/study/NCT00089674?tab=results) · [Kidney safety and dosing continuity](../arm_transport/README.md)

**Missing radiographs.** The fracture analysis omitted 55 randomized denosumab recipients and 61 placebo recipients who lacked an evaluable baseline and follow-up pair. If their outcomes were all unknown, the trial sample could range from 105 fewer to 53 more vertebral fractures per 1,000. With 734 randomized per arm, 16 more fractures among the excluded denosumab recipients than among the excluded controls would erase the crude difference. This sensitivity addresses the excluded participants. Time at risk may also vary among participants with an evaluable follow-up film. [Missing-outcome bounds](clinical_bounds.csv) · [Trial inclusion rule](https://clinicaltrials.gov/study/NCT00089674?tab=results)

## Does knowing the local control risk improve the forecast?

Transferring the FREEDOM empirical odds ratio to HALT’s local control risk predicted 1.25% treated risk, close to the observed 1.47%. Using DIRECT’s control risk instead gave 2.64%. The arm-specific ParticleGAN source fit generated no denosumab fractures. Local calibration raised its HALT forecast only to 0.014% (about 0.14 per 1,000). The empirical relative-effect forecast had lower Brier loss, including the entire paired 95% bound. The model comparison uses the primary ALZ formulation with separate source-arm fits. All percentages in the forecast columns refer to the treated arm.

| Evaluation | Control observed | Treated observed | Original model | Model with local control | Empirical odds ratio with local control | Empirical risk difference with local control |
|---|---:|---:|---:|---:|---:|---:|
| HALT | 26/673 | 10/679 (1.5%) | 0.0% | 0.0% | 1.3% | 0.0% |
| DIRECT | 38/478 | 10/467 (2.1%) | 0.0% | 0.0% | 2.6% | 3.2% |

The primary model did not establish an advantage over both prespecified references in HALT. Its paired Brier difference was 0.000208 (95% bound 0.000019 to 0.000510) against the empirical odds-ratio forecast and −0.000004 (95% bound −0.000007 to −0.000002) against the original model. Lower Brier loss is better. These bounds condition on the published forecasts and local controls. [Scored forecasts](external_scores.csv) · [Paired loss bounds](paired_brier.csv) · [Decision](decision.json)

The empirical model gives a 95% predictive interval of **3 to 16 events among 679** in HALT. It propagates source and control-arm sampling uncertainty under a common odds ratio, plus variation in the treated count. Differences in the true treatment effect across settings would introduce additional uncertainty. The local comparator outcomes come from the evaluation trial itself. Planning before enrollment requires an independent baseline estimate from a comparable population. [Predictive intervals](empirical_intervals.csv) · [Alternative control sources and denominators](local_controls.csv)

## Reproduce

The input probabilities come from the twelve previously trained ParticleGAN 0.16.2 checkpoints using the shared ALZ `unified_v17` configuration. This experiment freezes new predictions without refitting the generators. It uses reported source-arm denominators for smoothing. Neither synthetic draws nor repeated reports add clinical participants. The target publications were available when the protocol was written. [Frozen protocol](PROTOCOL.md) · [Checkpoint-backed source predictions](../arm_transport/forecasts.csv) · [ALZ formulation](../patient_outcomes/formulation.json) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, the integrated replay reconstructs the source forecasts from weights before recomputing seven analysis outputs. For an isolated run with those source forecasts present, execute `calibrate.py freeze`, `calibrate.py score` and `clinical.py` in `research/local_risk`.

```sh
python -m pip install -r research/functional_response/requirements.txt
python -B research/replay_treatment.py
```
