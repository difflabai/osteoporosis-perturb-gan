# Would a wider panel pick up less bone breakdown?

**One gene could reverse the small panel’s answer.** Adding 17,641 genes brought back all eight markers of bone breakdown. The broad score was still too uncertain to tell us whether a drug deserved another test.

We checked the response to denosumab against placebo at three months in [bone samples from 30 women](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE141610), 15 per group. We started with the centrifuged fraction. We tested how far the change went against the [maturation pattern](LABELS.md) of cells that break down bone. This is a model of cell development. It cannot diagnose osteoporosis.

**Measure breakdown and formation separately.** In the [original measurements](../tissue_check/README.md), both groups of markers were usually lower on denosumab. A medicine that reduces both processes could score well against a single pattern. We need direct evidence that bone is preserved and patient evidence on fractures and harms.

## Same samples, different genes

Higher is closer to the direction we hoped for. Zero means no alignment. Negative means the change ran the other way. The scores run from −1 to +1. They measure direction in RNA, with no units of patient benefit.

| Genes in the comparison | Number | ParticleGAN | Direct average | Average in eight dimensions |
|---|---:|---:|---:|---:|
| Small panel | 952 | +0.093 | +0.099 | +0.099 |
| Extra genes alone | 17,641 | +0.033 | +0.037 | +0.037 |
| All shared genes | 18,593 | +0.044 | +0.048 | +0.048 |

The all-gene result for ParticleGAN was +0.044 (95% interval −0.093 to +0.154). The planned two-sided test of change along the predicted direction gave p = 0.6843. The [differences in score](treated/paired.csv) were as follows.

* Against the original panel −0.0489 (−0.1142 to +0.0246).
* Against the direct average −0.0041 (−0.0058 to +0.0001).
* Against the average in eight dimensions −0.0040 (−0.0058 to +0.0001).

We used the same people in each of 5,000 paired resamples with replacement. The p-value compares projections under 10,000 shuffled treatment assignments. The interval describes scores under resampling. Those calculations address different questions.

We found **none of eight breakdown markers** and two of eight formation markers in the small panel. Removing SPP1 alone changed its ParticleGAN score from +0.093 to −0.018. All 16 markers were in the wide panel. Removing them together changed +0.044 to −0.030. We retained the prespecified [marker lists](../tissue_check/extract_study.py).

The second [fraction from the same women](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE141595) gave −0.017. The separate estradiol test gave −0.043. Switching the count scale to one million gave +0.030 on the primary sample.

## How stable was the result?

- On all genes, leaving out one person at a time gave −0.009 to +0.092. Removing SPP1, the strongest individual contributor, gave +0.025.
- 610 genes never varied in these treatment samples. Removing them gave +0.044.
- We checked 1,000 random panels of 952 genes from the same set of 18,593. The small panel scored higher than 77.2% of them, counting ties as half. Their middle 95% spanned −0.131 to +0.327. Shared genes and additional measurements do not increase the number of people.

We carried forward the three [profiles](CONTEXT.md) before converting them to text. The generator used ParticleGAN 0.19.0 with Unified v21, both groups in each update, two seeds and three training folds. For each tissue profile we took the negative cosine of the two changes after subtracting each one's mean across the same genes. We checked the original gene measurements before widening the panel. This was a retrospective test on public data. We knew the earlier results.

[Plan saved before this comparison](https://github.com/difflabai/osteoporosis-perturb-gan/commit/dac8be4a4a1211ae4408a244c76355376fd81cf7) · [All responses and checks](treated/response.csv) · [Random gene sets](treated/sampling.csv) · [Decision](treated/decision.json)

## Reproduce the results

Use the [three biopsy studies](../tissue_check/REPLAY.md) as `DATA`. Use the [profile environment](CONTEXT.md) with the same CPU thread limits. Run here.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset MKL_CBWR
python -B -m unittest test_treated
python -B treated_score.py "$DATA" --check
```
