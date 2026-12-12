# A blood signature that looked promising until we checked the samples

**Keep this as a validation test. Do not use it to decide who should receive a bisphosphonate.** We asked whether a fixed ParticleGAN score from human osteoclast maturation distinguished the reported response groups in [an independent blood study](https://doi.org/10.1073/pnas.2316871121). It ranked 31 of 35 success–failure pairs correctly. Simple sample measurements ranked all 35. After matching cell quality, the model averaged 55% correct and never reached 80% in 50 draws. We have drafted a [question for the investigators](share.md).

![ParticleGAN and the quality model both approach chance on cells in the quality ranges shared by all donors.](depth.png)

## The people and the outcome

The samples came from 17 women aged 60 or older. Five comparison women with degenerative joint changes supplied a reference. Blood from five women classified as successes and seven classified as failures supplied the 35 **overlapping** pairs. All 12 had already received treatment. The comparison cannot predict a future response from a pretreatment measurement.

The [appendix](https://pmc.ncbi.nlm.nih.gov/articles/PMC10895260/) considers three years of intravenous or five years of oral treatment and a final T-score of −2.5 or lower at either site. Four of the seven women in the failure group had a higher T-score at one or both sites than at baseline. The size and clinical importance of a numerical increase are separate questions. Two of five successes lacked a paired spine measurement. Mean age was 64.2 versus 72.1 years and mean starting femur T-score was −2.04 versus −3.09, success versus failure. Younger age alone gave 81.4% pair accuracy and higher starting femur score gave 80%. These are descriptive comparisons. We did not link the [clinical rows](severity.csv) to the RNA files or attempt a joint adjustment. [Clinical rankings](clinical_ranks.csv)

## Which models carried across?

The [analysis plan](PROTOCOL.md) preceded numerical expression analysis. We knew the source study, group sizes and labels. We [restricted the inputs to shared columns](HEADERS.md) after seeing the header structure. Each fixed predictor scored each treated donor against the mean profile of the five comparison donors. Neither their profiles nor the treated profiles were used to train the external references.

| Predictor | Shared genes | Correct of 35 | One-sided P | Holm over 3 |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN 0.18.0, Unified v17, direction opposite maturation | 313 | 31 | 0.0152 | 0.0455 |
| Measured alendronate and risedronate, 100 nM | 13,073 | 12 | 0.828 | 1 |
| Google CellGemma for the same two exposures | 13,073 | 7 | 0.963 | 1 |

These are three different references. The first describes a cell transition. The [drug profiles](../bisphosphonate/README.md) describe two specific responses. Neither drug can be assigned to an individual from these data. A low score also cannot show that a drug caused harm. The probabilities use all 792 allocations with five successes. Exchangeability is questionable given the sample and clinical differences. [Criteria](decision.csv) · [All projections](transfer.csv)

* Omitting any one treated donor left v17 at 85.7% or higher. Omitting a reference left it at 88.6%. The upper fifth by monocyte marker enrichment yielded 65.7%. Across the individual v17 folds and seeds, the full-profile result ranged from 42.9% to 82.9%. The direct maturation mean gave 25.7% and [separate generators](../current_v17/SEPARATE.md) gave 20%.
* Ridge classifiers trained on the 12 women, holding out one success and one failure together, gave **33/35 with five sample measures** and 32/35 with RNA. The measures include a cell-composition score. Median count and detected feature number alone each ordered 35/35 in the full sample, including when calculated on common columns. Neither classifier is externally validated. [Curves and permutation tests](classifiers.csv) · [Individual measures](quality_scores.csv)
* No primary predictor beat the sample-measure model. This disqualified the result before the subsequent [depth](DEPTH.md) and [sample size](SIZE.md) checks. In 1,114 of 10,000 permutations, reassigning the v17 weights across the same genes matched or exceeded 31/35. This [specificity check](permuted.csv) preserves the distribution of weights. It tests a different question from shuffling the group labels.

## Why cell selection matters

The file width alone identified the clinical group in every leave-one-donor-out comparison. There were 21,815 symbols in every failure file, 22,354 in every success file and 23,921 in every comparison file. The same sets recur within group. We used the 19,316 symbols present in every header for all projections. Genes present in a header can still have zero observations. The union of 26,367 symbols includes 25,193 with measurements above zero, exactly the reported number. This is compatible with group-specific exports. The study describes one sequencing run. The format alone establishes neither a batch effect nor a problem in the published analysis. [Headers](headers.csv) · [Features with measured counts](features.csv)

We recovered 29,987 cells. Inclusive thresholds kept 22,753 and strict thresholds reproduced all three published group totals, **22,732** altogether. Twenty values fell exactly at the mitochondrial fraction threshold and one at the gene limit. Both rules gave 31/35 for v17. In the strict subset the median was 877 detected columns and 1,967 counts per cell. We could not reproduce the reported median of 1,903 genes using either rule. [Counts](quality.csv) · [Boundary](boundary.csv) · [Medians](medians.csv)

In 50 paired draws of 200 cells per person, the average v17 ordering fell from 79.4% to 73.6% when we equalized counts at 500 per cell. To match several quality measures, we could keep just 60 cells per person from 28 shared ranges of counts, number of genes and mitochondrial fraction. We retained 1,020 cells, about 4.5% of those accepted. Taking 60 random cells from the full pool gave 75.3%. Taking 60 only from shared ranges gave 52.2%. Matching the number per range gave 55.0% for v17, 51.4% for the quality model, 49.1% for the measured drug pair and 59.5% for CellGemma. The last comparison was exploratory. [All resampling distributions](stability.csv) · [Design](depth_design.csv)

**Interpretation.** The ordering depends strongly on which cells are included. Cell composition and sample processing can both affect detection. Matching can remove real differences and a shared range is not a matched cell type. These draws measure sensitivity within the original 17 people. They add no patients. A useful clinical test would need blood sampled before therapy, mixed processing across groups, baseline severity, agent and exposure records, a measured change beyond instrument variability, follow-up fractures and tolerability.

## Reproduce the checks

Run in this directory with the [current environment](../current_v17/README.md), pandas, SciPy, Requests, Matplotlib and Poppler. The clinical appendix is separate from the OSF data. The cache script reads the published access link from the article and verifies the individual checksums. Keep all input and donor matrices outside git. Put the [GSE63009 series matrix](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63009) in `$SOURCE` and the [GPL570 annotation](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GPL570) in `$PLATFORM`. Use the compressed file names in [the comparison code](compare.py).

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
BPR="$SOURCE/boneBP"
python -B cache.py "$BPR"
python -B headers.py "$BPR"
python -B counts.py "$BPR"
python -B features.py "$BPR"
python -B severity.py "$SOURCE"
python -B compare.py "$BPR" "$PLATFORM"
python -B depth.py "$BPR"
python -B stress.py "$BPR" "$PLATFORM"
python -B plot.py
python -B -m unittest test_donors test_depth
```

Scripts check the saved aggregate tables by default. Use `--write` for an intentional refresh. The plot checks exact bytes with Matplotlib 3.10.9 and the original fonts.
