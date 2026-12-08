# Can fracture forecasts guide denosumab use in people receiving dialysis?

**The model did not identify a group with a verified treatment benefit.** In a Tokyo cohort, three-year fracture risk after a common six-month assessment was estimated at 5.9% for people who had started denosumab and 16.3% for those who had deferred it. That is 10.4 fewer fractures per 100 with earlier initiation, with a 95% interval ranging from 2.0 more to 22.1 fewer. Treatment was chosen by clinicians and patients. Just two fractures occurred within three years among the 42 early initiators. The difference supports studying fracture prevention in dialysis patients, but leaves open who would benefit enough to accept the calcium risk. [Cohort study](https://doi.org/10.1371/journal.pone.0309657) · [Patient data](https://doi.org/10.6084/m9.figshare.26404495.v1) · [Absolute risk estimates](risks.csv)

![Three-year fracture risk differences across four analyses and observed outcomes in the held dialysis patients. The treated held group had zero recorded fractures and four unresolved outcomes.](fractures.png)

## What changed when follow-up started at the same point?

The single-center study included 214 hemodialysis patients with osteoporosis. Of the 52 ever given denosumab, 18 had their first recorded injection on the workbook entry date, six before it and 28 afterward. Among those starting afterward, the median delay was five months. The source regimen was 60 mg subcutaneously every six months. The file records the first injection date and cannot establish the duration of continued treatment.

At six months, 178 people were on dialysis, still observed and free of a recorded incident fracture. Of the 136 who had deferred denosumab, four later started, three within the next three years. Compared with those who deferred, early initiators had more previous fractures (43% vs 25%), lower mean radius bone density (0.47 vs 0.53 g/cm²), higher albumin and less diabetes. We weighted patients by how plausible the other treatment history was given their measured characteristics. The effective sample sizes were 38 early initiators and 75 who deferred. Residual differences and unmeasured frailty remain possible. [Eligibility and later use](coverage.csv) · [Balance before and after weighting](balance.csv)

| Three years after month six | Started by month six | Deferred | Deferred minus started, percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| Fracture, unweighted | 5.5% | 19.2% | +13.7 (+2.6 to +23.3) |
| Fracture, overlap weighted | 5.9% | 16.3% | +10.4 (−2.0 to +22.1) |
| Fracture, omit bone density from weights | 6.5% | 13.3% | +6.8 (−4.9 to +17.2) |
| Fracture, censor comparison at a later first dose | 5.9% | 15.1% | +9.2 (−3.0 to +20.6) |
| All-cause mortality, overlap weighted | 18.4% | 39.9% | +21.6 (+2.9 to +38.9) |

The fracture estimate treats death before fracture as a competing outcome. Six early initiators and 40 who deferred died before a recorded fracture within three years. A further six and 27 ended observation early without a recorded fracture or death. Assigning those unknown outcomes either extreme gives weighted fracture-risk ranges of 5.1–19.2% and 13.4–36.9%, respectively. The intervals in the table bootstrap people within groups, conditional on the estimated weights. These comparisons concern survivors at the six-month landmark. They omit deaths and harms before that time. At the 12-month landmark the weighted difference for subsequent fractures was +11.2 points (−1.3 to +23.8). [Landmarks, event counts and missingness bounds](risks.csv)

## Which events occurred after a dose?

The paper reports 45 incident fracture patients, including eight ever treated. The workbook flags 45 incident cases, with a usable fracture month for 44. A broader fracture field flags 114 people and includes past fractures. Four unflagged rows contain the value zero in the fracture-month field. One person's first injection date is after their recorded end of follow-up, and 13 dialysis start dates follow the workbook entry date. We allowed delayed entry into dialysis risk time. [Event and timing audit](source_audit.csv)

**The treated fracture-month origin is ambiguous.** Interpreted from entry, three of the eight fracture months fall before the first dose. The authors describe a median 27.5 months after injection, exactly the median of the eight workbook values. Interpreting those values from injection instead places one fracture more than a month beyond the recorded observation endpoint. Across both interpretations and treatments of this inconsistency, the six-month weighted estimate ranged from 10.4 to 14.6 fewer fractures per 100. Excluding the one undated incident case gave 10.9 fewer. Individual fracture dates are needed to settle the sequence. [Time-origin and missing-event sensitivities](timing_sensitivity.csv)

In the mortality analysis, classifying eventual users as treated throughout credited them with 18.8 person-years before their first recorded injection. With exposure updated on the injection date, the adjusted all-cause mortality hazard ratio changed from 0.40 (0.24–0.67) to 0.48 (0.29–0.80). Updating exposure therefore explains only part of the local survival association. For fracture, the corresponding cause-specific ratios were 0.65 (0.28–1.53) and 0.40 (0.14–1.10) under the entry-based fracture clock. These models used age, sex, radius bone density, prior fracture, albumin and diabetes. The paper's competing-risk fracture model used different adjustments and reported 0.64 (0.27–1.51). Nonrandom prescribing, differences in underlying health, uncertain event timing and lack of repeated exposure data preclude interpreting the survival association as a proven drug benefit. [Time-updated models and person-time](time_updated.csv) · [Published methods and estimates](https://doi.org/10.1371/journal.pone.0309657)

## Did ParticleGAN improve selection?

We fit separate models for early initiation and deferral in the development half. At the six-month landmark, 18 early initiators had known three-year fracture status, including two fractures. There were 52 resolved comparators, including 13 fractures. The predictors were age, sex, radius bone density and prior fracture. We froze predictions for all 107 reserved people before accessing their outcomes. We also froze versions omitting bone density because recipients' scans were measured before their first dose, potentially after the landmark for later starters. [Frozen design](PROTOCOL.md) · [Measurement-time amendment](https://github.com/difflabai/osteoporosis-perturb-gan/commit/7a229387bfaafef313504c9998817858f2c7763e) · [Frozen predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/776ca79b0da51dfd3908d3059315893d2529b60b)

| Method | Flagged for ≥5-point predicted fracture reduction among 90 eligible held people | Brier error among 75 with known status |
| --- | ---: | ---: |
| Development group rates | 90 | **0.117** |
| Real-only logistic regression | 78 | 0.128 |
| Regression with ParticleGAN-generated patients | 45 | 0.123 |
| Same augmentation without the bone density predictor | 36 | 0.121 |

The 750-, 1,500- and 3,000-update errors were 0.137, 0.138 and 0.123. Fresh draws gave 0.122. The primary model predicted 10.1% average fracture risk under the observed exposure across the 75 held people with known status, versus 13.3% observed. The development group rates won on predictive error. [All checkpoints, calibration and group-specific errors](errors.csv)

Seven of 33 flagged people who deferred and three of 35 unflagged people who deferred had a recorded fracture within the horizon. None of the 12 flagged or ten unflagged early initiators had one. Two people in each treated subgroup ended observation early. The estimated advantage was larger in flagged than unflagged people (+14.4 vs +4.6 points), but fell to +10.3 vs +9.1 without bone density. A nonparametric bootstrap cannot generate treated fractures when none were observed. Allowing unknown outcomes and sampling uncertainty gives an upper risk bound of 48% for flagged early initiators. The data cannot validate individualized treatment effects. [Subgroup risk estimates](risks.csv) · [Event support and conservative bounds](held_event_support.csv)

## How does calcium risk change the decision?

In a separate Japanese claims study of 1,032 dialysis patients aged 50 or older initiating an osteoporosis medication, denosumab was associated with 5.3 fewer composite fractures per 100 than oral bisphosphonates over three years (95% CI 0.6–11.3 fewer). The estimate for major adverse cardiac events was 8.2 more per 100 (0.2 fewer to 16.7 more). That was an observational active-comparator study. The Tokyo cohort compared early initiation with deferral. [Active-comparator study](https://pubmed.ncbi.nlm.nih.gov/39761590/)

In US female dialysis patients aged 65 or older, the 12-week weighted incidence of severe hypocalcemia was **41.1% with denosumab versus 2.0% with oral bisphosphonates**. Among denosumab recipients, 73/116 with mildly or moderately low starting calcium developed severe hypocalcemia, as did 534/1,407 with normal starting calcium. In Tokyo, 25 of the 27 model-flagged older women had recorded corrected calcium above 8.5 mg/dL, and no individual follow-up calcium series was available to test their safety. The Tokyo authors report a median calcium nadir of 7.8 mg/dL around one week and one episode of tetany. These populations, outcomes and follow-up periods do not support subtracting one study's harms from another's fracture benefits. [US comparative safety study](https://pubmed.ncbi.nlm.nih.gov/38241060/) · [Local calcium coverage](calcium_coverage.csv) · [Tokyo safety report](https://doi.org/10.1371/journal.pone.0309657)

A useful next treatment comparison would enroll dialysis patients at the prescribing decision, record the severity of kidney-related mineral and bone disease, and capture injection, calcium, fracture and death dates. The FDA boxed warning calls for specialist assessment and frequent calcium monitoring, particularly during weeks 2–10 after each injection. The fracture prediction cannot establish low calcium risk or replace that assessment. [FDA safety communication](https://www.fda.gov/drugs/drug-safety-communications/fda-adds-boxed-warning-increased-risk-severe-hypocalcemia-patients-advanced-chronic-kidney-disease)

## Reproduction

The workbook is the public deposit of Arisa Kobayashi and colleagues. The analysis verifies its SHA-256. Both reference settings and seeds use the current verified ParticleGAN 0.16.2 wheel and the ALZ Unified v17 formulation. The eight fits are replayable from the source. Generated rows contribute half the regression weight and add no patients or events. Within this hospital, we compared the treatment groups using weighted cumulative incidence with death competing, cross-fitted propensity scores and 4,000 within-arm patient bootstrap draws. [Source workbook](https://doi.org/10.6084/m9.figshare.26404495.v1) · [Formulation](../replication_priorities/inputs/formulation.json)

```sh
python -m pip install -r research/dialysis_fracture/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/dialysis_fracture/fit.py /tmp/dialysis-fractures --jobs 8
python -B research/dialysis_fracture/predict.py /tmp/dialysis-fractures
python -B research/dialysis_fracture/evaluate.py /tmp/dialysis-fractures
python -B research/dialysis_fracture/timing.py /tmp/dialysis-fractures
python -B research/dialysis_fracture/ambiguity.py /tmp/dialysis-fractures
python -B research/dialysis_fracture/plot.py /tmp/dialysis-fractures.png
```
