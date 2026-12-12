# Does adding predicted osteoclast RNA improve fracture forecasts?

**Keep density and drug class as comparators. Do not use the RNA score to select a therapy.** In the primary test on nine drugs, adding the score increased average error by 11.5%. In a separate check of the original trial reports the score reduced error by 5.6% on three drugs. That result was sensitive to which studies could be scored. It fell short of the prespecified 10% gain against every alternative and the requirement for three new molecules.

![Adding predicted RNA increased error across nine held drugs. In three follow-up trials the difference was small, with almost no difference after excluding clodronate.](compare.png)

[Analysis plan](PROTOCOL.md) · [Molecular checks](model/README.md) · [Archived forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/fea00ae) · [Extraction amendment](ASCERTAINMENT.md) · [Replication question](share.md)

## First test, using the same drugs in both models

The trial-level input is the treatment-minus-comparator change in total hip density at 24 months, in percentage points. We added a molecular score computed from [Google CellGemma](https://huggingface.co/google/cellgemma-e4b) responses and the [ALZ Unified v17 osteoclast contrast](../current_v17/README.md). The score is specific to the drug, held constant across doses and calculated without patient-specific RNA. Hold out the entire active drug when fitting each regression. Use absolute error on log ratios, averaged within drug first. For order checks, do not count duplicate trials as new drugs.

| Endpoint | Trials | Density | With chemistry | With joint ParticleGAN | With separate fits |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vertebral, primary | 12 | 0.1735 | 0.1769 | 0.1934 | 0.1941 |
| All | 13 | 0.0955 | 0.0944 | 0.0984 | 0.0779 |
| Hip | 13 | 0.3093 | 0.3139 | 0.2573 | 0.3274 |
| Nonvertebral | 13 | 0.0763 | 0.0777 | 0.0824 | 0.0806 |

Adding the joint score increased vertebral error by 0.0199 (95% interval +0.0049 to +0.0358 from resampling nine drugs with fixed forecasts). Omitting each seed or each profile in turn gave 0.1900–0.2021, always higher than density alone. The secondary hip signal also needs care. Error fell by 0.0520, with an interval of −0.1386 to +0.0339. Separate fits changed the direction and no follow-up hip ratio was available. The [larger clinical comparison](README.md) uses 11 drugs and gives different errors. [Development](model_evaluation.csv) · [Paired differences](model_paired.csv)

## Why we rechecked the original reports

The [SABRE validation table](https://doi.org/10.1002/jbmr.4433) prints selected significant ratios after screening for power and density change. Only 11 of 40 possible cells had numbers. Among the eight placebo comparisons, four provided a vertebral ratio, one an all-fracture ratio, two a nonvertebral ratio and none a hip ratio. Only clodronate and zoledronate provided vertebral numbers in our molecular set. Their reports use **different measures**. The [mechanical comparison to the printed numbers](transfer.csv) is retained for audit only. A blank or a different estimand cannot provide a clean test of predicted odds.

We committed the [additional extraction rule](https://github.com/difflabai/osteoporosis-perturb-gan/commit/696f8e5) and reused every original forecast unchanged. We sought the odds of at least one new radiographic vertebral fracture. We never inferred patient counts from numbers of fractures. We used a reported odds ratio, otherwise a crude ratio of odds from event counts or, where stated, an approximation from rounded incidence. The endpoints, denominators, follow-up and scan sites are heterogeneous. These trials are public, known in part and overlap our earlier work. This check cannot establish prospective validity.

| Drug | Vertebral odds ratio | Density forecast | With joint RNA | Basis for comparison |
| --- | ---: | ---: | ---: | --- |
| Etidronate | 0.448 | 0.539 | 0.511 | 8/212 vs 17/211 with baseline denominators |
| Clodronate | ~0.479 | 0.530 | 0.516 | 12.7% vs 23.3% |
| Zoledronate | 0.450 | 0.539 | 0.569 | Trial-reported odds ratio |
| Tiludronate | Unresolved | 1.028 | 0.954 | Two dose reports and no pooled count |

The first three estimates are very close. A lower prediction can reduce error without identifying which drug has the greater effect. The joint score moved toward the reported result for etidronate and clodronate and away for zoledronate. Dropping the approximate clodronate point reduces the advantage to 0.00008 log units. This reflects **study inclusion**. Small changes to the denominators had little effect on the difference. An RNA-only comparator using the direct maturation contrast gave error 0.112 on all three, compared with 0.147 for the primary combined model, but did worse than density in development (0.205 vs 0.173). Zoledronate was already represented in development. All its earlier observations were excluded from this prediction.

In the broader clinical analysis seven of eight placebo studies had a usable vertebral estimate. Mean absolute log error was **0.392 for density, 0.373 for the training mean and 0.343 for drug class**. Without fluoride the corresponding errors were 0.345, 0.364 and 0.329. Clodronate, etidronate and zoledronate use different training sets in this larger comparison. The development association between hip density and fracture effects did not reliably transfer to these mixed inputs. [Study details](TRIALS.md) · [Separate drug-level errors](original_errors.csv) · [Sensitivity](original_summary.csv) · [Alternative denominators](denominators.csv)

## Sequences and harms

In the original table the two sequences were romosozumab followed by alendronate vs alendronate throughout, and romosozumab followed by denosumab vs placebo followed by denosumab. The latter density difference was outside our training range. In [the newer analysis](https://doi.org/10.1093/jbmr/zjaf100) ARCH and FRAME recur, alongside ACTIVExtend. On its three reported vertebral odds ratios the density error was 0.423 vs 0.611 for the mean. For the broader clinical fracture endpoint it was 0.103 vs 0.052. The original and updated all-fracture definitions differ. These are separate checks of fixed estimates. Do not pool them or treat an updated analysis as another trial. [Coverage](transfer_coverage.csv) · [Point errors](transfer_errors.csv)

For [high-dose fluoride](https://pubmed.ncbi.nlm.nih.gov/2407957/) the predictor gave a relative effect of **0.76** for nonvertebral fractures. The source validation table reports **3.20** for that comparison. The model missed even the direction. The original publication's 72 vs 24 refers to fractures, not the number of people with fractures. Neither density nor an RNA score can substitute for measured fractures and adverse outcomes.

## Reproduce

After [preparing the trial files](README.md#replay) and [replaying the saved molecular predictions](model/README.md#replay), run these commands here. Use the same single-threaded environment. The clinical and chemical comparisons have to be present first.

```sh
python -B forecast.py "$CLIN" model
python -B followup.py "$CLIN"
python -B original.py
python -B compare.py
python -B -m unittest test_fractures test_followup test_original
```

`original.py` checks the SHA-256 digest of each frozen forecast table and reconstructs the odds estimates from [limited reported aggregates](original.csv). Review [the source ledger](TRIALS.md) for every manual entry. All figures here are new analyses.
