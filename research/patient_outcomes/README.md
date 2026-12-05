# Forecasting vertebral fractures in postmenopausal osteoporosis

The pooled trial median had the lowest held-out error. A class-specific empirical forecast came closer than ParticleGAN to the benefit of teriparatide over risedronate in VERO. A separate romosozumab comparison showed why a treatment ranking also needs cardiovascular outcomes.

A separate same-drug replication study examines hip-fracture prevention across populations. [Replication results](../trial_replication/README.md)

## Trial-level validation

We extracted all 34 active-versus-placebo comparisons in the appendix fracture plot. Four bisphosphonate contrasts had no vertebral fractures in either arm and supplied no relative-effect estimate. The AMG 162 study shared one placebo arm across two drug classes. It counts once as a study. Sums of the transcribed columns reproduce the forest plot totals, including the 46 shared controls in both rows. Twenty study clusters entered development and ten were reserved. Eight held-out studies had a supported class. Both denosumab studies fell in the reserved set. One romosozumab fitting study was insufficient for a conditional forecast. The remaining conditions were bisphosphonates (BP), parathyroid hormone receptor agonists (PTHR), and selective estrogen receptor modulators (SERM). [Händel et al.](https://doi.org/10.1136/bmj-2021-068033) · [Appendix, Figure S2, page 209](https://pmc-oa-opendata.s3.amazonaws.com/PMC10152340.1/hanm068033.ww.pdf#page=209) · [Arm counts](trials.csv) · [Exclusions](excluded.csv)

| Forecast | Mean absolute error | Correct direction, trial-weighted |
| --- | ---: | ---: |
| No effect | 0.546 | 0.0% |
| Pooled study median | 0.425 | 75.0% |
| Class median with two pooled pseudo-trials | 0.436 | 75.0% |
| Unified v17 primary | 0.485 | 75.0% |
| Unified v17 challenger | 0.487 | 75.0% |

Errors are in log risk ratio units. Each study receives equal weight. A zero prediction earns a direction match only for an observed zero. For the primary fit, the mean error difference versus the class-median reference was +0.050 (paired whole-study bootstrap 95% interval -0.022 to +0.109). Both v17 settings missed the prespecified promotion threshold. [Arm-level predictions and observed confidence intervals](reserved_predictions.csv) · [Errors by trial](trial_errors.csv) · [Scores, coverage and uncertainty](scores.json)

Fracture ascertainment and follow-up differ across studies. The HORIZON-PFT row uses the counts printed in this plot, and the HIP estimate is marked as extracted from Eastell 2021. The outcome cannot distinguish effects on hip fracture, mobility or pain. Held-out errors give each study equal weight, including small trials with a single event or zero in one arm.

## Two treatment comparisons

**Teriparatide versus risedronate.** In VERO, postmenopausal women with severe osteoporosis and prior vertebral fracture received daily injected teriparatide or weekly oral risedronate. By 24 months, 28/516 (5.4%) versus 64/533 (12.0%) of women with evaluable radiographs had a new vertebral fracture, about 6.6 fewer per 100. The crude risk ratio was 0.45 and the published adjusted ratio was 0.44 (95% CI 0.29–0.68). Primary v17 forecast 0.67, the challenger 0.65, the class-median reference 0.54, and the pooled forecast 1.00. Clinical fractures also favored teriparatide (hazard ratio 0.48, 95% CI 0.32–0.74). The nonvertebral fragility fracture interval included 1. All-cause serious adverse events were reported in 138/683 versus 117/683. The radiographic, clinical-fracture and safety analyses use different denominators. [VERO publication](https://pubmed.ncbi.nlm.nih.gov/29129436/) · [Registered outcomes and adverse events](https://clinicaltrials.gov/study/NCT01709110?tab=results)

**Romosozumab versus alendronate.** During the first year of ARCH, before both groups received alendronate, new vertebral fractures occurred in 3.2% versus 5.0% in the registry radiograph analysis (RR 0.64, 95% CI 0.46–0.89). The publication’s multiple-imputation analysis gave 4.0% versus 6.3% (RR 0.63). Both v17 settings abstained under the two-study rule. The precision-weighted forecast was 0.50 and the pooled and shrinkage forecasts were 1.00. Serious adjudicated cardiovascular events occurred in 50/2,040 (2.5%) versus 38/2,014 (1.9%) in year one. The few fitting studies leave a material uncertainty in transferring a class effect to a specific product and patient population. [ARCH registry, month 12](https://clinicaltrials.gov/study/NCT01631214?tab=results) · [ARCH publication](https://doi.org/10.1056/NEJMoa1708322)

VERO and ARCH were active-comparator studies outside the placebo-only modeling table. The source review also covers head-to-head studies, so the model validation is retrospective. These direct comparisons provide clinically grounded positive controls for fragility-fracture prevention. For a new candidate, a model prediction of vertebral protection cannot establish an acceptable cardiovascular tradeoff or an effect on mobility.

## Reproduce the forecasts

The entry point uses the ALZ NeuroKO Unified v17 formulation on ParticleGAN 0.16.2. The generator and critic each have two 96-unit tanh layers. Each of two seeds runs 3,000 updates for each transport setting. Effective generator, critic and particle learning rates are 0.014, 0.021 and 0.0406. Training used 0.15 jitter and sampling used 0.25. The primary uses epsilon 0.35 and rho 6. The challenger uses epsilon 0.45 and rho 7.5. Patient outcomes supply new targets for training from scratch. [Exact settings](formulation.json) · [ALZ reference implementation](https://github.com/difflabai/alz-perturb-gan/blob/c47faa214435cd60560d8aecb2145315408a6957/paper_watch/alztest/harness.py) · [Released wheel](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, use Python 3.11 in a clean environment. The recorded fits used NumPy 1.26.4, pandas 1.5.3 and CPU execution with PyTorch 2.14.1+cu130. `--refit` replaces the four local inference checkpoints. Omitting the flag reloads them and verifies the individual forecasts before regenerating both validation rounds.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/patient_outcomes/reproduce.py
python research/patient_outcomes/reproduce.py --refit
```

The release wheel SHA-256 is `5d5fe74b8c7f3c01897544f8018885e0a91a8e243bfc1c5ea2a017c58cef20a2`. Appendix PDF SHA-256 `39709b59f930b508186afe59c2bb19e8924e9ed6f78029b8b4a9426d653b47e7`. Each fit records its training-table hash, effective rates, three training-error checkpoints and per-condition forecasts. The fixed study split and trial tables allow independent rescoring. The external checks use published studies. None was a prospective clinical test. [Prespecified comparisons](PROTOCOL.md) · [Trial split](split.json) · [Fits and learning curves](fits) · [Second forecast](second_forecast.json)

The project also includes a patient-level test of referral rules for fracture-risk assessment. [Participant-level results](../participant_outcomes/README.md)

## When an established treatment is withdrawn

The continuation study tests whether the initiation-trial forecasts carry over after patients have already received treatment. [Bisphosphonate extension and treatment-transition evidence](../treatment_withdrawal/README.md)
