# How well does vertebral fracture protection with denosumab transfer?

DIRECT enrolled Japanese adults with osteoporosis and one to four existing vertebral fragility fractures. During two years, 10/467 denosumab recipients and 38/478 placebo recipients had a new radiographic vertebral fracture. That is **58 fewer people with a new vertebral fracture per 1,000** (95% interval 31 to 87 fewer). Clinical vertebral fractures were also less frequent, by 37 per 1,000 (17 to 61 fewer). Both groups had 18 nonvertebral fractures. The hip-fracture count was too small to resolve a difference. The matched forecast uses the new-fracture endpoint. DIRECT’s primary time-to-event analysis included worsening fractures and reported a hazard ratio of 0.343 (95% CI 0.194 to 0.606). [DIRECT trial](https://pubmed.ncbi.nlm.nih.gov/24646104/) · [Counts in regulatory Table 12-7](https://www.pmda.go.jp/drugs/2013/P201300022/430574000_22500AMX00870_K107_2.pdf#page=12) · [Direct differences](clinical_effects.csv)

Both trials evaluated denosumab 60 mg subcutaneously every six months. FREEDOM enrolled postmenopausal women, including women without a prior vertebral fracture, and counted 86/3,702 versus 264/3,691 new vertebral fractures over three years. These are crude counts in participants with evaluable radiographs. The FREEDOM registry specifies last observation carried forward. Using published rounded risks at two years gives 1.4% versus 5.0% (about 36 fewer per 1,000), compared with 2.1% versus 7.9% in DIRECT. Follow-up length alone cannot explain the higher two-year control risk in DIRECT. [FREEDOM registry](https://clinicaltrials.gov/study/NCT00089791?tab=results) · [FREEDOM trial](https://doi.org/10.1056/NEJMoa0809493) · [Two-year rates in FDA Table 2](https://www.accessdata.fda.gov/drugsatfda_docs/label/2011/125320s5s6lbl.pdf#page=15)

Treatment continuity and advanced kidney disease change the clinical decision. In an observational cohort, delaying a subsequent injection by more than 16 weeks beyond its due date was associated with a higher vertebral fracture hazard than on-time dosing (HR 3.91, 95% CI 1.62 to 9.45). In a separate study of older dialysis-dependent women, the 12-week weighted incidence of severe hypocalcemia was 41.1% after starting denosumab and 2.0% after starting oral bisphosphonates. Those figures apply to that dialysis population. The FDA boxed warning and the need for a transition plan when stopping are relevant to treatment selection. [Dosing-delay study](https://pubmed.ncbi.nlm.nih.gov/32716706/) · [Dialysis cohort](https://pubmed.ncbi.nlm.nih.gov/38241060/) · [FDA safety communication](https://www.fda.gov/drugs/drug-safety-and-availability/fda-adds-boxed-warning-increased-risk-severe-hypocalcemia-patients-advanced-chronic-kidney-disease)

## Can separate arm fits improve prediction?

The treatment endpoint was new radiographic vertebral fracture by 36 months in FREEDOM and 24 months in DIRECT. Each forecast below used source counts alone. Differences use active treatment minus control. Smaller absolute errors and Brier losses are better. The Brier loss gives equal weight to the two randomized arms.

| Forecast | Active risk | Control risk | Difference per 1,000 | Absolute difference error per 1,000 | Mean Brier loss |
|---|---:|---:|---:|---:|---:|
| Joint primary | 0.0% | 0.0% | +0.0 | 58.1 | 0.05046 |
| Separate primary | 0.0% | 3.8% | −38.5 | 19.6 | 0.04814 |
| Source arm proportions | 2.3% | 7.2% | −48.3 | 9.8 | 0.04710 |
| Joint challenger | 1.6% | 1.6% | −0.1 | 58.0 | 0.04912 |
| Separate challenger | 0.0% | 3.8% | −38.5 | 19.6 | 0.04814 |
| Jeffreys smoothing | 2.3% | 7.2% | −48.3 | 9.8 | 0.04710 |
| Pooled source risk | 4.7% | 4.7% | +0.0 | 58.1 | 0.04792 |
| **Observed in DIRECT** | **2.1%** | **7.9%** | **−58.1** | | |

The arm-specific primary model did not clear the frozen advantage rule. Its paired difference in external Brier loss versus the joint primary fit was −0.00232 (95% bound −0.00355 to −0.00134). Versus the empirical source proportions it was +0.00104 (95% bound −0.00009 to +0.00258). Bounds account for uncertainty in the two external binomial risks, conditional on the frozen predictions. [Full comparisons](comparisons.csv) · [Decision](decision.json)

The empirical proportions had smaller errors on both primary measures than the separate model. The primary models generated no events for the denosumab arm across either seed. The separate control fit estimated some fracture risk, although both observed control risks were higher. A zero generated event rate is consequential here given the observed fractures on treatment. All four arm-specific primary fits had the same source event-rate error at their 300-, 1,000- and 3,000-update measurements within each fit. [Learning curves](fits) · [Seed forecasts](seed_forecasts.csv) · [Source fit](forecasts.csv)

Under the protocol’s constant-hazard sensitivity, scaling the historical 36-month arm risks to 24 months gives differences of −25.8 per 1,000 for the separate primary fit and −32.7 for empirical risks. The directly reported, rounded two-year FREEDOM rates give −36.0 per 1,000. Only the last of those three uses observed two-year source risks. [External scores for both time assumptions](external_scores.csv) · [Time-matched source](horizon_sensitivity.json)

## Reproduce

The protocol was committed before training. The target trial was public when selected. Each variant uses 3,000 updates per fit, seeds 22 and 251 and 4,096 draws per arm and seed. Two separate fits have twice the aggregate update budget of one joint fit. All twelve fits use the same ALZ `unified_v17` configuration and ParticleGAN 0.16.2 wheel. The primary and challenger differ only in the two configured RHBI parameters. Generating additional draws adds no independent patients. Aggregated arm counts support a population-level comparison and contain no person-level treatment predictors. [Protocol](PROTOCOL.md) · [Source](source.csv) · [Target](target.csv) · [Formulation](../patient_outcomes/formulation.json) · [Released package](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, the integrated replay loads all twelve new checkpoints, verifies the metadata and regenerates eight study files. To refit a single arm in a separate checkout, use `python -B research/arm_transport/train.py fit active primary 22` with single-threaded BLAS.

```sh
python -m pip install -r research/functional_response/requirements.txt
python -B research/replay_treatment.py
```
