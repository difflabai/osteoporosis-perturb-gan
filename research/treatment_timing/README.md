# Does starting zoledronic acid with letrozole prevent more fractures?

Z-FAST randomized postmenopausal women with early hormone receptor-positive breast cancer starting letrozole to immediate zoledronic acid (4 mg intravenously every six months) or treatment triggered by low bone density or fracture. At the final visit the adjusted between-group differences in lumbar spine and hip bone density favored immediate treatment by 8.9 and 6.7 percentage points. About a quarter of the delayed group had started zoledronic acid by then. Fractures occurred in **28/301 versus 33/301**, or 17 fewer people per 1,000 with immediate treatment (95% interval 66 fewer to 32 more). The fracture outcome included traumatic fractures. [Z-FAST three-year report](https://pubmed.ncbi.nlm.nih.gov/19433387/) · [Z-FAST final report](https://doi.org/10.1002/cncr.26313)

In the independent N03CC trial, women began letrozole after tamoxifen. At five years 10.2% versus 41.2% had lost at least 5% of lumbar spine bone density. Fractures occurred in 24/274 versus 25/277. Immediate treatment caused more low-grade fever and creatinine elevations. Grade 3 or 4 adverse events over follow-up were reported in 76 versus 68 participants. A common-effect inverse-variance analysis of the two trials’ final fracture counts gives a risk ratio of **0.90 (95% CI 0.63 to 1.29)**. Each trial contributes once. Both trials addressed bone density as their primary outcome. A fracture advantage from immediate treatment remains uncertain. [N03CC randomized trial](https://doi.org/10.1002/cncr.29327) · [Five-year synthesis and safety data](clinical.json)

**The 36-month counts differ between sources.** Z-FAST’s paper reports 17/301 versus 19/301 with fracture. Its registry reports 18/300 versus 21/300. The paper’s denominators match its final report, so the incremental analysis uses the paper throughout. With a constant risk rate, the paper’s interim data project 9.23% versus 10.30% at month 60, compared with 9.80% versus 11.39% from the registry. The final paper describes its assessment at month 61. Extending the paper-based forecast from 60 to 61 months gives 9.38% versus 10.46%. [Registry fracture outcome](https://clinicaltrials.gov/study/NCT00050011?tab=results) · [Sensitivity estimates](clinical.json)

## How accurately did the model predict later events?

Both model variants assigned the same source risk to the two arms at each seed. Their average was 3.71%. The empirical model, which preserved the measured 36-month rates, predicted additional fractures more accurately on the primary comparison. Its forecast also had lower Brier loss in N03CC.

| Evaluation | Arm | Recorded events in scored interval | Primary | Challenger | Empirical constant rate | Carry-forward |
|---|---|---:|---:|---:|---:|---:|
| Z-FAST final | upfront | 11/284 (3.9%) | 2.5% | 2.5% | 3.8% | 0.0% |
| Z-FAST final | delayed | 14/282 (5.0%) | 2.5% | 2.5% | 4.3% | 0.0% |
| N03CC | upfront | 24/274 (8.8%) | 6.1% | 6.1% | 9.2% | 5.6% |
| N03CC | delayed | 25/277 (9.0%) | 6.1% | 6.1% | 10.3% | 6.3% |

For a later report in the same cohort, the score counts only newly recorded events among those with no event previously recorded. These aggregate denominators do not adjust for censoring or prove continuous observation. The N03CC score uses its full randomized population. The conditional generator used one source trial, two arms and no participant-level covariates. It gave identical binary event frequencies in both arms at each seed. [Forecasts by seed](seed_risks.csv) · [Evaluation counts](evaluation.csv)

Against the empirical constant-rate forecast, the primary model’s difference in equal-arm Brier loss was +0.00038 (95% bound -0.00034 to +0.00148). Against carry-forward it was -0.00158 (95% bound -0.00336 to -0.00044). Lower is better. The prespecified rule required the upper paired bound to be below zero for both comparisons. The model did not pass. The bounds treat the forecasts as fixed. [All six forecasts and scores](metrics.csv) · [Paired comparisons](comparisons.csv) · [Frozen protocol](PROTOCOL.md)

## Reproduce

The four new fits use released ParticleGAN 0.16.2 with the same ALZ `unified_v17` formulation, primary and challenger settings, and seeds 22 and 251. Each fit ran 3,000 updates. The event probability is the fraction of 4,096 draws above zero per arm and seed. Synthetic draws add no trial participants. The target reports were public when this retrospective protocol was written. [Exact formulation](../patient_outcomes/formulation.json) · [ParticleGAN 0.16.2](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, the integrated replay loads the fitted weights and checks all seven new outputs. To refit one model, run `python research/treatment_timing/train.py fit primary 22` in a separate checkout.

```sh
python -m pip install -r research/functional_response/requirements.txt
python -B research/replay_treatment.py
```
