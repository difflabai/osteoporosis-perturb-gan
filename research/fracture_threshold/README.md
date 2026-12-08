# Did a bone-density cutoff change repeat fractures after a minor fragility fracture?

**The Glasgow data do not justify moving the historical −2.0 T-score cutoff for recommending oral bisphosphonates.** Across 764 people aged 60 or older near the cutoff, recommendations were much more common at lower bone density. At the exact threshold, however, the estimated increase was only 9.6 per 100 people (95% interval −4.9 to +23.4). The estimated difference in repeat fractures at two years was +5.5 per 100 (−2.0 to +13.2). The weak change in recommendations, uncertain fracture contrast and missing medication-use records prevent a credible estimate of the drug effect from this threshold. [Glasgow study and participant workbook](https://doi.org/10.1371/journal.pone.0198006) · [Frozen analysis plan](PROTOCOL.md)

![Observed recommendation rates by age and density, and interval estimates at the threshold for age 60 and above](threshold.png)

## What happened on either side?

The West Glasgow service assessed patients about six weeks after a low-trauma fracture in 1999–2007. Its recommendation to the general practitioner depended on age, fracture type and lowest spine, total-hip or femoral-neck T-score. For a nonvertebral fracture at age 60 or above, the published threshold was −2.0. Of the 5,011 assessed attendees, 2,271 met this analysis's age and minor-fracture criteria. The workbook groups sites into hip, major and minor. It does not specify which minor-fracture patients had a wrist fracture. Our estimates apply to attendees who received a full assessment. [Methods and selection](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0198006) · [Counts and follow-up](followup_counts.csv)

| Observed within half a T-score unit | At or below −2.0 | Above −2.0 |
| --- | ---: | ---: |
| People | 410 | 354 |
| Oral bisphosphonate recommended | 236 (57.6%) | 36 (10.2%) |
| Recorded subsequent fracture by 24 months | 23 | 21 |
| Died by 24 months before a subsequent fracture | 13 | 16 |
| Follow-up ended early without either recorded event | 79 | 58 |
| Two-year cumulative fracture incidence allowing for early censoring | 6.04% | 6.53% |

The 47.4-point difference in average recommendation rates compares whole bands spanning −2.5 to −1.5. To estimate the change *at* −2.0, we fitted a separate slope on each side, giving the most weight to the closest patients. The resulting recommendation estimates immediately below and above were 34.4% and 24.8%. The corresponding fracture estimates were 10.7% and 5.2%. These local estimates are imprecise, and their differences should not be read as effects of taking a drug. The full study reported an adjusted fracture hazard ratio of 0.60 for a recommendation across all fracture sites and follow-up. That longer, broader comparison addresses a different question. [Local estimates and intervals](threshold_contrasts.csv) · [Original full-cohort analysis](https://doi.org/10.1371/journal.pone.0198006)

| Analysis at −2.0 | Change in recommendations per 100 (95% interval) | Change in repeat fractures per 100 (95% interval) |
| --- | ---: | ---: |
| Within 0.25 T-score units | −12.1 (−32.1 to +8.8) | +10.5 (+1.4 to +21.2) |
| Within 0.50, primary | +9.6 (−4.9 to +23.4) | +5.5 (−2.0 to +13.2) |
| Within 0.75 | +15.7 (+4.9 to +26.7) | +2.9 (−3.7 to +9.6) |
| Primary, excluding the closest 0.05 on each side | +32.9 (+15.3 to +49.4) | +1.7 (−9.8 to +12.5) |
| Primary, restricted to those still alive, observed and fracture-free at two months | +10.1 (−4.1 to +23.6) | +4.2 (−3.0 to +11.7) |

The estimated change in recommendations reversed sign in the narrowest window. The prespecified check among 50–59-year-olds also found an imprecise change at that group's own −2.5 threshold (−14.4 points, interval −46.8 to +17.8). In the primary older group, the estimated age change at −2.0 was +0.6 years (−1.7 to +3.0). The two-year mortality difference was −1.5 per 100 (−9.9 to +6.9). The data cannot rule out baseline imbalance, informative loss to follow-up or other service differences. Intervals use 2,000 person-level resamples by side and assume approximate linearity within the chosen window. They do not correct for curvature or unmeasured confounding. [Age-specific checks](age_thresholds.csv) · [Recommendation counts by tenth of a T-score](recommendation_bins.csv)

## Did ParticleGAN improve the estimate?

We trained on 1,152 people outside the widest window and froze individual predictions for all 1,119 inside it before scoring their follow-up. Inputs were age, sex, BMI and whether BMI was missing. We excluded the T-score and recommendation so the adjustment could not mechanically reproduce the clinical rule. Training used the joint distribution of those inputs and a censor-weighted two-year fracture outcome. The primary comparison used the 764 people in the inner window. Published aggregate outcomes and the outer training records were visible before fitting. [Frozen forecasts and scoring code](https://github.com/difflabai/osteoporosis-perturb-gan/commit/8402a0431b76bf55d7cf1c07e702fddc7dbdd9fa) · [Held follow-up](held_followup.csv)

| Frozen risk adjustment | Brier score in 764 people (lower is better) | Estimated fracture difference per 100 | Width of 95% interval |
| --- | ---: | ---: | ---: |
| Constant training incidence | 0.05905 | +5.47 | 15.22 |
| Four-feature logistic regression | 0.05847 | +5.37 | 15.06 |
| ParticleGAN, 3,000 updates | 0.05937 | +5.25 | 15.08 |
| ParticleGAN, fresh draws | 0.05917 | +5.27 | 15.15 |

ParticleGAN reduced the interval width by 0.94% (0.43% with fresh draws) against the frozen 10% target. Its prediction error exceeded the logistic model's. Brier scores at 750 and 1,500 updates were 0.05920 and 0.05892. The two reference settings gave the same forecasts. At the final checkpoint, one seed's generated feature ranges contained 273 of the 1,119 held participants, and the other's contained none. The model missed the criteria for improving risk adjustment and adds no evidence for changing the cutoff. [Prediction errors](held_accuracy.csv) · [Generated feature coverage](support.csv) · [Individual predictions](forecasts.csv)

Time to subsequent fracture came from the first follow-up field, with death before fracture treated as a competing event. Time to death came from the separate mortality field. We estimated administrative censoring within each side and bandwidth and re-estimated it in each bootstrap sample. An independent Aalen–Johansen calculation gave 6.04% and 6.53% for the two group risks. An independent weighted least-squares calculation reproduced the primary cutoff estimates. Risk adjustment subtracts a fixed prognostic prediction, so its intercepts in the full table represent residuals. [Outcome coding and independent checks](audit.py)

## What can a service act on?

Widening the review range from −2.0 to −1.75 would encompass 187 additional people in this historical cohort. Twenty-six already had a bisphosphonate recommendation. Of the remaining 161, twelve had a recorded subsequent fracture by 24 months, eight died before another fracture and 27 were lost early. These are counts of people who could receive a review. The number of fractures prevented by a new recommendation is unknown. The workbook records neither actual initiation and persistence nor individual drug harms. [Workload and observed outcomes](extension_workload.csv)

For improving treatment uptake, a separate randomized trial tested a concrete service change. Among 361 adults with an upper-extremity fragility fracture, 48% started a bisphosphonate within six months with nurse case management, compared with 28% when the service identified patients and notified primary care. The intervention also increased care meeting the trial's definition from 44% to 76%, allowing for an informed decision to decline treatment. Direct service cost was CAD 66 versus CAD 18 per participant. Those measurements support testing case management where the bottleneck is starting appropriate treatment. Fracture reduction from that service change remains a separate endpoint. [C-STOP randomized service trial](https://doi.org/10.1002/jbmr.3557)

Direct evidence for fracture prevention depends on the population and drug. In the randomized oral alendronate FIT trial in women without a baseline vertebral fracture, women with femoral-neck osteoporosis had 6.5 percentage points fewer clinical fractures over about four years. In the subgroup with higher femoral-neck density the hazard ratio was 1.08 (95% CI 0.87–1.35). The trial found similar rates of gastrointestinal adverse effects. In a separate six-year trial of 2,000 women aged 65 or older with hip osteopenia, fragility fractures occurred in 122 women assigned intermittent intravenous zoledronate and 190 on placebo. Neither trial assigned an oral drug according to a lowest-site −2.0 cutoff after a minor fracture. [Alendronate FIT trial](https://pubmed.ncbi.nlm.nih.gov/9875874/) · [Zoledronate fracture trial](https://doi.org/10.1056/NEJMoa1808082)

## Reproduction

Use Python 3.11 and the repository root. The four fits use the released ParticleGAN 0.16.2 wheel, the two ALZ Unified v17 settings, seeds 22 and 251 and 3,000 updates. The fitter verifies the latest PyPI release, its wheel, installed package source and the identical ALZ formulation hash. It compares every archived model array after refitting. Fresh draws are regenerated separately from archived draws. Synthetic records add no patients. [ALZ specification](https://github.com/difflabai/alz-perturb-gan/blob/1e27b66141a57f1066933716941b6e9d51f8bae8/research/replication_priorities/inputs/formulation.json) · [PyPI release](https://pypi.org/project/particlegan/0.16.2/)

```sh
python -m pip install -r research/fracture_threshold/requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/fracture_threshold/fit.py /tmp/glasgow-threshold --jobs 4
python -B research/fracture_threshold/predict.py /tmp/glasgow-threshold
python -B research/fracture_threshold/score.py /tmp/glasgow-threshold
python -B research/fracture_threshold/service.py /tmp/glasgow-threshold --plot /tmp/threshold.png
python -B research/fracture_threshold/audit.py /tmp/glasgow-threshold
```
