# GIP in bone cells and in people

**Keep native GIP as a human turnover comparator. Drop the model search for a small molecule that imitates its four-hour RNA response.** Ask whether the change in resorption survives at the brief, much lower intact hormone exposure measured in people, with formation and viable cells accounted for separately. There is no evidence of fracture prevention from this analysis.

## What merits a follow-up

In [nine postmenopausal women in a randomized crossover](https://pubmed.ncbi.nlm.nih.gov/34153529/), serum CTX, a resorption marker, fell relative to placebo at 45–120 minutes with GIP, at 120–240 minutes with GLP-2 and at 45–240 minutes with both. GIP also transiently increased P1NP, a formation marker. This makes the duration of the joint effect a useful comparator. Two injected hormones and a single co-agonist are distinct interventions.

A [separate randomized crossover in ten men with type 2 diabetes](https://pmc.ncbi.nlm.nih.gov/articles/PMC11180509/) found peak plasma intact GIP of 55 ± 5.8 pmol/L at 30 minutes and a return to baseline after about 150 minutes. At 90 minutes CTX was 66% of baseline after GIP and 91% after placebo. [The osteoclast experiment](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE201100) used 10,000 pmol/L for four hours, about 182 times that peak. This scale comparison cannot equate culture medium with local bone exposure or explain the human effect. The [original cell work](https://doi.org/10.1093/ejendo/lvac004) found lower resorption and more osteoclast apoptosis. Better osteoblast survival did not translate into increased formation in the co-culture.

An informative functional comparison would show lower resorption **per surviving osteoclast** as well as lower total resorption at a measured human-relevant exposure, with preserved formation and no generalized toxicity. If activity requires the high culture concentration, reduce priority for a direct osteoclast explanation. The human turnover response may include indirect effects. Sustained density, fractures and harms need their own clinical evaluation. None of these measurements demonstrates recovery of an existing deficit.

## What we learned by holding out donors

We [specified the comparison](https://github.com/difflabai/osteoporosis-perturb-gan/commit/3138f124291dc6e8919b73298949feccff060d22) before reading the treatment counts. There are eight donor pairs of separate control and exposed day-ten cultures, with 15,003 shared coding genes. Day-nine maturation cultures in [GSE246769](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246769) had different sample, BioSample and SRA IDs and no identical count vectors. Yet all eight control profiles most closely matched the same numbered maturation sample after removing each series mean. Mean cosine was 0.795 for matching labels and −0.109 for different labels. Assume donor overlap for interpretation. Keep the [three omission groups](PROTOCOL.md) intact. [Overlap check](overlap.csv)

| Predict the four-hour change | Error relative to zero | Lower error in donors | Mean cosine | One-sided paired swap tail |
| --- | ---: | ---: | ---: | ---: |
| Training-donor mean | 1.107 | 1/8 | 0.056 | 0.234 |
| Gene-wise shrinkage | 1.019 | 2/8 | 0.073 | 0.211 |
| Kernel ridge on untreated profiles | 1.164 | 2/8 | 0.112 | 0.137 |

The lowest error came from predicting no change. The shared baseline in the ridge input and measured change can create apparent agreement. The same conclusion holds with the authors’ regularized log values, which use all samples for preprocessing and serve only as a sensitivity check. All 256 treatment swaps refit the models. [Held groups](held.csv) · [All training subsets](learning.csv) · [Regularized log check](rlog.csv)

GIP moved against the original 24-model maturation direction in 7/8 donors (mean cosine 0.125). That reference reused maturation donors. A simple mean on the same 483 genes scored 0.125 as well. The current ParticleGAN 0.18.0 Unified v17 direction opposed maturation in 4/8 (0.021), against 5/8 (0.106) for its empirical PC comparator. On all shared genes the training mean opposed maturation in 5/8 (0.074). Restricting the direct mean to the 256 training-selected genes was an additional diagnostic after seeing the results. It gave 6/8 (0.133). We removed the other folds’ zero-padded genes from the two local directions. Including padding gave the same signs and v17 mean 0.018. Treat these as descriptive comparisons across several references. [Directions](maturation.csv)

GIPR was detected in all eight control cultures. CTSK and ACP5 expression fell in six and seven pairs, respectively. None of the 12 available markers cleared a correction for 13 planned comparisons. GLP1R was outside our shared data. Expression alone cannot determine resorption or distinguish cell loss. [Markers](markers.csv)

## Could Google’s model identify a substitute?

We used the 14 [pre-existing small-molecule forecasts](../bisphosphonate/README.md) at 100 nM. GIP is a peptide. We compared measured GIP with those forecasts across 13,659 genes. Only two of the five bisphosphonates appeared in the first five slots (uniform sampling tail 0.622), dropping to one or two on omitting a donor. The best cosine was 0.023. Both v17 and the empirical maturation ranking found two too. Our minimum was four. [Ranks](ranks.csv) · [Class recovery](class.csv)

## Replay

Download the [GSE201100 counts](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE201nnn/GSE201100/suppl/GSE201100_RNA_Osteoclast_GIPtreatment_DESeq2.txt.gz) and [series matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE201nnn/GSE201100/matrix/GSE201100_series_matrix.txt.gz) in one directory. Use the project data folder with the matching GSE246769 files and the [current environment](../current_v17/README.md). These commands verify the stored hashes and tables.

```sh
cd research/treatment/gip
python -B -m unittest test_response
python -B evaluate.py /path/to/GSE201100 /path/to/project/data
```
