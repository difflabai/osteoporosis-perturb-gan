# Does teriparatide prevent more vertebral fractures than risedronate?

Daily teriparatide reduced new radiographic vertebral fractures relative to weekly risedronate in two trials of postmenopausal women with established vertebral fractures. The observed absolute differences were 50 and 66 fewer per 1,000 over 18 and 24 months. A simple model fitted to placebo trials predicted the relative effects more accurately than ParticleGAN.

## Direct treatment evidence

**VERO, 24 months.** Postmenopausal women with severe osteoporosis and prior vertebral fracture were randomized to teriparatide 20 µg subcutaneously daily or risedronate 35 mg orally weekly. The radiographic endpoint occurred in 28/516 versus 64/533 evaluable participants, yielding 66 fewer per 1,000 (95% interval 32 to 100 fewer). The published risk ratio was 0.44 (0.29 to 0.68). Clinical fractures also favored teriparatide, 30 versus 61, with a hazard ratio of 0.48 (0.32 to 0.74). Each arm randomized 680 women. Among those without endpoint imaging, 36 more fractures in the teriparatide arm than in the risedronate arm would equalize the overall event counts. This sensitivity measures what missing imaging could change. [VERO](https://pubmed.ncbi.nlm.nih.gov/29129436/) · [Trial outcomes and denominators](https://clinicaltrials.gov/study/NCT01709110?tab=results)

**Hadji, 18 months.** Among participants starting treatment, Table 3 reports 16/360 versus 33/350 with a new vertebral fracture, or 50 fewer per 1,000 (95% interval 12 to 89 fewer). Restricting denominators to the 317 and 309 participants with baseline and at least one usable follow-up radiograph gives 56 fewer per 1,000. The trial used last observation carried forward among those with usable radiographs. Its primary outcome was back pain. At six months, 59% and 57% achieved a 30% reduction in worst pain. Adverse-event discontinuations were 35/360 and 28/350. The evidence is stronger for preventing additional vertebral fractures than for additional pain relief. [Hadji et al., Tables 3 and 4](https://pubmed.ncbi.nlm.nih.gov/22159672/)

A descriptive common-effect estimate from these two crude risk ratios is 0.46 (95% interval 0.33 to 0.65). The trials differed in imaging, follow-up duration and primary outcome. The remaining three rows of the Händel appendix concern other decisions. Panico compared teriparatide with alendronate (1/42 vs 6/39). Cosman 2011 compared with zoledronic acid (appendix 1/137 vs 5/137, 138 randomized to teriparatide in the original publication). Cosman 2005 added daily or cyclic PTH to continued alendronate (3/72 vs 4/36 new or worsening deformities). These three comparisons are reported individually. [Händel appendix, p. 210](https://pmc-oa-opendata.s3.amazonaws.com/PMC10152340.1/hanm068033.ww.pdf#page=210) · [Panico](https://pmc.ncbi.nlm.nih.gov/articles/PMC3539612/) · [Cosman 2011](https://doi.org/10.1002/jbmr.238) · [Cosman 2005](https://doi.org/10.1056/NEJMoa050157)

## Predictions from placebo-controlled trials

The training set contains 30 independent study clusters. Placebo-controlled trials from both partitions of the earlier study enter this refit. Each direct trial stays outside model fitting and tuning. The validation is retrospective and some direct results appeared in earlier reports. Leave-one-source-trial-out validation selected one pooled pseudo-trial per class. Each forecast subtracts the comparator’s placebo-relative effect from the active treatment’s. Lower values favor the active drug. All prespecified comparisons had sufficient source data. [Training data](development.csv) · [Frozen protocol](PROTOCOL.md) · [Source validation losses](source_cv.csv)

Values below are log risk ratios. The score gives each primary direct trial equal weight.

| Direct trial | Observed | Primary | Challenger | Learned pooling | Random effects | Class mean | No difference |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hadji 2012 | -0.752 | -0.452 | -0.416 | -0.882 | -0.926 | -1.143 | +0.000 |
| VERO 2018 | -0.794 | -0.452 | -0.416 | -0.882 | -0.926 | -1.143 | +0.000 |
| **Mean absolute error** | | 0.322 | 0.357 | 0.109 | 0.153 | 0.369 | 0.773 |

The primary model predicts a risk ratio of 0.64 compared with 0.45 and 0.47 observed. The model correctly ranks the classes in these two trials and understates the size of the difference. Learned pooling predicts 0.41. The direction alone is insufficient to choose between these forecasting methods. The prespecified superiority rule requires smaller error and a two-sided sign-test p < 0.05 against both no difference and learned pooling. With 2 independent primary comparisons, even unanimous wins could only reach p = 0.50. Applicability depends on similarities in treatment, severity, exposure and follow-up across studies. [All trial-level forecasts and errors](scores.csv) · [Paired comparisons](comparison.csv) · [Clinical calculations](clinical.json)

## Reproduce

The four new fits use the ALZ `unified_v17` recipe in ParticleGAN 0.16.2. The primary and challenger each run 3,000 updates with seeds 22 and 251. Each condition’s forecast averages the two seed-specific medians from 512 draws per seed. The archived fits record the training file hash, effective optimizer rates, learning curves and forecasts. From the repository root, run the following commands. [Shared settings](../patient_outcomes/formulation.json) · [Checkpoint receipts](fits) · [Release](https://pypi.org/project/particlegan/0.16.2/)

```sh
python -m pip install -r research/functional_response/requirements.txt
python research/replay_treatment.py
```

To refit one seed, run `python research/head_to_head/train.py fit primary 22` with the recorded dependencies and single-threaded CPU math. The full replay verifies all four archived fits and regenerates the eleven reported files.
