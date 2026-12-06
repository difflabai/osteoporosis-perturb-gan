# How much fracture prevention does a second zoledronate infusion add?

In women aged 50–60 with bone density T scores between −2.5 and 0, the ten-year randomized comparison of intravenous zoledronate (5 mg at baseline and at year five) versus 5 mg at baseline alone yielded **21 fewer women with a fragility fracture per 1,000** (unadjusted 95% interval from 40 more to 81 fewer). Two infusions versus placebo yielded 80 fewer per 1,000 (17 to 143 fewer). The direct one-versus-two comparison leaves the value of returning for a second infusion uncertain. [Bolland et al., Table 2](https://doi.org/10.1056/NEJMoa2407031)

| Women with at least one fracture by year 10 | Placebo, n=351 | Baseline infusion only, n=351 | Baseline and year-five infusion, n=352 |
|---|---:|---:|---:|
| Fragility fracture | 99 | 78 | 71 |
| Major osteoporotic fracture | 69 | 49 | 41 |
| Any fracture | 124 | 96 | 87 |
| Morphometric vertebral fracture | 39 | 23 | 22 |

The fragility outcome includes radiographic vertebral fractures. The prespecified site categories for major osteoporotic fractures were wrist, spine, shoulder, hip or pelvis. These outcomes overlap. The primary trial analysis of morphometric vertebral fractures accounted for missing follow-up radiographs with multiple imputation and adjusted its two placebo-comparison p values for multiplicity (0.04 for two infusions and 0.08 for one). Of 703 participants assigned active drug at baseline, 581 received their second assigned infusion of active drug or placebo. Eight had uveitis after initial zoledronate and none had uveitis after the second infusion. The direct regimen contrasts estimate the effect of assignment. [Trial report](https://doi.org/10.1056/NEJMoa2407031) · [Direct contrasts](direct_effects.csv)

**What transfers from older women.** An earlier trial randomized 2,000 women aged 65 years or older with hip osteopenia to four infusions at 18-month intervals or placebo. Over six years, 122/1,000 on zoledronate and 190/1,000 on placebo had a fragility fracture. These older participants supply the training counts. Their active arm provides one forecast shared by both schedules in younger women. The U.S. labeled prevention schedule is 5 mg every two years and the label contraindicates use with creatinine clearance below 35 mL/min or acute renal impairment. The five-year interval here comes from the trial. [Reid et al.](https://doi.org/10.1056/NEJMoa1808082) · [FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021817s032lbl.pdf)

## Can the source outcome select treatment?

At a requirement of 20 fewer women with a fragility fracture per 1,000 per planned infusion, both ParticleGAN variants selected placebo. They assigned the same source risk to the active and placebo arms. The empirical rule carried forward a reduction of 68 per 1,000 and selected one infusion because the source offered no evidence to distinguish the two active schedules. In the independent younger cohort, the point estimate for the second infusion (20.5 per 1,000) sat almost exactly on that threshold. The direct randomized interval permits both a worthwhile additional benefit and harm. Evidence of equivalence between the regimens would require a margin and sufficient precision.

| Source rule | Selected option at the stated threshold | Target benefit per 1,000 vs uniform control | Benefit after illustrative burden per 1,000 (simultaneous 95% bounds) |
|---|---|---:|---:|
| Empirical source rates | One infusion | +59.8 | +39.8 (-73.9 to +152.1) |
| ParticleGAN primary | Placebo | +0.0 | +0.0 (+0.0 to +0.0) |
| ParticleGAN challenger | Placebo | +0.0 | +0.0 (+0.0 to +0.0) |
| Half the source difference | One infusion | +59.8 | +39.8 (-73.9 to +152.1) |
| No added benefit | Placebo | +0.0 | +0.0 (+0.0 to +0.0) |
| Uniform placebo | Placebo | +0.0 | +0.0 (+0.0 to +0.0) |
| Uniform one infusion | One infusion | +59.8 | +39.8 (-73.9 to +152.1) |
| Uniform two infusions | Two infusions | +80.3 | +40.3 (-71.7 to +150.5) |

Benefit is a woman avoiding a fragility fracture on the target endpoint. An exact zero in the table means both rules assign everyone identically. The burden is an illustrative preference per planned active infusion. The confidence bounds use a simultaneous family of exact binomial intervals for target arm risks. They can be much wider than the single unadjusted contrasts above. The estimates apply to treatment assignment in the randomized populations. [All threshold results](policy_values.csv) · [Direct comparisons against each uniform treatment](uniform_comparisons.csv) · [Absolute forecast errors by option](effect_transfer.csv)

The primary model assigned 16.0% to both older-trial arms, compared with the source rates of 19.0% on placebo and 12.2% on zoledronate. [Source estimates](source_estimates.csv) · [Fit records](fits)

**Exploratory readout check.** After seeing the frozen choices, we rescaled each continuous draw from the −1/+1 encoding to the event-probability scale, clipped to [0, 1] and averaged. The resulting primary estimate favored zoledronate by 1.9 fewer fractures per 1,000. The older trial recorded 68 fewer per 1,000. Both variants still chose control at the stated threshold. [Readout results](readout.csv)

## Reproduce

The two variants use released ParticleGAN 0.16.2, the shared ALZ Unified v17 formulation, seeds 22 and 251, 3,000 updates per fit and 4,096 draws per seed and condition. Each fit uses only the earlier or proxy event counts. A source arm’s binary outcomes are fully summarized by its events and denominator. The model receives no additional person-level predictors. This analysis was designed retrospectively with the published trial results available. [Protocol](PROTOCOL.md) · [Source counts](development.csv) · [Target counts](evaluation.csv) · [Model configuration](../patient_outcomes/formulation.json)

From the repository root, the integrated replay loads the four trained checkpoints and regenerates eight result files. A fresh fit in a separate checkout uses `python -B research/clinical_decision_transfer/train.py fit primary 22` with single-threaded BLAS.

```sh
python -m pip install -r research/functional_response/requirements.txt
python -B research/replay_treatment.py
```
