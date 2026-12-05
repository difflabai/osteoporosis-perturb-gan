# Do hip-fracture effects transfer between bisphosphonate trials?

Across seven confirmation trials, predicting zero hip-fracture benefit had the lowest mean absolute error. Earlier trials and ParticleGAN both overestimated benefit in several populations. Two randomized care decisions have more direct support in their own populations. One tested prevention of subsequent clinical fractures after a recent hip fracture. The other used hip-fracture risk to offer assessment and treatment to older women.

## Absolute effects across populations

| Independent confirmation | Follow-up, years | Hip fractures on active / placebo | Observed fractures averted per 1,000 | ParticleGAN at observed control risk |
| --- | ---: | ---: | ---: | ---: |
| Alendronate, FIT 2 | 4.2 mean | 19/2,214 vs 24/2,218 | 2.2 | 4.1 |
| Risedronate, VERT Europe | 3 | 11/408 vs 9/408 | −4.9 | 9.6 |
| Risedronate, HIP | 3 | 137/6,197 vs 95/3,134 | 8.2 | 13.2 |
| Zoledronate, ZEST | 2 | 1/89 vs 1/92 | −0.4 | 4.6 |
| Zoledronate, Reid 2018 | 6 | 8/1,000 vs 12/1,000 | 4.0 | 5.1 |
| Zoledronate, HORIZON RFT | 1.9 median | 23/1,065 vs 33/1,062 | 9.5 | 13.2 |
| Ibandronate, BONE | 3 | 17/1,954 vs 4/975 | −4.6 | 1.6 |

The observed values use crude arm risks over each trial’s follow-up. Positive values favor active treatment. The last column translates the frozen relative-effect forecast using the confirmation trial’s placebo risk. That risk was available only for the retrospective translation. Sparse events dominate some estimates, especially ZEST and BONE. IBAN IV and BONE used different formulations. [Source arm counts and trial periods](confirmations.csv) · [Risk ratios and approximate intervals](clinical_effects.csv) · [Händel et al., hip-fracture plot on page 213](https://pmc-oa-opendata.s3.amazonaws.com/PMC10152340.1/hanm068033.ww.pdf#page=213)

**After hip-fracture repair.** In HORIZON RFT, the first zoledronic acid or placebo infusion was given within 90 days after surgery. Both groups received calcium and vitamin D. At 24 months the Kaplan–Meier risk of any new clinical fracture was 8.6% versus 13.9%, or about 53 fewer people with a clinical fracture per 1,000. The hip-specific hazard ratio was 0.70 (95% CI 0.41 to 1.19). Mortality during follow-up was 9.6% versus 13.3%. Fever and musculoskeletal symptoms were more common after active infusion. The study excluded patients with creatinine clearance below 30 mL/min. Neither the trial-level forecasts nor fracture counts quantify recovery of walking ability. [HORIZON Recurrent Fracture Trial, Tables 2–3](https://doi.org/10.1056/NEJMoa074941)

**Selecting a population.** In HIP, risedronate reduced three-year hip-fracture incidence from 3.2% to 1.9% in women aged 70–79 recruited for osteoporosis. Rates were 5.1% and 4.2% in women aged 80 or older recruited primarily for nonskeletal risk factors (P = 0.35). Eligibility changed with age, so this comparison cannot isolate an age–treatment interaction. ZEST improved bone density in frail older women, with one hip fracture in each arm. Evidence on fracture prevention in that population remains limited. [HIP](https://pubmed.ncbi.nlm.nih.gov/11172164/) · [ZEST](https://doi.org/10.1001/jamainternmed.2015.0747)

**Risk-guided care.** SCOOP randomized 12,483 UK women aged 70–85 to usual care or a pathway that used FRAX hip-fracture risk, targeted bone-density assessment and treatment recommendations. At five years, 164 versus 218 women had a hip fracture (2.6% versus 3.5%, HR 0.72, 95% CI 0.59 to 0.89). The primary outcome of all osteoporosis-related fractures had HR 0.94 (0.85 to 1.03). This supplies a tested comparator for any proposed ML-guided referral rule. The trial evaluated the whole care pathway. [SCOOP randomized trial](https://pubmed.ncbi.nlm.nih.gov/29254858/) · [Counts and baseline risk analysis](https://pubmed.ncbi.nlm.nih.gov/29480960/)

## What the model learned

Each forecast starts with a randomized trial of the drug under evaluation. ParticleGAN learned the distribution of effects from the three other drugs’ anchor trials. We then weighted its draws by how well they agreed with the first trial of the drug under evaluation. We committed the numerical forecasts before scoring 7 separate confirmation trials. All results were already public when we chose this retrospective design. [Frozen protocol](PROTOCOL.md) · [Training trials](anchors.csv) · [Frozen forecasts](forecasts.csv)

| Forecast | Mean absolute error | Direction agreement |
| --- | ---: | ---: |
| Earlier trial of the same drug | 0.57631 | 54.2% |
| Zero effect | 0.37729 | 0.0% |
| Gaussian empirical-Bayes prior | 0.57000 | 54.2% |
| Three-point empirical prior | 0.58079 | 54.2% |
| Unified v17 primary | 0.58080 | 54.2% |
| Unified v17 challenger | 0.58080 | 54.2% |

Error is measured in log risk ratio for hip fracture. Each drug program contributes equally after averaging its confirmation trials. The primary model’s error minus the best reference was +0.2035 (paired whole-program bootstrap 95% interval +0.0259 to +0.3890). The two transport settings returned identical forecasts to the stored precision. Neither met the frozen requirement for a 10% error reduction and a paired upper bound below zero. The interval uses only four independent programs and treats the selected reference as fixed. [Program errors](program_errors.csv) · [Scores](scores.json)

Equal program weighting means that BONE, with only four hip fractures in its control arm, has the same influence as the entire zoledronate program. A good zero-effect forecast across this panel cannot overturn direct randomized evidence for a particular population and endpoint. The empirical prior closely reproduced the neural forecast with only three observed support points. Individual treatment-response predictions require patient-level validation.

## Reproduce the result

All 16 fits used the shared ALZ conditional architecture with ParticleGAN 0.16.2 and the Unified v17 recipe. Each of the four programs has two independent seed initializations (22 and 251) and two transport settings. Training used 3,000 updates, 64 particles, latent dimension 16 and batch size 64. Effective generator, critic and prior learning rates were 0.014, 0.021 and 0.0406. Jitter was 0.15 during fitting and 0.25 when drawing predictions. The two epsilon/rho settings were 0.35/6 and 0.45/7.5. The training curves at 300, 1,000 and 3,000 updates measure fit to the three historical anchors. [Shared ALZ configuration](../patient_outcomes/formulation.json) · [Per-fit metadata and inference weights](fits) · [Released wheel](https://pypi.org/project/particlegan/0.16.2/)

Independent refits using only the four anchor rows reproduced all 16 sets of inference weights, per-fit metadata and the frozen forecast file exactly.

From the repository root, install the pinned research dependencies in a Python 3.11 environment and replay the checkpoints. The replay verifies each stored forecast, reconstructs the input effects from the published estimates or arm counts, and rebuilds both scoring tables. Pass `--refit` to fit all 16 models from scratch.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/trial_replication/reproduce.py
```
