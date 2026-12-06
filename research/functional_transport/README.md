# Can an early mobility test identify who needs reassessment after hip-fracture rehabilitation?

When 35 of 70 hip-fracture rehabilitation participants could be reassessed, the original ParticleGAN forecast found **19 of 27 documented shortfalls**. Prioritizing worse earlier function found 19. The most accurate simple score forecast had a mean absolute error of 4.8 seconds, compared with 5.5 for ParticleGAN.

Record inability to complete the test as a reason for direct mobility assessment. Ranking by the six-week time found the same 19 documented slow tests as ParticleGAN. The timed score and need for another person’s supervision answer different questions about walking.

## Treatment and measured function

Kronborg and colleagues randomized 90 people soon after hip-fracture surgery to usual inpatient physiotherapy with or without extra knee-extension strength training. Seventy-four had the two Timed Up and Go measurements needed for training. These measurements describe the rapid postoperative recovery period. Pain and exhaustion limited strength-training participation. [Kronborg et al. and data](https://doi.org/10.1371/journal.pone.0179867)

The independent trial randomized 70 older people after a fall-related hip fracture to adaptability treadmill training, conventional treadmill training or usual physiotherapy. Forecasts started at six weeks and predicted the timed test at ten weeks. Among the 17 assessed in each arm, 8, 10 and 9 people respectively took more than 20 seconds. Thirteen people lacked the six-week test and received first priority for reassessment under every rule. None of those 13 had a ten-week mobility or ambulation-category result. Among those with a ten-week assessment, 2, 1 and 3 people respectively needed supervision or physical support to walk on level ground (FAC below 4). These are different functional outcomes. The treatment comparison remains uncertain with 19 ten-week tests missing. [Van Ooijen et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5198499/) · [Study workbook](https://ndownloader.figshare.com/files/7276397)

## What a follow-up service could detect

The measured shortfall was taking more than 20 seconds on the ten-week Timed Up and Go. For interpretation, 20 seconds is an operational threshold for this analysis and cannot establish safe unaided walking or fall risk. We froze the half-capacity ranking before extracting the target outcomes for scoring. The records had already been public. Training used the source cohort alone. No participant contributed to both cohorts. Treatment assignment was excluded from the model. A ranking determines who would be called in this exercise. The study did not randomize reassessment or measure a benefit caused by making the call. [Frozen order](https://github.com/difflabai/osteoporosis-perturb-gan/commit/cab9e32) · [Protocol](PROTOCOL.md)

| Forecast | Endpoint error, seconds | Found | Known missed | Maximum missed if all unassessed unknowns had a shortfall |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN primary | 5.55 | 19 | 8 | 13 |
| ParticleGAN challenger | 5.55 | 19 | 8 | 13 |
| Earlier measurement | 6.83 | 19 | 8 | 13 |
| Earlier measurement plus mean change | 7.18 | 19 | 8 | 13 |
| Linear regression | 4.77 | 19 | 8 | 13 |
| Empirical kernel | 5.50 | 19 | 8 | 13 |
| Source mean | 9.12 | 11 | 16 | 20 |
| Worse earlier function first | — | 19 | 8 | 13 |

The primary order needed 40, 47, 60 assessments to capture 80%, 90% and all recorded shortfalls, respectively. Worse earlier function first needed 40, 47, 60. These workload figures are specific to the observed participants. 51/70 had paired measurements for absolute-error scoring. The clinical analysis retains all randomized arms and reports missing-status bounds. [Allocation counts](allocation.csv) · [Arm contrasts](decision.json) · [Alternative functional outcomes](secondary.csv) · [Workload](workload.csv)

## Does anchoring to measured function improve transport?

After seeing the initial COPD error, we tested a correction in all three diseases. The ordinary model averages generated follow-up measurements from people with similar starting scores. The corrected version instead averages their changes, then adds that change to the target participant’s observed starting score. We kept the generated pairs, kernel, seeds and training formulation fixed. Applied to this original target, the correction gave an error of **5.54 seconds**, compared with 5.55 before correction. Reversing which cohort trained the model gave **6.46** with the correction and 5.43 without it. Both cohorts had been examined before this additional test.

| Readout | Original direction MAE | Reverse direction MAE | Original direction found / observed shortfalls in the paired subset |
| --- | ---: | ---: | ---: |
| ParticleGAN | 5.55 | 5.43 | 23/27 |
| ParticleGAN, anchored | 5.54 | 6.46 | 23/27 |
| Challenger, anchored | 5.54 | 6.46 | 23/27 |
| Empirical kernel | 5.50 | 5.55 | 23/27 |
| Empirical kernel, anchored | 4.85 | 6.36 | 23/27 |
| Linear regression | 4.77 | 5.77 | 23/27 |
| Earlier measurement plus mean change | 7.18 | 6.67 | 23/27 |

The middle 90% of measured starting scores in the source cohort spanned 14.5–55.4. The corresponding generated interval was 15.2–55.0 after pooling equal draws from the two seeds. It contained 45 of 57 measured external starting scores, compared with 48 inside the source cohort’s interval. [Observed and generated starting-score distributions](support.csv)

Each direction trains four fits on paired observations. At 300, 1,000 and 3,000 updates, the original fits’ average distances between the generated and training means in standardized units were 0.062, 0.090 and 0.083. Both transport settings gave the same primary-direction predictions to the recorded precision. Reversing the cohorts changes the population, intervention and follow-up setting. Numerical agreement across seeds and settings is a reproducibility check. Sampling intervals use actual participants. Neither direction estimates an individual treatment effect. [Both directions](anchor_scores.csv) · [Paired bootstrap error differences](paired_errors.csv) · [Source and target measurement ranges](coverage.json)

## Reproduction

Use the participant-outcomes environment with the published study readers. The protocol uses the released ParticleGAN 0.16.2 wheel, the exact ALZ Unified v17 formulation, two settings, seeds 22 and 251 and 3,000 updates per fit. The downloaded public study data are checked against their recorded SHA-256 values. Committed input projections allow the primary predictions to be reproduced without the target follow-up measurements. The workbook and data links above identify the original investigators. [Input definitions and hashes](design.json) · [Formulation](../patient_outcomes/formulation.json)

```sh
python -B research/functional_transport/forecast.py
python -B research/functional_transport/anchor.py freeze
python -B research/functional_transport/anchor.py score
python -B research/verify_formulation.py --check-pypi
python -B research/replay_treatment.py
```
