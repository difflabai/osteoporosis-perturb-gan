# Genistein across bone, lung and cognition

**[The concentration check failed](model/README.md).** Against four measured exposures in one cell line, CellGemma identified one correctly. The pooled osteoclast scores put both controls above zero but failed sensitivity checks. The study in people remains separate from these model results.

**Keep purified genistein as a human bone-density comparison. Drop spot urinary genistein as a predictor here.** A trial measured higher bone density at two sites. No fracture benefit follows from these results. The [airway growth observation](https://github.com/difflabai/copd-perturb-gan/blob/96528d5/research/treatment/airway/README.md) and [small cognitive trial](https://github.com/difflabai/alz-perturb-gan/blob/8b78c74/research/treatment/genistein/README.md) do not establish benefit in COPD or Alzheimer's disease. The three programs do not constitute three replications.

## Would the published trials change a decision?

* In [389 postmenopausal women with low bone density](https://pubmed.ncbi.nlm.nih.gov/17577003/), both arms received calcium and vitamin D. At two years the reported group differences favored genistein by **0.062 g/cm² at the femoral neck** (95% interval 0.049–0.073) and **0.10 g/cm² at the spine** (0.08–0.12). The authors reported more gastrointestinal problems and discontinuation (19% vs 8%). They did not measure fractures. The two printed neck changes subtract to 0.072. We retain the authors' between-arm estimate because the [trial analysis](https://www.fosteumplus.com/assets/pdfs/annals-internal-medicine.pdf#page=3) used a mixed model with repeated visits. Raw changes need not reproduce the fitted contrast. The [third-year analysis of 138 women](https://pubmed.ncbi.nlm.nih.gov/18796517/) followed a subset.
* A [separate randomized trial](https://pubmed.ncbi.nlm.nih.gov/37167726/) in 200 postmenopausal women taking glucocorticoids compared genistein with alendronate. That population, active control and outcome differ from a fracture-prevention comparison in primary osteoporosis. Increases in density within both groups cannot establish interchangeability or fracture noninferiority.
* A [formulation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3140810/) measured peaks after repeated administration. Its unconjugated concentration **includes protein-bound compound**. Fasting and fed mean unconjugated peaks were 0.052 µM (8 participants) and 0.011 µM (10). Means after hydrolysis were 2.95 µM (9) and 2.60 µM (10). Conjugates, parent and free parent are different measurements. These values cannot be transferred directly to the trial products, lung lining fluid, bone or brain.
* The COPD [structure-based pick](https://github.com/difflabai/copd-perturb-gan/blob/96528d5/research/treatment/airway/README.md) scored +2.14 for growth in one donor at 5 µM. This nominal level is about 96 times the higher of the two parent peaks. The **1 µM** [CellGemma projection](https://github.com/difflabai/copd-perturb-gan/blob/96528d5/research/treatment/decline/FOLLOWUP.md) is about 19 times that peak. Neither measures free cellular exposure. The treatment question would change with independently measured function at a supported exposure, across donors, with preserved viability. No human dose is inferred.

## Can a urine measurement improve prediction?

We committed the [rule](PROTOCOL.md) at `d080dc6` before matching exposures to outcomes. We held out whole two-year NHANES cycles. Every prediction used people from other cycles for imputation and fitting. We assessed **addition** of log₂ urinary genistein to risk factors including urine creatinine and log₂ daidzein. Estimates below are weighted. The 95% intervals use the survey design.

| Outcome | People | Difference per doubling, 95% interval | Linear model change in MSE | Extra Trees change in MSE |
| --- | ---: | ---: | ---: | ---: |
| Femoral-neck density, g/cm² | 748 | −0.0050 (−0.0121 to +0.0021) | +0.46% | +0.06% |
| FEV1, mL | 759 | −13 (−56 to +30) | +1.02% | +1.40% |

Positive error changes here indicate worse prediction. [Machine-readable scores](prediction.csv) use the opposite convention, with gains positive. The two cohorts share 142 people. Neither endpoint met any component of the [decision rule](decision.csv). The full-training tree model improved at the neck in one of three cycles, the linear model in a different cycle. Neither improved lung prediction in either cycle. The [half and three-quarter training comparisons](prediction.csv) showed no consistent advantage.

* In women aged 55 and over with menopause or hysterectomy history the neck coefficient was negative in each cycle. Excluding hormone users and current bone drugs left 382 women and a similarly uncertain estimate. Ovarian status, lifetime exposures and treatment duration are incompletely captured.
* In ever-smokers aged 40–79 the coefficients were +9 and −38 mL by cycle. Among 214 with a pre-bronchodilator ratio below 0.70 the estimate was −45 mL (−116 to +26). This subgroup cannot establish persistent obstruction. Smoking history remains a potential confounder.
* Omitting daidzein gave a superficially favorable +16 mL estimate (1.5 to 31). The two log biomarkers correlate at 0.88 in the lung cohort and 0.87 in the bone cohort. The adjusted estimates of a specific effect are imprecise. Neither creatinine ratios nor the [secondary outcomes and smoking strata](associations.csv) resolve this problem. A single sample cannot separate food intake from treatment. Cross-sectional differences cannot identify treatment effects or rates of decline.

## Replay

Use [the pinned stack](../requirements.txt). From this directory, point `NH` to a local cache. Missing public XPT files download on first use and must match the [additional](modules.json) and [shared](../bone_exposure/modules.json) hashes. CDC documents the [biomarker subsample](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/PHYTO_E.htm), [femur](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/DXXFEM_E.htm) and [spirometry](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/SPX_E.htm). See [participant flow](attrition.csv), [exposure distributions](description.csv) and [overlap](samples.csv).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest test_survey
python -B cohort.py "$NH"
python -B analysis.py "$NH"
```

The survey module uses the cycle-specific laboratory weights (B in 2005–08 and A in 2009–10). The variance calculation keeps empty contributions from represented sampling units outside the outcome subgroup. It treats imputed covariates as fixed. The reader normalizes a SAS zero representation and checks detection counts against the public codebooks. Only aggregates are included. `--write` is for rebuilding the checked files from a complete verified cache.
