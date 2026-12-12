# Two separate questions for the original study teams

These are unsent drafts. The calculations address labels, denominators and the interpretation of a reported test. They do not imply problems with study conduct.

## For the authors of Marozik et al.

**Subject — Which rs10925503 grouping should readers use?**

I am reproducing the response analysis in [your article](https://doi.org/10.1371/journal.pone.0221511) using [the July release](https://doi.org/10.5281/zenodo.3354118). For GGPS1, the grouping in Results and Table 2 reproduces the reported odds ratio of 2.9. I read a different grouping in the abstract. With lumbar loss as the event, I get the following counts.

| Reading | Genotypes | Loss / gain | Reference | Loss / gain | Crude odds ratio |
| --- | --- | ---: | --- | ---: | ---: |
| Results and Table 2 | C/T or T/T | 24 / 16 | C/C | 55 / 106 | 2.89 |
| Abstract | C/C or C/T | 76 / 120 | T/T | 3 / 2 | 0.42 |

Could you confirm that the first comparison is the intended one for rs10925503? It would help other teams reuse the results accurately. For FDPS I also reproduce the G/G versus T/T odds ratio of 29.25, although a few of the displayed percentages differ from mine. Are the percentages based on the same release?

[Counts and exact intervals](coding.csv) · [Table 2 comparison](table2.csv) · [Code](source.py)

## For the authors of Guaraná et al.

**Subject — Denominators and response groups in Table 5**

I am checking whether the single FDPS variant can rank response to alendronate across studies. In [your paper](https://doi.org/10.3390/ijms25115623), I read the Table 5 columns as 18 responders and 39 nonresponders with genotypes. The five CC observations all appear in the latter column. The caption appears to reverse those group sizes. Table 4 lists 20 and 40, respectively, while the Methods give 40 and 20.

Could you confirm the order, why 57 people contribute genotypes and which comparison produced the recessive result? A likelihood-ratio test on the printed counts gives 0.045, while a two-sided Fisher test gives 0.168. Knowing the denominators and test would help us interpret this sparse table.

[Counts](brazil.csv) · [Sensitivity to the two readings](external.csv) · [Tests](recessive.csv) · [Code](external.py)
