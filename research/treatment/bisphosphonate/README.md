# A shared untreated group made two bone responses look more alike

**Do not use the RNA rank to pick medicines for resorption studies.** For two known bisphosphonates we predicted the drug response at 100 nM and compared it with human osteoclast arrays at that concentration. Alendronate ranked second and risedronate seventh among 14 choices. Neither beat a prediction of no expression change on squared error. The formation of mature osteoclasts and their resorption of bone are separate questions.

We [set the decision rule](PROTOCOL.md) and [published 14 response vectors](https://github.com/difflabai/osteoporosis-perturb-gan/commit/1a59bdf60396afdb0096ad8e62c93fb210020665) before reading the treated [GSE63009 arrays](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE63009). The study combined cells from three blood donors. Nine arrays cover two drugs and vehicle. Exposure during differentiation for eight days differs from the mature-cell prompts. Across 54,675 probes, 42,904 had an unambiguous symbol, giving 20,848 genes. All 15,748 shared genes enter the comparisons. [Sample metadata](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM1537951) · [Original work](https://pubmed.ncbi.nlm.nih.gov/25453081/)

| Measurement | Alendronate | Risedronate |
| --- | ---: | ---: |
| Same drug, predicted vs measured cosine | 0.00493 | 0.00015 |
| Same drug, squared error relative to no change | 1.0005 | 1.0014 |
| First by cosine | Saracatinib | Raloxifene |
| Same-drug rank in full panel | 2/14 | 7/14 |
| Rank after dropping one array | 1–7 | 1–13 |
| Beat the other measured drug across omissions | 9/9 | 2/9 |
| Nitrogen-containing bisphosphonates in top five | 2 | 2 |
| Rank by chemical similarity to opposite drug, excluding anchor | 3/13 | 4/13 |

The first-place scores were only 0.0070 and 0.0091. This does not nominate either drug as a substitute. All 84 active sequences reached the 320-token limit and mentioned a median of 152 distinct recognized genes. Exact identity was recovered in 39/84 comparisons, including 3/6 for alendronate and 6/6 for risedronate. Risedronate’s model output pointed against all five maturation references. The measured response had the opposite sign on all five, including both human contrasts, the original 24 networks, the empirical training direction and the refitted Unified v17. Alendronate disagreed in sign on two of five. Effect directions were small. [Scores](comparisons.csv) · [Omissions](omissions.csv) · [Maturation](maturation.csv) · [Model projections](projections.csv) · [Identity](retrieval.csv)

## How much did the shared vehicle matter?

The apparent similarity between the two observed drug responses was 0.462. Both differences subtracted the same three untreated arrays. Noise in that common average enters both comparisons with the same sign.

In an **exploratory check after scoring**, we kept the treated groups unchanged and assigned one untreated array to one drug and the other two to the second drug, including every ordering. The six resulting similarities were −0.370 to −0.088, with median −0.192. Even two measurements of the same drug gave positive similarity in just 4/18 comparisons using distinct treated and distinct control arrays for each drug. [Sensitivity analysis](control_sensitivity.csv)

The six allocations overlap heavily, and the smaller untreated groups have more noise. These results cannot establish that the drugs have opposite actions. They show that a large apparent agreement depended on using the same untreated samples. A fresh comparison needs independent donor groups, adequate vehicle replicates, direct resorbed area, simultaneous viability and a check on bone formation. Neither the array data nor synthetic cells establish effects on fractures or mobility.

## Replay

Use the [parent environment](../requirements.txt), [series matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE63nnn/GSE63009/matrix/GSE63009_series_matrix.txt.gz) and [GPL570 annotation](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz). The code verifies hashes. Run from this directory with the pinned Google checkpoint files available.

```sh
python -B predictions.py
python -B evaluate.py GSE63009_series_matrix.txt.gz GPL570.annot.gz
python -B controls.py GSE63009_series_matrix.txt.gz GPL570.annot.gz
```

The model predictions are mean blank-adjusted residuals in natural-log units. Divide by ln(2) before comparing with the log2 arrays. The scaling is fixed, and cross-platform amplitude differences remain a limitation. For GPU regeneration run `python -B ../generate.py --device cuda:0 "$PWD"` with a separate empty draws directory. The [saved batches](draws/) support exact checks.
