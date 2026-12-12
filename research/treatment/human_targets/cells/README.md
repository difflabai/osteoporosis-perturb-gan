# SPP1 tracks maturation. Can it identify high erosion?

**No useful prediction in these eight donors.** The rise in SPP1 RNA appeared in every held group and in a second culture series. Projecting five genes onto the separate ParticleGAN 0.18.0 maturation direction doubled the squared error of predicting day-nine bone erosion relative to using the training average. SPP1 alone did almost exactly as poorly. A high score should not be used to pick an antiresorptive treatment.

## Where the signal changes

The [two-release analysis](../VINTAGES.md) retained SPP1, NCAM1, TNFSF11, DKK1 and CYP19A1. We fixed the [reanalysis](PROTOCOL.md) knowing the earlier outcomes. In [GSE246769](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246769), the held day-nine minus day-zero SPP1 difference was +5.22, +5.40 and +5.14 in log1p counts per 10,000. Five donors contributed day-zero profiles and eight contributed day-nine profiles. The held averages therefore compare partly different groups.

In [GSE225974](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225974), OC-like samples averaged 3.31 units above peripheral blood mononuclear samples (eight samples per group). We treated the sample groups as unpaired. The direct mean, empirical reconstruction and separate model each got three of five directions right in this comparison, including SPP1. DKK1 was zero in both groups. This second comparison contains no erosion endpoint. [All internal estimates](internal.csv) · [All external estimates](external.csv)

## Predicting a functional observation

The [source measurements](https://osf.io/download/xcz7v/) are the same as the [earlier study of eight donors](../../ffar4/README.md). Each entry projects a mature day-nine measurement onto a training-only direction, uses training-only labels for calibration, or uses the simpler features directly. The outcome is percent area eroded. Smaller errors are better.

| Held prediction | Root mean squared error in percentage points | Squared error | Improvement over mean |
| --- | ---: | ---: | ---: |
| Training average | 2.70 | 7.30 | — |
| TRAcP activity | 2.86 | 8.18 | −12% |
| Average of CTSK and ACP5 | 3.56 | 12.65 | −73% |
| Five RNA measurements | 3.74 | 13.98 | −92% |
| Five genes, direct maturation direction | 3.83 | 14.65 | −101% |
| Five genes, separate ParticleGAN | 3.83 | 14.65 | −101% |
| SPP1 alone | 3.84 | 14.71 | −102% |

The primary rank correlation was −0.55. Of eight single-donor exclusions, one gave lower squared error than the mean. The one-sided permutation P for improvement was 0.884 before correction and 1 after accounting for all 20 nonbaseline predictions. Overlap between training sets means the correlation of pooled predictions is descriptive. [Every method and omission range](erosion.csv) · [Decision](decision.csv)

**A warning from two training labels.** In [the learning curves](learning.csv), the primary fit reached an error of 94 percentage points with only two training labels. We checked why after seeing the result. Some near-identical training scores gave extreme extrapolation, with an absolute label weight of 196. Across these subsets there were nine predictions below zero and two above 100. Restricting predictions to the observed range of the training labels as a diagnostic reduced error to 3.41, still above 3.09 for the mean. Six-label subsets cover just two held donors. The decision uses all original training labels and the original unconstrained predictor.

## Replay

Use the [pinned environment](../../requirements.txt) and the [original GEO and OSF inputs](../../ffar4/README.md#replay). Use the same folder for OSF as the earlier analysis. The commands check saved weights, gene ordering, donor splits, RNA, the 40,320 label permutations, the learning curves and the earlier baselines.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B erosion.py "$BONE_DATA" "$OSF"
python -B -m unittest test_erosion
```
