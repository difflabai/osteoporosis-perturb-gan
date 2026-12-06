# Can total hip BMD predict vertebral fracture protection for a new drug?

Three randomized comparisons measured new radiographic vertebral fractures. In FRAME, after a first year of romosozumab or placebo and a second year of denosumab in both groups, 21/3,325 versus 84/3,327 participants had a new fracture by month 24. That is about 19 fewer per 1,000 in the radiographic cohort (published RR 0.25, 95% CI 0.16–0.40). In ARCH, both groups received alendronate in year two. Starting with romosozumab gave an estimated 127/2,046 versus 243/2,047 at month 24, about 57 fewer per 1,000 (RR 0.52, 0.40–0.66). These ARCH counts are rounded estimates from the trial’s multiple-imputation analysis. The last-observation-carried-forward sensitivity yielded 74/1,825 versus 147/1,834. In ACTIVE, after 18 months of abaloparatide or placebo, the radiographic groups had 4/690 versus 30/711 new fractures, about 36 fewer per 1,000 (RR 0.14, 0.05–0.39). [FRAME](https://doi.org/10.1056/NEJMoa1607948) · [ARCH](https://doi.org/10.1056/NEJMoa1708322) · [ACTIVE](https://doi.org/10.1001/jama.2016.11136)

The patient counts and background treatments matter when translating an odds ratio to an absolute benefit. ARCH enrolled women with prior fracture and observed nine additional major cardiovascular events per 1,000 in the romosozumab safety group in year one compared with alendronate. ACTIVE reported hypercalcemia in 3.4% receiving abaloparatide and 6.4% receiving its teriparatide comparator. Neither the BMD change nor the modeled vertebral endpoint captures these harms. [ARCH benefit and harm](../benefit_harm_transfer/README.md) · [ACTIVE safety comparison](https://doi.org/10.1001/jama.2016.11136)

FDA qualified percentage change in total hip DXA BMD at 24 months for a specified development context in postmenopausal women with osteoporosis at risk of fracture. ACTIVE measured 18-month BMD. FRAME exceeded the development range and ARCH used an active comparator. In a separate four-year trial, high-dose sodium fluoride increased spine density yet yielded 163 versus 136 new vertebral fractures and 72 versus 24 nonvertebral fractures. These are fracture counts, including repeat events. The SABRE validation table used femoral-neck BMD for fluoride. Its failure is a warning about bone quality and a different measurement site, outside our total hip prediction test. [FDA qualification](https://www.fda.gov/drugs/drug-safety-and-availability/fda-qualifies-total-hip-bone-mineral-density-bmd-surrogate-endpoint-osteoporosis-drug-development) · [Fluoride trial](https://doi.org/10.1056/NEJM199003223221203)

## Forecasts for drugs held out of training

The primary neural forecasts corresponded to vertebral fracture odds ratios of 0.31 in FRAME, 0.51 in ARCH and 0.44 in ACTIVE. The arm-derived odds ratios were 0.25, 0.49 and 0.13. Applying those forecasts to each trial’s observed comparator risk gives about 17, 54 and 23 fewer fractures per 1,000, versus 19, 57 and 36 measured. That absolute translation uses comparator information after scoring. The through-zero regression had the lowest error on both the development drug holdouts and the two new drug identities. All three external comparisons favored treatment; this test cannot assess specificity for ineffective or harmful drugs.

Forecasts and observations below use negative log odds ratio for vertebral fracture. Positive values favor treatment.

| Trial | total hip BMD advantage, percentage points | Primary model | Observed | Outside source range |
| --- | ---: | ---: | ---: | --- |
| FRAME | 5.9 | 1.18 | 1.40 | Yes |
| ARCH | 3.7 | 0.67 | 0.71 | No |
| ACTIVE | 4.25 | 0.82 | 2.02 | No |

Fourteen trials covering eleven drugs had a vertebral-fracture point in panel B. We used the published total hip percentage-point differences and the reported odds ratios wherever tabulated. Two trials had a point in the figure but no numeric value in Table 1. We retained them by reading their marker centers from the 2,088 × 1,416 embedded image on PDF page 3. The vertical calibration uses y=588 at odds ratio 0 and y=239 at odds ratio 1, with y increasing downward. The two readings were 364 and 462. Different readers could vary by about one pixel (0.003 odds-ratio units). We held out every study of the two new drug identities. Source odds ratios came from trial-specific analyses. External odds ratios use published arm proportions. The reported clinical risk ratios above retain the original trial estimand. [SABRE Figure 1B and Tables 1 and 3](https://doi.org/10.1002/jbmr.4433) · [Development extraction](source.csv)

| Method | Source error, holding out each drug | External error |
| --- | ---: | ---: |
| No effect | 0.716 | 1.540 |
| Median drug effect | 0.311 | 0.978 |
| Regression through zero | 0.137 | 0.607 |
| Ridge regression | 0.155 | 0.631 |
| Nearest measured biomarker | 0.215 | 0.682 |
| ParticleGAN primary | — | 0.669 |
| ParticleGAN challenger | — | 0.669 |

Errors are mean absolute errors in negative log odds ratio for vertebral fracture, with equal weight per drug. Source cross-validation was specified for the five classical methods. The external test includes both prespecified ParticleGAN settings. Their seed-matched forecasts were identical here, so the agreement adds no independent evidence. The protocol predates fitting, and the numerical forecasts were committed before scoring. The trial outcomes were already public at study design. [Protocol](PROTOCOL.md) · [Frozen forecast commit](https://github.com/difflabai/osteoporosis-perturb-gan/commit/5df87d9edbeb6ab39f233d9d8ac33b4772748c9b) · [Scores and screening benchmarks](scored.csv) · [Training curves](fits/)

## Reproduce

From the repository root, install the [pinned dependencies](../patient_outcomes/requirements.txt) and run the following commands.

```sh
python -B research/clinical_surrogates/study.py freeze
python -B research/clinical_surrogates/score.py
```

The first command reconstructs the treatment contrasts and classical comparisons and replays all four checkpoints using the biomarker input alone. The second opens the [held-out clinical results](observed.csv). To retrain, run `python study.py prepare` and then `python study.py fit VARIANT SEED` from this study directory for each combination of `primary` or `challenger` with seed 22 or 251. All four fits use the ALZ `unified_v17` formulation, ParticleGAN 0.16.2 and 3,000 updates. Each seed contributes the median clinical outcome of the 64 nearest biomarker values among 512 generated pairs. Two seeds do not increase the number of independent trials. [Formulation](../patient_outcomes/formulation.json) · [Shared conditional model](../functional_transfer/forecast.py)
