# Do early bone-density scans reach women who later fracture their hip?

**For prioritizing an early scan, an age, BMI and walking-speed point score performed as well as either ParticleGAN model in the French evaluation. Requiring a timed walk would nevertheless exclude some women with confirmed low bone density.** The decision here is the order of appointments when only one woman in four can receive an early scan. Women outside the early queue still need access to routine assessment. [Frozen protocol](PROTOCOL.md) · [Individual forecasts frozen before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/commit/27ae2ef21fd49841106ebfefff46e5486ab04ad1)

![Hip fractures in and outside the early scan queue in France, alongside confirmed and unknown scan results under three US appointment rules.](scan_and_fracture_yield.png)

## Density and future hip fractures favor different appointments

We trained a density model on 392 women with usable femoral-neck scans in US NHANES III phase 1. We trained a separate model directly on recorded hip fractures in 5,009 French EPIDOS participants. Both models saw only age, BMI and walking-speed bands when predicting outcomes. The French evaluation used the 2,538 women outside the French training set, of whom 98 subsequently fractured their hip. The independent US phase included 523 women with all predictors, of whom 417 had usable scans and 185 had confirmed low density. [US exam file and codebook](https://wwwn.cdc.gov/nchs/data/nhanes3/1a/exam-acc.pdf) · [EPIDOS cohort and data](https://doi.org/10.1371/journal.pone.0120125)

| Pre-scan priority | US confirmed low scans in 130 early slots | French hip fractures in 634 early slots | Of these fractures, how many also had low density? |
| --- | ---: | ---: | ---: |
| Uniform allocation | 46.0 | 24.5 | 23.0 |
| Older age band | 55.4 | 43.8 | 40.2 |
| Older, leaner and slower, equal points per category | 58.8 | 48.8 | 45.2 |
| US logistic regression for low density | 63.6 | 44.3 | 40.3 |
| US ParticleGAN for low density | 55.4 | 48.0 | 45.0 |
| French logistic regression for hip fracture | 62.7 | 45.6 | 42.6 |
| French ParticleGAN for hip fracture | 56.1 | 48.0 | 43.6 |

Fractional counts are expected yields under random selection within a tied priority group. Against equal points, the density-trained ParticleGAN reached 0.8 fewer future fractures (paired bootstrap 95% interval −4.3 to +2.2). The fracture-trained ParticleGAN also reached 0.8 fewer (−7.4 to +5.0). Adding gait to age and BMI in the French logistic regression reached 0.7 more fractures (−7.3 to +8.9). In the US low-density logistic model it reached 0.6 more measured low scans (−6.0 to +7.7). Neither generator passed the prespecified advancement criterion. [All budgets, cutoffs and checkpoints](review_yields.csv) · [Paired comparisons](paired_differences.csv)

The pre-scan point score missed about half the subsequent fractures at this capacity. Even within its early queue, requiring a low femoral-neck T-score would exclude another 3.6 of 48.8 expected fracture cases. In all 7,547 French participants, 23 of the 289 who fractured were in the higher density category. EPIDOS released categories, so that group cannot be split into normal density and osteopenia. An earlier analysis used a known density measurement at the prioritization stage. Here every ranking precedes the scan. [Earlier post-scan study](../replication_priorities/participant_decisions/README.md) · [Pre-scan results](review_yields.csv)

## Why the fracture model’s probabilities are unsuitable for counseling

The direct ParticleGAN predicted a mean hip-fracture probability of **36.2%**, against **3.86% observed**. Logistic regression trained on the same women predicted 3.83%. Of 249 women assigned at least 90% risk by ParticleGAN, 27 fractured. The two final generators for women without fracture produced only four or six distinct rounded profiles in 4,096 draws each. The actual 4,818 women without fracture occupied 44 profiles. A profile almost absent from the generated nonfracture group can consequently receive a very high estimated probability. Resampling the model with fresh noise retained a yield of 48.0, so stable rankings gave little reassurance about absolute risk. [Calibration](calibration.csv) · [Profile coverage](class_distributions.csv) · [High-risk predictions](high_risk_predictions.csv) · [Fresh forecasts](fresh_forecasts.csv)

## What happens when a walk is missing?

Of all 606 US phase 2 women aged 75 or over, 82 had no timed walk. Of those 82, 32 had a valid scan and **16 had confirmed low density**. The remaining 50 had no scan result. Absence of a walk has no single recorded cause. It should not automatically send someone to the back of the queue. [Coverage by survey phase](access.csv)

After detecting this gap, we froze a secondary comparison. When the walk was unavailable, we averaged the US logistic model’s scores over compatible phase 1 profiles. With the original 130 appointments, this gave 18 places to women without a walk. Three had confirmed low density, two had density above the cutoff and 13 had unknown density. The number of confirmed low scans reached overall changed from 63.6 to 59.8. Because scan availability differed between queues, the true difference on these same women could range from **10.0 fewer to 9.3 more** low scans. Alternatively, retaining all original offers and adding those 18 would take **148 appointments** and include at least three more confirmed cases. This quantifies the workload of preserving access. It does not measure fractures prevented. [Secondary forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/8c0a297a4fb28faf49927142967b1ec20b72fb12) · [Missing-scan bounds](access_bounds.csv) · [Added appointments](followup_capacity.csv)

## What changed fractures in randomized trials?

The UK SCOOP trial offered a FRAX-based screening and treatment pathway to women aged 70–85. It recommended treatment to 898/6,233 women in the screening arm. Over five years, 164/6,233 women offered screening and 218/6,250 receiving usual care had a hip fracture, a crude difference of 0.86 fewer women per 100 (95% score interval 0.25–1.47 fewer). The reported hip-fracture hazard ratio was 0.72 (0.59–0.89). The primary outcome of any osteoporosis-related fracture remained uncertain (HR 0.94, 0.85–1.03). This is evidence for the tested screening pathway. Replacing its assessment with these three predictors would require a new treatment-outcome comparison. [SCOOP trial](https://pubmed.ncbi.nlm.nih.gov/29254858/) · [Observed randomized counts](randomized_outcomes.csv)

A femoral-neck cutoff can also miss people with evidence of treatment benefit. In Auckland, 2,000 ambulatory women aged 65 or older with osteopenia at one or more hip sites were randomly assigned to zoledronate or saline in a double-blind trial. Over six years, 122/1,000 women receiving zoledronate and 190/1,000 receiving saline had a fragility fracture. The hazard ratio remained 0.63 (0.49–0.80) after excluding 163 women with osteoporosis at any measured site. Hip fractures alone were infrequent (8 versus 12). The trial reported no atypical femoral fractures or osteonecrosis of the jaw in either group. It evaluated four infusions over six years and cannot identify individual treatment benefit in EPIDOS. [Auckland trial](https://doi.org/10.1056/NEJMoa1808082)

## Reproduction and limits

These are unweighted comparisons within the observed samples. The US density cutoff is 0.577 g/cm². Sensitivity results use 0.558. NHANES timed two usual-pace eight-foot walks. We use distance divided by the mean available time. French gait, age and BMI come in bands and the workbook’s BMI description conflicts with the publication. The publication’s BMI intervals match the category counts and use 30 as the upper edge of the middle band. Both files are hash-checked. The French low-density category contains 74.1% of the held-out women, compared with 44.4% of the measured US validation sample. The cohorts use different measurement procedures. The French release contains a binary hip-fracture outcome over a mean 3.8 years without individual event or death times. Earlier work had already examined aggregate French results. [Encoding and data sources](cohort_data.py) · [Author’s Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4378915/)

All 12 fits used the released ParticleGAN **0.16.2** wheel and the identical ALZ Unified v17 specification (SHA-256 starts with `d05242cc`). Both settings produced identical archived arrays for the same training population and seed, yielding six distinct fitted states. A second download and refit reproduced every array. Restoring the final weights reproduced the individual forecasts. The scripts below check archived outputs with the [project dependencies](../../requirements.txt) and `xlrd==2.0.1`. Run from this directory. [Shared formulation](../replication_priorities/inputs/formulation.json) · [PyPI release](https://pypi.org/project/particlegan/0.16.2/)

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
gait_cache=/tmp/osteoporosis-gait-data
python -B fit_gait.py "$gait_cache" --jobs 4
python -B infer.py "$gait_cache"
python -B fresh.py
python -B evaluate.py "$gait_cache"
python -B access_rules.py predict "$gait_cache"
python -B access_rules.py score "$gait_cache"
python -B followup_capacity.py "$gait_cache"
python -B diagnostics.py "$gait_cache"
python -B randomized.py
python -B figure.py
```
