# Reproduce the country comparisons

Use the [pinned research environment](../requirements.txt), scikit-learn 1.4.2 and Python 3.11. From this directory set `BPCACHE` to a private directory outside the repository. Do not commit that directory. The code verifies all four original file hashes, plus the [prior osteoclast fits](../current_v17/FULL_RNA.md). Use the July file for modeling. The older version is read for sample counts.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
curl -fsSL 'https://zenodo.org/api/records/2637695/files/2019-04%20DB_Osteo_BY-LT%20LSI.txt/content' -o "$BPCACHE/BPdata.txt"
curl -fsSL 'https://zenodo.org/api/records/3354118/files/2019-07%20DB_Osteo_BY-LT%20LSI.txt/content' -o "$BPCACHE/BPpaper.txt"
curl -fsSL 'https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0221511&type=manuscript' -o "$BPCACHE/article.xml"
curl -fsSL 'https://pmc-oa-opendata.s3.amazonaws.com/PMC11172034.1/PMC11172034.1.txt' -o "$BPCACHE/PMC11172034.1.txt"
python -B source.py "$BPCACHE"
python -B inference.py "$BPCACHE"
python -B evaluate.py "$BPCACHE"
python -B stability.py "$BPCACHE"
python -B neck.py "$BPCACHE"
python -B external.py "$BPCACHE"
python -B plot.py
python -B -m unittest test_transfer
```

[Code and checksums](source.py) · [Training](predict.py) · [Coefficients](coefficients.csv) · [Local prediction digest](digests.csv). The local file contains one record per held prediction, with the source table row index for verification. The public tables contain aggregate estimates, training scales and linear weights. The forest importance column is descriptive. Use the pinned seed, version and replay to recover that baseline.

## Details for independent validation

For each external row the destination is the held-out country. The corresponding model trained on the other country. For a new test use the two saved fits separately. The six-variant model is `method=genes`, `design=external`, `target=GROUP`. The primary classifier is `clinical_genes`. Apply the training median to missing observations and compute (value − training mean) / training SD × prior × coefficient. Sum across features, add the intercept, then apply the inverse logit. The units and allele orientation must match. The estimated event is lumbar loss among selected outcomes.

* The additive encodings in SOST, PTH, FGF2, FDPS, GGPS1 and LRP5 count T, T, G, G, C and T respectively, using the article's allele strand. The clinical predictors are age, age at menopause, height, weight, BMI and baseline lumbar density. The femoral models use paired femoral density instead of the lumbar feature. The baseline-omission sensitivity for that endpoint drops the corresponding femoral predictor.
* All scales and imputation were fitted within each training split. We verified that reversing the GGPS1 coding consistently leaves the additive predictions unchanged. The two published dichotomizations [do differ](CODING.md). In the bootstrap we keep copies of the same woman in one inner fold. When the optimizer reports a line-search failure we solve the same penalized logistic objective by Newton's method. No primary fit required this fallback.
* The [prevalence comparison](mixture.csv) assumes that case and control score distributions remain unchanged while the fraction of cases changes. The oracle results use the true mixture to shift the log odds. The [missingness bounds](neck.py) use all possible numbers of losses among the missing observations. For a fixed number the smallest and largest sums of ranks give the exact extremes. These diagnostics followed the primary analysis.

The reanalysis adapts [Marozik et al., 2019](https://doi.org/10.1371/journal.pone.0221511), including their [first](https://doi.org/10.5281/zenodo.2637695) and [second](https://doi.org/10.5281/zenodo.3354118) data releases, and [Guaraná et al., 2024](https://doi.org/10.3390/ijms25115623). Sources use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We recomputed the counts, fitted new statistical models, evaluated transport across countries and redrew aggregate comparisons.
