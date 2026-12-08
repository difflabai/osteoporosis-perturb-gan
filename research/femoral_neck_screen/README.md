# How many early DXA appointments would find most women with low femoral-neck density?

**An age-and-weight cutoff chosen in one US survey reached 51 of 62 measured low-density cases in another.** It would offer early scans to 329 of 609 women (54%) in the independent sample. A tighter budget of 152 early scans reached about 34 of the 62 using age and weight, 34 using logistic regression and 28 using ParticleGAN trained directly on bone density. The cutoff gives a workload estimate for a prospective comparison. Eleven confirmed cases were outside it, and 116 women lacked valid scans. [Frozen protocol](PROTOCOL.md) · [Predictions and cutoff committed before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/commit/e42c5c9)

![Cases reached with a fixed scan budget and the performance of a fixed screening cutoff](scan_yield.png)

## A cutoff that transferred across survey cycles

We used publicly released NHANES data for examined women aged 60 and older with measured weight and BMI. Participants reported no prior osteoporosis diagnosis or hip, wrist or spine fracture. A yes/no answer to the lifetime oral prednisone/cortisone question was required. The primary target was valid Hologic femoral-neck density ≤0.577 g/cm². Age was top-coded at 80. These are unweighted within-sample comparisons of appointment workload. They cover one measurement site and provide no direct observation of treatment benefit. [2017–18 scan data](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DXXFEM_J.htm) · [2013–14 scan data](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DXXFEM_H.htm) · [Reference threshold](https://www.sciencedirect.com/science/article/pii/S875632820700823X)

The Osteoporosis Self-Assessment Tool (OST) uses 0.2 × (weight in kilograms minus age in years), truncated toward zero. We learned the most restrictive integer cutoff that reached at least 80% of measured cases in the development cycle, including every tie. This selected OST ≤0. Testing the same cutoff in the independent, earlier cycle produced the following counts. [Original OST derivation](https://pubmed.ncbi.nlm.nih.gov/11580084/) · [Frozen development cutoff](development_cutoff.csv) · [Independent validation](cutoff_validation.csv)

| Survey | Women offered early scans | Valid scans in full sample | Low-density cases reached | Confirmed cases outside cutoff | Missing scans among women selected |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2017–18, development | 284/604 (47.0%) | 462/604 | 49/59 (83.1%) | 10 | 60 |
| 2013–14, independent | 329/609 (54.0%) | 493/609 | 51/62 (82.3%) | 11 | 52 |

In the independent cycle, another 64 scans were unavailable outside the cutoff. If missing results can take either value, coverage of all low-density cases ranges from 40.5% to 90.4%. Among the 512 women aged 60–79, the same cutoff reached 33/44 measured cases (75%) in 242 slots. At the lower density threshold of 0.558 g/cm², it reached 37/42 cases across all ages. These observations support comparing OST prospectively when ordering appointments while preserving access outside the early group. [Age, threshold and missing-scan sensitivity](cutoff_validation.csv)

## Did direct inference help?

The [preceding fracture model](../first_fracture_review/README.md) assigned zero estimated fracture probability to every participant. Here 462 development participants with valid scans supplied continuous measured density for training. ParticleGAN learned a range of densities, including values below the clinical threshold. For each target we conditioned on age, weight, BMI and steroid history; 128 of 4,096 draws nearest in standardized predictor space determined its probability and mean density. No independent-cycle participant entered fitting. [Training and inference](predict_bmd.py) · [Frozen individual predictions](forecasts.csv)

| Priority for the first 152 of 609 scans | Measured cases reached / 62 |
| --- | ---: |
| Age and weight (OST) | 34.4 |
| Ridge logistic regression for low density | 34.0 |
| Ridge regression for continuous density | 33.0 |
| ParticleGAN probability of low density | 28.0 |
| ParticleGAN predicted mean density | 28.0 |
| Older age | 25.3 |
| Lower BMI | 25.0 |
| Uniform allocation | 15.5 |

These are expected counts when patients tie at the last slot. The primary ParticleGAN score reached 6.4 fewer cases than OST (paired participant bootstrap 95% interval, 0.6–11.9 fewer), conditional on these fitted models and recorded outcomes. The advancement rule required five **additional** cases over the strongest comparator. Mean absolute density error on valid scans was 0.089 g/cm² for ParticleGAN, 0.086 for ridge regression and 0.097 for the development mean. Logistic regression had the lowest of the tested Brier scores (0.101 versus 0.108 for ParticleGAN). [Paired differences](paired.csv) · [All budgets and methods](validation.csv) · [Continuous and probability errors](accuracy.csv)

Four fits used the current PyPI wheel, ParticleGAN 0.16.2, with the identical ALZ Unified v17 specification, two variants and two seeds. The two seeds generated 414 and 623 low-density observations among 4,096 final draws per fit. The primary ranking reached 33.6, 32.4 and 28.0 measured cases at 750, 1,500 and 3,000 updates. The final checkpoint was frozen as primary. Fresh latent draws from the restored final models reached about 29.4 cases. These draws describe the model and add no people. [Checkpoint diagnostics](draw_diagnostics.csv) · [Fresh model inference](fresh_inference.csv) · [ALZ specification](../replication_priorities/inputs/formulation.json)

The clinical relevance comes from separate randomized evidence. FIT observed fewer clinical fractures with alendronate among women with measured femoral-neck osteoporosis and no baseline vertebral fracture (relative hazard 0.64, 95% CI 0.50–0.82). SCOOP’s FRAX-based screening pathway reduced hip fractures as a secondary outcome, with an inconclusive primary result for all osteoporosis-related fractures. Neither trial tested this OST allocation, and this survey comparison does not show how many fractures its early appointments would prevent. [FIT](https://pubmed.ncbi.nlm.nih.gov/9875874/) · [SCOOP](https://pubmed.ncbi.nlm.nih.gov/29254858/)

## Reproduce

Use the project Python environment. The XPT files are checked against their archived hashes. Without `--write`, the analysis scripts compare regenerated files against the archive. Training checks the published PyPI wheel, final weights and draws at all three checkpoints.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache=/tmp/osteo-primary-fracture-v17
python -B fit_bmd.py "$cache" --jobs 4
python -B predict_bmd.py "$cache"
python -B infer.py "$cache"
python -B evaluate.py "$cache"
```
