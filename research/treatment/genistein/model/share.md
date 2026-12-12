# Repeatability and measured concentration matching came apart

**Audience** · Researchers evaluating perturbation models. Draft for review. No new clinical claim.

We used [Google CellGemma E4B](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) to predict responses to four measured concentrations of genistein in one cell line. We fixed [the comparison](PROTOCOL.md) and [archived the predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/6b2ddde) before scoring treated arrays.

![The three repeated-run comparisons recovered 10 of 12 labels. The measured profiles recovered 1 of 4.](held.png)

At 24 hours, a run matched the same dose in the other two runs 10 times out of 12. The three seeds reused the same source and are dependent. Using the measured responses as queries, only one of four matched. The true one-to-one assignment ranked ninth of 24. Two of the three ways to split measured replicates into halves did clear the threshold, with a third failing. The assay contains some usable information and substantial variability.

One [public cell-line dataset](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE71717), a cross-assay decoder and frequent truncation limit the scope. This example makes a case for checking measured dose transfer alongside repeatability before using a ranking to choose an exposure. No claims about treatment efficacy or the model's performance in other assays follow.

[Results and limitations](README.md) · [All 16 similarities per comparison](similarities.csv) · [Rebuild the graphic](figure.py)
