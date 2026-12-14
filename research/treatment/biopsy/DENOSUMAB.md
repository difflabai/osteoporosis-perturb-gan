# What a known fracture treatment looked like in bone

**Keep a second readout for formation.** At three months, both the breakdown marker CTX and formation marker PINP fell in all 24 women on denosumab and four of 24 on placebo. Our broad osteoclast model barely distinguished treated biopsies. The authors’ eight resorption markers separated the groups much better, with an important advantage from selection on this study. No model has earned the role of ruling a treatment in or out.

## What actually changed in people?

In [Weivoda and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC6946812/), 52 postmenopausal women were randomized and 48 completed follow-up. The treatment arm received a single 60 mg injection of denosumab, a RANKL inhibitor. We recalculated each change from the two measurements in Figure 1’s [source data](https://pmc-oa-opendata.s3.amazonaws.com/PMC6946812.1/41467_2019_14003_MOESM6_ESM.xlsx). All 192 matched the [supplied changes](turnover_checks.csv) within 0.01 percentage point.

| Serum readout | Denosumab | Placebo | Difference in percentage points, 95% interval |
|---|---:|---:|---:|
| CTX, breakdown | −83.8% | +5.6% | −89.4 [−98.6, −80.8] |
| TRAP5b | −41.8% | −0.3% | −41.5 [−48.2, −35.2] |
| PINP, formation | −76.8% | +2.9% | −79.8 [−87.5, −72.0] |
| Osteocalcin | −53.0% | −3.0% | −50.0 [−57.8, −41.8] |

Means of individual percent changes. The [joint counts](turnover.csv) also show five women on placebo and none on denosumab had lower CTX with higher PINP. The directions ignore assay variability and the size of the change. They illustrate a tradeoff in interpreting markers. Neither the fraction nor the turnover changes establish individual fracture protection.

The separate [FREEDOM trial](https://doi.org/10.1056/NEJMoa0809493) found fewer vertebral and hip fractures in postmenopausal women with osteoporosis. A screen that excluded every candidate lowering a formation marker could discard a clinically useful treatment. For denosumab, [treatment continuity and safety](../trial_effects/README.md) are practical constraints.

## Can the pretrained model see this?

Using one [past culture series](../current_v17/FULL_RNA.md), we froze [eight expression directions](https://github.com/difflabai/osteoporosis-perturb-gan/blob/ea0f3f2/research/treatment/biopsy/checks.csv). Higher scores indicate a shift toward later osteoclast maturation. Expecting lower scores after treatment, we asked what fraction of cross-arm pairs placed the treated sample lower. Chance is 50%. We resampled women within arm. The 225 pairs in each column do not provide 225 independent observations.

| Fixed readout | [Centrifuged bone](centrifuged.csv) | [Osteocyte-enriched fraction](enriched.csv) |
|---|---:|---:|
| Separate ParticleGAN, final | 56.4% [35.6, 78.2] | 43.1% [22.7, 64.5] |
| Direct culture average | 56.4% | 43.1% |
| Joint ParticleGAN, final | 44.0% | 53.3% |
| SPP1 | 78.7% | 81.3% |
| Published breakdown panel | 91.1% [78.7, 100] | 99.6% [97.3, 100] |
| Published formation panel | 87.6% [72.9, 97.8] | 88.0% [72.9, 100] |

RNA came from 15 women per arm per assay. Selection depended on sample quality and yield. The fractions come from the same trial and may overlap. The number of contributors cannot be added. Neither specimen-level RNA nor serum measurements were paired across files here.

The full model used [18,593 shared symbols](centrifuged_coverage.csv). After removing both published panels it reached 48.9% in centrifuged bone and 32.9% in enriched samples. Omitting one marker at a time from the breakdown panel left 88.0–91.1% in centrifuged bone. The study authors selected the panels among genes that decreased in these data. The results support a positive control for reading the assay, with no independent validation of the panels.

Composition, differentiation, cell survival and secretion can all move the RNA measurement. For a treatment intended to spare formation, measure actual resorption, viability and formation separately. A larger change in RNA could come from loss of cells.

[Protocol](PROTOCOL.md) · [Source hashes and URLs](sources.csv) · [Model comparisons](centrifuged_advantages.csv) · [Decision checks](denosumab_decision.csv) · [Reproduction](REPLAY.md)
