# Who would be referred first for fracture-risk assessment?

With capacity to assess 245 of 1,208 women, prioritizing older age captured 34 of 81 observed three-year fractures. ParticleGAN captured 26. The analysis measures referral yield under the care people actually received.

## Three-year risk and referral yield

Among 1,208 women, 81 had a recorded fracture by three years and 110 were censored before three years without a recorded fracture. The Kaplan–Meier risk was 7.0% (95% CI 5.7 to 8.6%). Under observed prescribing, the estimates were 6.0% on bisphosphonates (35/604 observed events) and 8.0% on calcium/vitamin D (46/604). Death cannot be distinguished from other censoring in this extract, so these are net-risk estimates. [Case counts and intervals](scores.json)

| Referral rule | Held-out Brier error | Observed fractures among those referred | Censoring-weighted share of cases captured |
| --- | ---: | ---: | ---: |
| Training-fold mean | 0.06511 | 18/245 | 22.3% |
| One baseline measure | 0.06318 | 34/245 | 41.6% |
| Two-variable ridge regression | 0.06317 | 33/245 | 40.3% |
| Empirical kernel regression | 0.06326 | 32/245 | 39.1% |
| Unified v17 primary | 0.06852 | 26/245 | 31.7% |
| Unified v17 challenger | 0.06852 | 26/245 | 31.7% |
| Multivariable logistic regression | 0.06485 | 31/245 | 38.0% |
| Prioritize older age | — | 34/245 | 41.6% |

At the same capacity, age alone selected 34 of the 81 observed cases and ParticleGAN selected 26. Their weighted capture difference was −9.9 percentage points (exploratory paired 95% interval −19.9 to −0.2). The interval resamples observed fracture cases with referral lists fixed. The top fifth was rounded up in each held-out fold, yielding 245 referrals. A captured case is a person offered assessment who subsequently had a fracture. Prevented fractures require a trial of the referral and treatment pathway. [Scoring and referral implementation](reproduce.py)

## From risk assessment to fracture prevention

The cohort included women aged 60 or older in primary care in Lleida, Spain, prescribed oral bisphosphonates with or without calcium/vitamin D or calcium/vitamin D alone. The original investigators matched 604 women in each group using observed characteristics. The outcome combined first recorded vertebral, femoral, proximal humeral and distal radial fractures. Follow-up ended at the first recorded fracture, loss of follow-up, death or study end. Bone density, a complete FRAX history and actual medication adherence at baseline were unavailable for the present predictors. The source authors' longer follow-up comparison between treatment groups had HR 0.934 (95% CI 0.67 to 1.31). Prescribing in this cohort was observational. [Real et al., study and public participant file](https://doi.org/10.1371/journal.pone.0118178)

**Screening can change care and fracture outcomes.** In SCOOP, 12,483 UK women aged 70–85 were randomized to usual care or a pathway using FRAX, targeted DXA and treatment recommendations. Osteoporosis medication use at one year was 15% versus 4%. Hip fracture incidence was lower over five years (HR 0.72, 95% CI 0.59 to 0.89), while the primary outcome of all osteoporosis-related fractures had HR 0.94 (0.85 to 1.03). In the independent SALT study, 11,032 women with at least one clinical risk factor were randomized to screening and subsequent treatment or usual care. Its fracture HR was 0.97 (0.87 to 1.08) and hip-fracture HR was 0.91 (0.71 to 1.15). These trials show why a new referral rule needs a comparison of the entire assessment and treatment pathway, including uptake and fractures. [SCOOP](https://pubmed.ncbi.nlm.nih.gov/29254858/) · [SALT](https://pubmed.ncbi.nlm.nih.gov/31220365/)

## Prediction error

Two-variable ridge regression had the lowest error among the simple references. Primary minus reference Brier error was 0.005356 (paired whole-person bootstrap 95% interval 0.003142 to 0.007430). Neither setting met the frozen criterion of at least 10% lower error with an upper difference bound below zero. The two transport settings produced the same forecasts to the stored precision. The interval treats the fitted forecasts and selected comparator as fixed. [Frozen protocol](PROTOCOL.md) · [Scores](scores.json)

## Reproduce the participant-held-out analysis

Five folds held out whole women. The neural model learned the joint distribution of age, BMI and a three-year fracture-risk pseudo-observation computed solely from the training fold. A fixed Gaussian kernel gave risk estimates at held-out ages and BMIs. The empirical kernel used the same bandwidth on real training rows. The full logistic comparator included the recorded pretreatment diagnoses and prescriptions. Scoring accounted for censoring using a training-fold censoring survival curve. Eight missing BMIs were imputed using training medians. Individual risk estimates require external calibration before clinical use. [Cohort and survival target](cohort.py) · [Scoring and risk estimates](reproduce.py)

All 20 fold-specific models used the pinned ALZ Unified v17 formulation on ParticleGAN 0.16.2. Each fold had two seeds (22 and 251) and both transport settings (epsilon/rho 0.35/6 and 0.45/7.5), each trained for 3,000 updates. The generator, critic and particle learning rates were 0.014, 0.021 and 0.0406, with 0.15 training jitter and 0.25 draw jitter. The stored metadata include patient counts, input hashes, three training-only diagnostics and held-out prediction hashes. [Exact formulation](../patient_outcomes/formulation.json) · [Checkpoint records](fits) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, use a clean Python 3.11 environment. The data loader downloads the public source to a local cache and verifies its SHA-256. Set `PARTICIPANT_SOURCE_CACHE` to choose the cache directory. The check perturbs held-out outcomes and reverses treatment labels to verify separation. Replay verifies all checkpoint forecasts and regenerates the scores. Add `--refit` to retrain all 20 models.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python research/participant_outcomes/check.py
python research/participant_outcomes/reproduce.py
```
