# How much fracture prevention with alendronate transfers across baseline fracture risk?

The Fracture Intervention Trial separately randomized postmenopausal women with low femoral neck bone density according to whether they already had a vertebral fracture. Both cohorts started oral alendronate at 5 mg daily and increased to 10 mg daily after two years, with a matched placebo. The cohorts involved different participants, follow-up durations and baseline fracture risk. [Prior-fracture trial](https://pubmed.ncbi.nlm.nih.gov/8950879/) · [Trial without prior vertebral fracture](https://pubmed.ncbi.nlm.nih.gov/9875874/)

Among women with a baseline vertebral fracture and follow-up films, 78/981 on alendronate and 145/965 on placebo had a new radiographic vertebral fracture over approximately three years. That is **7.1 fewer people per 100** (unadjusted 95% CI 4.3 to 9.9 fewer). In the cohort without a baseline vertebral fracture, 43/2,057 versus 78/2,077 had a new deformity over an average of 4.2 years, **1.7 fewer per 100** (0.6 to 2.7 fewer). The respective risk ratios were 0.53 and 0.56. Using the same absolute benefit for both populations would substantially overstate prevention in the lower-risk cohort. [Black et al., Figure 1 and Table 2](https://doi.org/10.1016/S0140-6736(96)07088-2) · [Cummings et al., Figure 1 and Table 2](https://doi.org/10.1001/jama.280.24.2077)

Repeat fractures account for much of the difference in burden. The higher-risk cohort had **86 versus 240 new radiographic fractures**, a difference of 16.1 fractures per 100 women with films. Of these, 9.0 per 100 were additional fractures beyond the first. Five alendronate and 47 placebo recipients had two or more. In the lower-risk cohort, 47 versus 89 new fractures translated to 2.0 fewer per 100 women with films, including 0.34 beyond the first. Four versus ten had two or more. Each person counts once in the model. These burden estimates describe radiographs and are unadjusted for follow-up time. Aggregate counts do not supply patient-level variances for the total number of fractures. [Published inputs](fractures.csv) · [Fracture burden and binary contrasts](details.json)

Clinically recognized fractures occurred in 139/1,022 versus 183/1,005 women in the higher-risk cohort and 272/2,214 versus 312/2,218 in the lower-risk cohort. Published hazard ratios were 0.72 (95% CI 0.58–0.90) and 0.86 (0.73–1.01), respectively. Within the cohort without a prior vertebral fracture, the investigators found stronger clinical-fracture protection in women with femoral neck osteoporosis (hazard ratio 0.64, 0.50–0.82), with a treatment-by-BMD interaction of p = 0.01. The trials reported similar overall upper gastrointestinal adverse-event experience between allocated groups. A prior vertebral fracture and femoral neck BMD materially change the absolute benefit discussed with patients. These prevention outcomes do not measure healing of an existing fracture. [Prior-fracture trial](https://pubmed.ncbi.nlm.nih.gov/8950879/) · [Clinical outcomes by BMD](https://doi.org/10.1001/jama.280.24.2077)

The higher-risk cohort lacked follow-up films for 41/1,022 treated and 40/1,005 placebo recipients. The lower-risk counts were 157/2,214 and 141/2,218. Allowing all excluded outcomes to vary gives sample risk differences of −10.8 to −2.8 points in the higher-risk cohort and −7.9 to +5.5 in the lower-risk cohort. These broad bounds include people who died before follow-up and make no assumptions about their trajectory. [Clinical estimates and sampling intervals](effects.json)

## Can one cohort predict the treated rate in the other?

Each training fit used only one treatment arm of one cohort. Two binary coordinates record inclusion in the endpoint analysis and the reported event. We froze the source odds ratio and applied it to the other cohort’s placebo odds. That conditional forecast requires a local placebo event rate. We then restored the target treated count and repeated the test in reverse. The two directions reuse the same cohorts. [Design and advancement rule](PROTOCOL.md) · [ALZ Unified v17 settings](../patient_outcomes/formulation.json)

The two targets are FIT with baseline vertebral fracture (0) and FIT without baseline vertebral fracture (1). The observed treated rates were 7.95% and 2.09%. The absolute error is measured in percentage points. Each empirical treatment-effect reference and each model uses the same small-sample correction to its source rates.

| Forecast | Target 0 rate (%) | Target 1 rate (%) | Target 0 error (pp) | Target 1 error (pp) |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN primary odds ratio | 15.05 | 0.39 | 7.10 | 1.70 |
| ParticleGAN challenger odds ratio | 15.05 | 0.39 | 7.10 | 1.70 |
| Observed source odds ratio | 8.86 | 1.88 | 0.91 | 0.21 |
| Observed source risk ratio | 8.41 | 1.99 | 0.46 | 0.10 |
| Observed source risk difference | 13.36 | 0.00 | 5.41 | 2.09 |
| Source active-arm rate | 2.11 | 7.99 | 5.84 | 5.90 |
| Target placebo rate | 15.03 | 3.76 | 7.07 | 1.66 |

Neither variant beat every simple method on both measures in both directions. The lowest absolute errors came from observed source risk ratio for target 0 and observed source risk ratio for target 1. The binomial log loss also uses the observed target active outcomes. It evaluates the same binary prediction and supplies no independent replication. [Both scores in each direction](scores.csv) · [Advancement decision](decision.json)

Sixteen arm-specific fits used both ParticleGAN 0.16.2 transport settings and seeds 22 and 251. We counted 0 of 65,536 generated pairs with the event coded outside the analysis set. The transfer calculation conditions on generated inclusion. The mean in-training absolute error for the documented joint event rate at 300, 1,000 and 3,000 updates was 3.1, 3.2 and 4.3 percentage points, respectively. In FIT with baseline vertebral fracture, the smoothed observed active-minus-placebo difference was −7.1 percentage points. The primary fitted difference was −9.6. The observed active-arm fracture rate was 8.0% after smoothing, while the network estimated 1.2%. The external comparisons above determine the model decision. [Checkpoint receipts and learning curves](fits) · [Source cohort 0 draws](draws0.csv) · [Source cohort 1 draws](draws1.csv)

At each fixed seed, changing the transport settings produced identical saved generator, critic and prior tensors in all eight comparisons in this study. Changing the seed changed tensors in each of the four cohort–arm fits. The two settings therefore give one distinct forecast per seed here. Across the 43 registered fit groups at the time of this audit, 52 of 86 same-seed comparisons were identical. [Checkpoint comparison](variant_audit.csv) · [Audited fit groups](variant_groups.txt)

## Reproduce

Use the Python 3.11 environment from the [arm-specific study](../arm_specific_response/README.md). The verifier checks the current PyPI release, published wheel, installed sources, training records and saved tensors. Run from the repository root.

```sh
python -B research/verify_formulation.py --check-pypi
for cohort in 0 1; do python -B research/clinical_response_replication/replicate.py prepare "$cohort"; done
for cohort in 0 1; do
  python -B research/clinical_response_replication/replicate.py freeze "$cohort"
  python -B research/clinical_response_replication/transfer.py predict "$cohort"
done
python -B research/clinical_response_replication/transfer.py score
python -B research/clinical_response_replication/outcomes.py
python -B research/clinical_response_replication/details.py
python -B research/clinical_response_replication/variant_audit.py
```

To repeat an individual fit, for example, run `python -B research/clinical_response_replication/replicate.py fit 0 comparator primary 22` in a separate checkout. The frozen prediction for target 1 uses cohort 0 weights and the target comparator table. The active target input is needed only for scoring.
