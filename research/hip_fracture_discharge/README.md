# Who would early fracture-prevention review reach after a hip fracture?

Among 296 people aged 65 or older discharged after a hip fracture without a record of zoledronate, alendronate or denosumab through discharge, four returned to hospital with another fragility fracture within 180 days. With 72 early review places, ParticleGAN, logistic regression and taking the oldest patients first each reached the same two cases. Requiring a recorded bone mineral density (BMD) measurement would have excluded 198 people, including three of the four cases. The analysis supports keeping a prevention review accessible after hip fracture even when the scan is missing. Four events give little power to distinguish competing ways of setting appointment order. [Frozen predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/a56bb09eeae87858aeef633b2f202ebe018cfa3c) · [Consensus recommendations for people aged 65 and older with hip or vertebral fracture](https://doi.org/10.1002/jbmr.3877)

![Of four repeat-fracture admissions, three occurred in people without a recorded BMD. The chart also shows how often one of the three drugs was documented at discharge each year.](review.png)

## What did the frozen predictions get right?

The Kunshan registry in eastern China links hospital records with provincial deaths. We trained on 404 earlier discharges with seven repeat-fracture admissions within 180 days. Development ended early enough for every training outcome window to finish before 2021. The forecast used age, sex, Charlson score, length of stay and recorded BMD availability. Fracture liaison service (FLS) use was zero throughout development, so we removed it before fitting. We committed individual forecasts and selections before reading later outcomes. Each rule could offer a quarter of the year's candidates an early visit, rounded down. No one actually received a visit through this analysis. [Study design and amendments](PROTOCOL.md) · [Registry publication](https://doi.org/10.1038/s41597-026-07031-7)

| Rule | Early places | 180-day cases reached / missed | Deaths before a fracture among those selected by 180 days |
| --- | ---: | ---: | ---: |
| ParticleGAN, 3,000 updates | 72 | 2 / 2 | 10 |
| Logistic regression on observed patients | 72 | 2 / 2 | 12 |
| Oldest first | 72 | 2 / 2 | 13 |
| Recorded BMD required, then oldest first | 72 | 1 / 3 | 8 |
| Lottery, expected | 72 | 0.97 / 3.03 | 7.78 |

ParticleGAN shared 52 selections with logistic regression and 46 with oldest-first. It forecast 5.06 hospitalizations and had a slightly higher Brier error than logistic regression (0.01331 versus 0.01320). The prespecified advancement threshold was three additional cases over each comparator, positive lower uncertainty bounds and no higher error. Bootstrap resampling of these patients gives a zero difference against either comparator in every sample because the three rules agreed on all four event patients. That interval cannot bound performance in another cohort. [Model errors](errors.csv) · [Paired comparisons, with missing-outcome bounds](contrasts.csv) · [All policies](policies.csv)

All four repeat admissions occurred after day 30. Overall, 32 people died before a fracture within 180 days and the remaining 260 completed the window without a recorded fracture admission. At 365 days there were six recorded cases, 44 deaths first and 63 incomplete windows. The primary model and both ungated comparators each reached three cases, while the BMD-required rule reached two. The endpoint counts hospital admissions for a subsequent fragility fracture. Newly diagnosed outpatient fractures and events outside the registry's coverage could be missed. [Timing sensitivity](timing_sensitivity.csv) · [Follow-up by year and BMD](states.csv) · [Review access by BMD](bmd_capture.csv)

## What could a review change?

Clinical guidance supports offering therapy after a hip fracture in older adults without waiting for a BMD test. In HORIZON, 2,127 patients with a surgically repaired low-trauma hip fracture who were unable or unwilling to take an oral bisphosphonate were randomized to annual IV zoledronic acid or placebo. The first infusion was within 90 days of repair, with calcium and vitamin D in both groups. Median follow-up was 1.9 years. New clinical fracture rates were 8.6% and 13.9%, respectively. Fever and muscle pain were more frequent with zoledronic acid. US labeling contraindicates treatment for hypocalcemia, creatinine clearance below 35 mL/min or acute renal impairment. A review can reconcile existing treatment, preferences and eligibility. These outpatient details and the effect of offering review are unknown here. [HORIZON trial](https://pubmed.ncbi.nlm.nih.gov/17878149/) · [FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021817s032lbl.pdf)

The three-drug definition uses discharge boxes and dated records. All 1,121 zoledronate, 43 alendronate and four denosumab dates labeled as use before admission actually fell during the hospital stay. Among eligible hip-fracture discharges, 156/235 had one of these drugs recorded in 2021, 140/230 in 2022 and 10/137 in the partial 2023 file ending in August. The decline began by the final quarter of 2022 (20/70). The BMD flag agreed with the six site-specific density fields for every held patient. Of the 296 candidates, 110 had calcitonin boxes at discharge. Variation in recording, treatment delivered elsewhere or after discharge, and patient selection limit interpretation. FLS use alone cannot confirm a completed follow-up visit. [Drug-date audit](drug_dates.csv) · [Discharges by year](discharge.csv) · [Quarters](discharge_quarters.csv) · [Measurement audit](measurement_audit.csv) · [Service and BMD records](services.csv)

## Reproduce

The release contains 4,782 admissions. We used the earliest record per available person identifier, grouping repeated biospecimen identifiers where supplied. Recurrent admissions without a shared identifier may be indistinguishable. Zero-fracture records use 24 March 2024 as a censor date and surviving records use 24 April 2024 for vital status. No held positive fracture flag conflicted with a dated episode. Both source workbooks are verified against SHA-256 hashes. [Public data and dictionary](https://doi.org/10.6084/m9.figshare.30971476) · [Outcome date audit](date_audit.csv)

The script verifies the current PyPI wheel against the installed package. Four CPU fits used ParticleGAN 0.16.2 and the same Unified v17 specification as ALZ, both variants and both seeds. The models learned a joint distribution. Real patients and generated rows had equal total weight in the downstream logistic fit. At the final checkpoint seed 22 generated zero events in 4,096 draws and seed 251 generated 72. Both variants produced the same forecasts. Generated rows add no patients to the evidence. [Formulation](../replication_priorities/inputs/formulation.json) · [Draw frequencies](draws.csv) · [Dependencies](requirements.txt)

Run from the repository root after installing the dependencies with Python 3.11. The commands compare fresh fits, forecasts and results with the committed artifacts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
study=research/hip_fracture_discharge
cache=/tmp/kunshan-hip-review
python -B "$study/fit.py" "$cache" --jobs 4
python -B "$study/predict.py" "$cache"
python -B "$study/evaluate.py" "$cache"
python -B "$study/plot.py" "$cache/review.png"
cmp "$cache/review.png" "$study/review.png"
```
