# Reproduce the tissue comparison

[Plan saved before joining the profiles](https://github.com/difflabai/osteoporosis-perturb-gan/commit/490a1e669feda9d2ae067e1124efa3412744c1ea) · [Input checksums](basis.json) · [Treatment and comparator counts](design.csv) · [All directions](results.csv)

Run from this directory with Python 3.11, NumPy 1.26.4, pandas 1.5.3 and openpyxl. The first commands check the archived results without source samples. The full replay checks the inputs before scoring. DATA and WELLS are paths outside version control.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
sha256sum --quiet -c SHA256SUMS
python -B tissue.py --check
python -B -m unittest test_tissue
python -B ../../build.py --check
```

## Retrieve and score

Use the [same public studies and checksums](../biopsy/sources.csv) as the [earlier comparison](../biopsy/REPLAY.md). The centroid of the expression difference here is scored over measured genes in common. The earlier study instead compared individual patients on a broader panel. The full transcriptome is used to normalize each library before averaging duplicate symbols. For the secondary normalization we change the library size before averaging again.

The two eight-gene panels are from the [earlier prespecified checks](../biopsy/reference.py). We average the log values in each person before counting the fraction of treated and reference pairings where the treated value is strictly lower. Those comparisons share participants. We only count markers in the denosumab experiment. SPP1 also occurs in the formation panel. We show its influence rather than deleting it by default. The [different symbol handling required for estradiol](../biopsy/ESTRADIOL.md) remains separate.

The linked parent check [finds no corresponding series](links.csv) in this project's THP1 screen, so no expression matrix from the drug screens is needed.

Set WELLS to the same path as DATA for the coverage check.

```sh
set -e
python -B ../biopsy/datasets_geo.py "$DATA" --download
python -B tissue.py --data "$DATA" --check
python -B plate_transfer.py "$WELLS" --check
```

## Interpretation

* The [original screen](../repurpose/PROTOCOL.md) supplied the fixed measured and separate ParticleGAN directions. This comparison uses saved directions and fits no new model. The drug minus reference contrast is centered across shared genes. A positive score is its negative cosine with the disease or maturation direction. The original drug screen threshold is not calibrated to these samples.
* For each contrast we remove the gene making the largest absolute contribution to the centered numerator, then recenter the remaining genes. Each omission of a person or culture recomputes the mean change without that unit. Leave-one-out ranges do not supply a population interval.
* For studies of independent people, resample whole people 5,000 times and use 10,000 permutations of treatment labels, all with seed 20261217. Preserve pairs in crossover data and change the signs of complete paired differences under the null. Keep secondary checks descriptive. The interval on the cosine describes alignment. The permutation test is on the projection, which preserves the size of the change.
* The [recorded primary decision](decision.json) refers to the original score only. The common plan compares both directions, requires the primary measured projection to pass the permutation threshold and checks both signs under omission. Culture data cannot clear a human comparison. The practical aim is to prevent fractures and preserve mobility with tolerable harms.
