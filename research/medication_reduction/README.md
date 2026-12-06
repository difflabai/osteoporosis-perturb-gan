# How much fracture protection persists when zoledronate replaces denosumab?

After at least two years of denosumab, the DST trial randomized 101 people to continued six-monthly denosumab or to a zoledronate sequence. In the first year the three zoledronate groups followed the same initial policy and reported three people with vertebral fractures among 76 randomized. There were none among 25 continuing denosumab. The difference was **3.9 additional documented vertebral fractures per 100 people switched** (unadjusted 95% CI −9.6 to +11.0). These counts leave room for clinically important excess risk. In the continued group one participant had a femoral neck fracture. The trial's sample size was based on BMD change. [DST randomized trial](https://doi.org/10.1001/jamanetworkopen.2024.43899)

Median lumbar spine BMD changed by −0.68% after switching and +1.30% with continuation over one year. Within the zoledronate arm, 6/15 people with at least three years of previous denosumab and 5/58 with at most 2.5 years lost more than 5% of lumbar spine BMD. Reviewing only the longer-exposed group would identify six of 11 measured losses while missing five. Prior duration was observational. All three women with incident vertebral fractures already had a vertebral fracture, and two had received denosumab for at least four years. Those numbers do not validate a fracture-prediction rule based on duration. [DST supplement, eTable 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC11555552.1/jamanetwopen-e2443899-s002.pdf#page=4) · [Duration contrasts](secondary.csv) · [Trial discussion](https://doi.org/10.1001/jamanetworkopen.2024.43899)

The earlier AfterDmab participants had reached osteopenic BMD after a mean 2.2 years on denosumab. In their first randomized year one of 27 women receiving zoledronate and none of 30 continuing denosumab had a reported vertebral fracture. The continuation group’s subsequent fractures followed its later discontinuation. The forecast was trained on the first-year window. With one event, both v17 variants generated zero estimated risks in both arms. Sparse historical data give no basis for promising fracture protection with one infusion. The US denosumab label calls for transition to an alternative antiresorptive if treatment stops. DST tested a specific transition, with continued denosumab as the comparator. [AfterDmab trial and fracture timing](https://doi.org/10.1002/jbmr.3853) · [FDA denosumab label, section 5.6](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/125320s224lbl.pdf#page=9)

## What the earlier trial contributed

All four ParticleGAN fits used the earlier trial alone. The table gives their frozen forecasts and the performance after receiving outcomes from eight participants in each later-trial arm. Every possible random selection of those pilot participants was weighted by its exact probability. Evaluation used the other participants. Brier loss measures error in forecasting individual binary outcomes and RMSE measures error in the difference between arm risks. Lower values are better. Both metrics describe a single historical trial. [Frozen risks](priors.csv) · [Evaluation protocol](PROTOCOL.md)

| Method | Earlier forecast, reduced / continued | Brier loss | Risk-difference RMSE, percentage points |
|---|---:|---:|---:|
| ALZ primary | 0.0% / 0.0% | 0.02034 | 5.31 |
| ALZ challenger | 0.0% / 0.0% | 0.02034 | 5.31 |
| Earlier arms separately | 5.4% / 1.6% | 0.02028 | 5.14 |
| Earlier arms pooled | 2.6% / 2.6% | 0.02030 | 5.31 |
| Pilot only | — | 0.02396 | 6.61 |

The primary model missed the prespecified requirement to beat every updated baseline on both errors. Giving four historical observations of weight to each arm was a design choice. In an additional comparison on the same held-out records, the primary forecast left fixed had Brier loss 0.01974 against 0.02034 after updating. The corresponding risk-difference errors were 4.02 and 5.31 percentage points. Incorporating this small pilot added enough variability to worsen both measures. In other trials a fixed forecast may fail if the population, regimen or endpoint changes. [All pilot sizes and borrowing weights](validation.csv) · [Matched comparison with the fixed forecast](updating.csv)

The clinical risk intervals use the actual later-trial data. Simulated pilot allocations, seeds and generated draws add no independent clinical observations. The margin table shows the upper limit of the observed contrast against several tolerances. Its five-per-100 threshold is illustrative. [Observed contrast](clinical.csv) · [Tolerance thresholds](margins.csv)

## Reproduction

The two variants follow the ALZ Unified v17 settings for 3,000 updates with seeds 22 and 251, using ParticleGAN 0.16.2. Each study has a commit containing the earlier-trial fits and forecasts before scoring. These publications were public at study selection. Replay from the repository root in the reference Python 3.11 environment.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt scipy==1.16.0
python research/verify_formulation.py --check-pypi
python research/medication_reduction/forecast.py freeze
python research/medication_reduction/score.py
python research/medication_reduction/clinical.py
python research/medication_reduction/additional.py
```

To refit in a separate checkout, run `python research/medication_reduction/forecast.py fit VARIANT SEED` for each combination of `primary` and `challenger` with 22 and 251, then replay. [Earlier counts and sources](earlier.csv) · [Later counts and sources](later.csv)
