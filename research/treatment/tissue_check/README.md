# Why the first bone screen can miss a response

**Check bone breakdown and formation separately.** In 30 women, a small group of markers picked up a response to denosumab. Our broad gene score was inconclusive in those same samples. Removing just one gene, SPP1, reversed its direction.

![In 15 women per group, markers of bone breakdown were lower with denosumab in 205 of 225 comparisons. Formation markers were lower in 197 of 225. The same women appear in many comparisons.](../../../docs/tissue-check.svg)

[See the scores](results.csv) · [See the marker counts](design.csv) · [Back to the search](https://difflabai.github.io/osteoporosis-perturb-gan/#tissue-check)

## What did we learn?

Our [original score](../repurpose/PROTOCOL.md) describes how cells that break down bone mature. We asked whether it would recognize a real drug response. In [a randomized study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6946812/), the blood markers for bone breakdown and formation both fell with denosumab. We used the study’s [centrifuged bone samples](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE141610) from 15 women on denosumab and 15 on placebo. This is a comparison between groups at three months.

* **Breakdown was usually lower.** We compared each of 15 treated women with each of 15 women on placebo. The average of eight breakdown markers was lower with denosumab in 205 of 225 comparisons (91%). The average of eight formation markers was lower in 197 (88%). We have 30 people. Each woman appears in 15 comparisons. The authors used data from this study to choose markers, which favors the focused check.
* **The broad score was uncertain.** Across 952 genes, the change pointed weakly against maturation (+0.099, 95% interval −0.059 to +0.200). The test of the projection gave p = 0.241. The ParticleGAN version gave +0.098 and p = 0.240. After dropping SPP1 the scores became −0.017 and −0.018. Neither met the [predefined checks](PLAN.md).
* **The same issue showed up elsewhere.** In [a different fraction](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE141595) from that cohort the measured score was +0.026. We counted no extra people. In [a separate estradiol study](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE72815) it was −0.027 for 20 treated versus 19 untreated older women. The study used healthy volunteers. The difference between biopsy methods and study populations prevents a head-to-head drug comparison.

## Why can’t we screen every medicine with those eight genes?

None of the eight breakdown markers is directly measured in the 978 genes used for our earlier drug tests. Two formation markers are. The available RNA measurements for other genes include estimates. We can test whether those estimates are informative, but we need independent measurements to check them. Our THP1 drug panel also lacks the [matching drug series](links.csv) for denosumab and estradiol.

We would keep the separate breakdown and formation checks alongside cell health. A useful next observation is less bone breakdown at plausible exposure without loss of viable cells, with formation measured in the same comparison. The patient goals remain fewer fractures, preserved mobility and tolerable harms. No new drug passed.

[Measured blood changes](../biopsy/DENOSUMAB.md) · [Estradiol comparison](../biopsy/ESTRADIOL.md) · [Why two gene hits fell short](../matched_cells/README.md) · [Reproduce this check](REPLAY.md)
