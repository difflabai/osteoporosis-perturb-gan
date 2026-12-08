# Does a digital fracture liaison service improve recovery after a femur fracture?

Organized follow-up after a fragility fracture has support from measured fracture outcomes. The Barcelona pilot leaves the additional benefit of its digital pathway uncertain. Its service group began 10.0 points ahead on a 100-point daily-function scale, finished 18.9 points ahead among those measured, and had eight deaths compared with none in usual care. The two arms received different packages of care, so isolating the contribution of the software would require a comparison with otherwise similar liaison care. [Barcelona trial](https://pubmed.ncbi.nlm.nih.gov/42803811/) · [Frozen protocol](PROTOCOL.md)

## How much of the functional difference can we interpret?

Barcelona assigned 60 adults aged 65 or older to the service and 59 to usual care after surgical treatment for a femur fragility fracture. The Barthel Index measures help needed with activities such as transfers, toileting and dressing. Higher scores indicate greater independence. Premorbid function recorded at admission averaged 85.8 in the service arm and 75.8 in usual care. Both groups lost function at discharge. At 12 months the reported means were 80.1 and 61.2. The between-arm difference in the changes of the published means was +8.9 points relative to prefracture function and +11.8 relative to discharge. The changing follow-up samples preclude treating these as paired individual changes. [Baseline table](https://link.springer.com/article/10.1007/s00198-026-08219-8/tables/1) · [Original trajectory](https://link.springer.com/article/10.1007/s00198-026-08219-8/figures/3) · [Visit means](trial_function.csv)

![Function in the Barcelona groups and its sensitivity to unmeasured survivors](functional_outcomes.png)

The mortality difference was +13.3 percentage points (Newcombe 95% interval +4.5 to +24.2). The cause of the imbalance is unresolved. Assigning a score of zero to deaths tests an endpoint combining survival and function. If every survivor contributed to the published means, the service average on this endpoint would be 69.4 and usual care 61.2, a difference of +8.2. Subtracting the original ten-point baseline gap gives −1.8. If five survivors per arm lacked a functional measurement, the same endpoint could range from −1.7 to +15.1 points under extreme assignments. The publication's flowchart specifies questionnaire completion for prescriptions only. All sensitivity estimates use the published rounded means. [Participant flow](https://link.springer.com/article/10.1007/s00198-026-08219-8/figures/2) · [Mortality comparison](mortality.csv) · [Missing-survivor scenarios](missingness.csv)

The registry designated deaths, falls and adequate osteoporosis treatment as primary outcomes and Barthel as secondary. The publication designates refractures and readmissions as primary, and reports infrequent refractures and no statistically clear difference for either outcome. The flowchart lists all 119 participants for those analyses. We could verify neither the event counts by arm nor the functional follow-up denominators in the accessible report, figures and registration. The registry had no posted results on December 8, 2026. [Registered measures](https://clinicaltrials.gov/study/NCT05266755) · [Published endpoints](https://pubmed.ncbi.nlm.nih.gov/42803811/)

## External test of the prognosis model

We trained on 131 people at one Spanish hospital and reserved all 93 at a second hospital from the Amarilla-Donoso cohort of surgical hip fractures. The original cohort excluded people with cognitive impairment and terminal illness. At one year, five people had died at the development hospital and 14 at the reserved hospital. Every survivor had a measured score. The admission score was the only predictor shared with the Barcelona aggregates. The model learned the joint distribution of prefracture and follow-up function conditional on visit and endpoint. All four model states and the predictions at every baseline score were frozen before evaluation at the second hospital. The Barcelona headline result was already public and known. [Patient data and design](https://pmc.ncbi.nlm.nih.gov/articles/PMC7304420/) · [Frozen forecasts](forecasts.csv) · [Shared ALZ formulation](../replication_priorities/inputs/formulation.json)

| Held-out endpoint | People | ParticleGAN mean absolute error | Development linear regression |
| --- | ---: | ---: | ---: |
| One month among survivors | 88 | 13.94 | 13.41 |
| Six months among survivors | 80 | 15.66 | 15.75 |
| One year among survivors | 79 | 16.85 | 16.91 |
| One year with death scored zero | 93 | 22.18 | 22.36 |

Both ALZ Unified v17 settings gave identical final forecasts in this two-dimensional task. At one year the model reduced survivor error by 0.35% against the best simple comparator, below the prespecified 10%. The paired 95% bootstrap interval for the model-minus-regression error was −0.55 to +0.43 points. It conditions on these fits and the comparator selected from the observed errors. Keeping each patient's baseline unchanged gave 29.24 points of error. [All comparators](scores.csv) · [Paired uncertainties](paired_errors.csv) · [Participant predictions](individual_predictions.csv) · [Checkpoints](checkpoints.csv)

Applied to Barcelona's original randomized groups, the primary model expected a **6.8–7.7 point** prognostic gap in one-year function from baseline function alone. The linear model expected 6.6–6.7 points. These are outer bounds over baseline distributions compatible with the reported means, sample standard deviations and five-point score steps, with fractional histogram counts allowed. If restricted to the possible survivors, the primary model's gap ranged from 5.1 to 11.9 points. Absolute predictions transferred poorly. Using the full randomized groups' baseline profiles, the model predicted averages of 54–55 in the service arm and 47–48 in usual care, well below the published follow-up means in both arms. Baseline imbalance can plausibly explain part of the difference. Subtracting these prognostic forecasts cannot recover a causal digital-service effect. [Bounds and both arm means](case_mix.csv)

## What the prescription figures measure

We transcribed all 72 drug-by-arm-by-visit percentages. At every visit from discharge onward, in both arms, the mean of the six displayed categories rounded to the headline chart value. The categories include calcium and vitamin D. At one year this arithmetic yields 19% for the service and 17% for usual care. An individual can appear in multiple categories, so those figures cannot supply the proportion of people on active osteoporosis therapy. [Drug categories](https://link.springer.com/article/10.1007/s00198-026-08219-8/figures/4) · [Headline chart](https://link.springer.com/article/10.1007/s00198-026-08219-8/figures/5) · [Numerical reconstruction](mean_prescriptions.csv)

Using the 39 service and 49 usual-care prescription respondents, the whole percentages are compatible with 11 versus 3 people in the category labeled bisphosphonates, 9 versus 11 on denosumab, and 0 versus 2 in the separately listed zoledronic acid category. Teriparatide was zero in both. Allowing the categories to overlap gives 11–20 service respondents and 11–16 usual-care respondents on any of those drugs, an arm difference between −4.4 and +28.8 percentage points. For the outcome alive with a recorded or possible active prescription among all randomized patients, allowing unknown survivors any status widens that range to −25.7 to +36.4 points. Active prescriptions, drug administration and covered time on a long-interval drug require distinct measurements. [Compatible counts](prescriptions.csv) · [Coverage bounds](coverage_bounds.csv)

## Which evidence supports secondary fracture prevention?

| Study | What it measured | Implication |
| --- | --- | --- |
| Japanese coordinator trial | 163 randomized after mixed fragility fractures. At one year, repeat fractures were reported for 3/66 assessed service patients and 6/68 controls. The difference was −4.3 percentage points (95% interval −13.9 to +5.0). At two years it was 5/58 versus 5/67, or +1.2 points (−8.9 to +12.0). | One-year drug treatment reached 61/70 versus 56/71 in the analysis groups. The fracture estimates allow benefit and harm. With unknown fracture status unrestricted in the randomized population, the one-year difference spans −18.9 to +16.6 points. |
| Norwegian NoFRACT rollout | Seven hospitals introduced a service in three clusters. Of 100,198 people, 4,059 contributed in both periods. After an index hip fracture, adjusted hazard ratios for a second hip fracture were 0.80 (0.69–0.92) in women and 0.74 (0.60–0.92) in men. Mortality hazard ratios after hip fracture were 0.98 (0.92–1.05) and 0.99 (0.92–1.07). | Supports organized secondary prevention. Rollout order was randomized and analyses adjusted for calendar time. Historical comparisons, incomplete reach and inability to link individual treatment to outcomes limit attribution. |
| HORIZON recurrent fracture trial | After low-trauma hip fracture, yearly zoledronic acid begun within 90 days of surgery reduced new clinical fractures from 13.9% with placebo to 8.6% over median follow-up of 1.9 years. | An established therapy gives liaison programs a patient outcome to target. Fever and musculoskeletal symptoms occurred after treatment. |

The Japanese study retained 70 of 83 service patients and 71 of 80 controls for its efficacy sample. Only 18 had an index hip fracture, while 93 had vertebral fractures. Visit-specific fracture denominators changed, and the reported usual-care count fell from three to two between months three and six. We used the counts at each visit. In Norway the primary subsequent fragility fracture definition included distal forearm, proximal humerus and hip. About 78% were offered FLS and 70% assessed. Raw second hip fracture rates per 1,000 person-years were 35.4 versus 39.0 for women and 34.2 versus 39.2 for men. Those raw rates use differing populations and follow-up time. [Japanese trial tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC7929967/) · [Extracted fracture and retention estimates](japan_fractures.csv) · [Drug uptake](japan_treatment.csv) · [NoFRACT](https://pmc.ncbi.nlm.nih.gov/articles/PMC11882684/) · [Norwegian outcomes](norway_outcomes.csv) · [HORIZON recurrent fracture trial](https://pubmed.ncbi.nlm.nih.gov/17878149/)

For a service deciding where to invest, the evidence supports finding fracture patients and following through on effective therapy. To judge what digital coordination adds, compare similar services with and without the digital component. Record actual treatment delivery, repeat fractures, readmissions, deaths and daily function in the original assigned groups, with the denominator for each visit.

## Reproduction

Use the repository requirements, Python 3.11, pyreadstat 1.3.8 for the public SPSS file, Beautiful Soup 4.15.0 for the baseline table, and statsmodels 0.15.0 for the risk-difference intervals. From this directory run the following commands. The cache stores public downloads. Model refitting checks the PyPI release and the installed ParticleGAN files. Each refit compares retained arrays, generator, critic and prior states, final draws and three checkpoints against the deposited archive.

```bash
cache=/tmp/fracture-liaison-data
python -B cohort.py "$cache" 0
for variant in primary challenger; do
  for seed in 22 251; do
    python -B fit.py "$variant" "$seed"
  done
done
python -B fit.py freeze
python -B cohort.py "$cache" 1
python -B validate.py
python -B trial.py "$cache"
python -B fractures.py "$cache"
python -B figure.py
```

The publisher figures are hand-transcribed from the linked originals. The scripts verify their hashes, the online baseline table and registration, agreement between the prescription figures, and the archived output tables. [Input URLs and hashes](sources.json)
