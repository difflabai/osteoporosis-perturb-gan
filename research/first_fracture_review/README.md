# Which women would 151 early fracture-prevention reviews reach?

**In 604 women starting oral bisphosphonates, age alone reached about 24 of 52 recorded first fractures within five years. ParticleGAN reached 13 with the same 151 reviews.** The model assigned identical scores to everyone. In a separate sample of 604 US women, the age-and-weight Osteoporosis Self-Assessment Tool (OST) reached about 34 of 59 measured cases of low femoral-neck bone density with 151 scan slots. These findings support simpler rules for ordering extra appointments. Both rules left documented cases outside the early group. [Frozen procedure](PROTOCOL.md) · [Forecast archive before outcome scoring](https://github.com/difflabai/osteoporosis-perturb-gan/commit/20e0cd0)

![Number of cases reached at a one-in-four budget in two different cohorts](review_yield.png)

The dotted lines give expected cases under random allocation. Fractional counts arise when patients tie for the last slot. The Spanish and US cohorts happen to be the same size. They are separate groups with different outcomes.

## First fractures after starting treatment

The Lleida study matched 604 women starting oral bisphosphonates with 604 starting calcium and vitamin D. Women were at least 60, without known prior osteoporotic fracture or previous bone-active treatment, and received their first prescription in 2005. Matching balanced measured characteristics from 21 Spanish primary care centers. Choice of drug was observational, intake was inferred from dispensing, and the public release includes no baseline DXA, pair identifiers or treatment-specific harms. The outcome is the first recorded osteoporosis-related fracture at or before 1,826 days. Follow-up ended at first fracture, death, departure or last recorded contact. [Primary report and patient-level supplement](https://doi.org/10.1371/journal.pone.0118178) · [Follow-up audit](followup.csv)

| Priority for 151 appointments | First fractures on bisphosphonates (of 52) | First femur fractures on bisphosphonates (of 20) | First fractures on calcium/vitamin D (of 64) | Low-density US scans (of 59) |
| --- | ---: | ---: | ---: | ---: |
| Random | 13.0 | 5 | 16 | 14.8 |
| Older age | 24.1 | 14 | 31 | 21 |
| Lower BMI | 18 | 4 | 16 | 31 |
| Ridge logistic regression | 24 | 13 | 28 | 21 |
| Cox regression | 24 | 13 | 29 | 21 |
| ParticleGAN | 13 | 5 | 16 | 14.8 |
| OST, lower weight and older age | — | — | — | 34.0 |

In the bisphosphonate group, the model reached 11.1 fewer documented cases than age alone (paired person-bootstrap 95% interval, 3.6–17.6 fewer). The recorded femur category is broader than a confirmed hip fracture. Reranking the cohort at larger budgets yielded a different tradeoff. Reaching 80% of recorded first fractures took 330 slots by logistic regression, 400 by age and 484 by ParticleGAN. These workload thresholds were calculated after seeing the outcomes. Neither the ranking nor the observational group difference estimates which women benefited from a bisphosphonate. [Budget comparisons](review_scores.csv) · [Paired comparisons](paired_differences.csv) · [Generated appointment lists](early_reviews.csv) · [Workload for 80% of recorded cases](workload.csv)

Five-year status was unknown for 166 bisphosphonate starters and 187 supplement starters. The age-ranked quarter reached 46% of recorded bisphosphonate-group cases and about 47% after marginal inverse-censoring weighting. Allowing any outcome for the women lost gave a much wider 16–77% range. Death could not be separated from other losses. Cox regression estimated mean five-year risk of 12.2% in the bisphosphonate group; the marginal censoring-weighted event estimate was 9.4%. The trained generative readout estimated zero. [Probability scores and calibration](calibration.csv) · [Missing-outcome bounds](review_scores.csv)

## What would earlier bone-density scans find?

The independent 2017–18 NHANES sample comprises examined US women aged 60 or older with measured weight and BMI and no reported prior osteoporosis diagnosis or hip, wrist or spine fracture. Forty reported a month or more of nearly daily prednisone or cortisone at any time, a proxy for the Spanish prescription variable. Age was top-coded at 80. Of 604 eligible women, 462 had a valid femoral-neck DXA; 59 measured ≤0.577 g/cm² on Hologic equipment. The age-and-weight score found about 34 of these in the first quarter and about 47 in 261 slots. Lower BMI alone found 31 in the first quarter, age alone found 21. Across women aged 60–79, the age-and-weight rule found about 28 of 44 cases with 131 slots. Individual weight was unavailable in the Spanish release. [US scan results and threshold sensitivities](scan_scores.csv) · [Public DXA documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DXXFEM_J.htm) · [Hologic reference threshold](https://www.sciencedirect.com/science/article/pii/S875632820700823X) · [OST derivation](https://pubmed.ncbi.nlm.nih.gov/11580084/)

The US comparison includes all eligible women when allocating slots. Approximately 34.5 of the early OST slots went to participants with missing scans. Across all possible missing outcomes, the proportion of low-density cases reached could range from 21% to 71%. The cohort comparison uses unweighted counts, without estimating US population prevalence. A low femoral-neck measurement is one input to a treatment decision. Other skeletal sites, future fractures and individual treatment responses were unobserved in this analysis. [Individual scan allocations](scan_allocations.csv) · [Independent forecasts](scan_forecasts.csv)

## What failed in model inference?

All 16 fits used ParticleGAN 0.16.2, the current PyPI wheel at training, and the same ALZ Unified v17 recipe. Four patient-disjoint source folds left all bisphosphonate outcomes outside training. Features were age, BMI and glucocorticoid prescription. Missing or implausible BMI was imputed using each training fold. Within the training folds, 46–51 first fractures were recorded among 300–325 women with known five-year status. The logistic and generative models used these known outcomes. Cox regression used the complete training risk sets. The two-seed forecasts were frozen before scoring. The Spanish treatment groups came from one matched study, so cross-group transfer is an internal test. [Source and model code](cohort.py) · [ALZ formulation](../replication_priorities/inputs/formulation.json) · [Archived predictions](forecasts.csv)

The generated fracture coordinate at 3,000 updates ranged from 0.066 to 0.189 across the draws, while training outcome values were zero or one. At all three checkpoints, every draw fell below the frozen 0.5 event threshold. Consequently the nearest-draw readout returned zero for every individual. Each variant produced identical weights and draws at the corresponding seed and fold. The model missed the advancement rule of at least five additional cases against the strongest comparator. [Draw diagnostics](draw_diagnostics.csv) · [Fresh draws from the restored models](fresh_inference.csv)

## What has actually prevented fractures?

In the UK SCOOP trial, 12,483 women aged 70–85 were randomized to fracture-risk screening or usual care. The pathway used FRAX and targeted DXA, and recommended medication to 898 of the 6,233 screening participants. Hip fracture affected 164/6,233 versus 218/6,250 over five years (secondary outcome, HR 0.72, 95% CI 0.59–0.89). The primary outcome of any osteoporosis-related fracture had HR 0.94 (0.85–1.03). Medication uptake increased. The trial found no clear difference in mortality, anxiety or quality of life. This directly tests the screening pathway; the earlier-appointment rules above have no corresponding randomized trial here. [SCOOP randomized trial](https://doi.org/10.1016/S0140-6736(17)32640-5)

FIT randomized 4,432 women with low femoral-neck density and no baseline vertebral fracture to alendronate or placebo for an average of 4.2 years. There were 272 versus 312 clinical fractures overall (relative hazard 0.86, 95% CI 0.73–1.01). In women with baseline femoral-neck osteoporosis, the clinical fracture difference was 6.5 percentage points in favor of alendronate (relative hazard 0.64, 0.50–0.82). Among those with higher density, the relative hazard was 1.08 (0.87–1.35). The trial detected no increase in gastrointestinal or other adverse effects and did not establish long-term rare-harm rates. This is why it matters which patients actually have low density when comparing review strategies. [FIT randomized trial](https://pubmed.ncbi.nlm.nih.gov/9875874/)

## Reproduce

From this directory, use the project Python environment with PyTorch, ParticleGAN 0.16.2, NumPy, pandas, scikit-learn, statsmodels and Matplotlib. The readers cache hash-checked public inputs in the specified directory. Without `--write`, the analysis scripts compare the results with the archive.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache=/tmp/osteo-primary-fracture-v17
python -B fit.py "$cache" --jobs 8
python -B forecast.py "$cache"
python -B survey.py "$cache"
python -B score.py "$cache"
python -B scan_score.py "$cache"
python -B workload.py "$cache"
python -B diagnostics.py
python -B replay.py "$cache"
```
