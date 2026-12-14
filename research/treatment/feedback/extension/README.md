# The warning reduction did not repeat in another 41 compounds

In the [original 38](../README.md), generated cell profiles reduced the average number of warnings in five by 0.117 in a paired Gaussian search. Most of that change was attributable to fewer selections of chidamide. **The direction reversed** in the other 41 chemical parents from the [same historical study](../../morphology/README.md). Retain the metabolic readings alongside alkaline phosphatase per DNA (ALP). The generated inputs have not earned a role as a safety filter.

We [refit RNA forecasts](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/extension/README.md) after excluding every family in any of the three studies, retaining 322 of 410 bone RNA examples. Some families were used in earlier assay training. All later results were known from earlier work. The [selection commit](https://github.com/difflabai/osteoporosis-perturb-gan/commit/73c7a30) fixes the extra comparisons before scoring. ParticleGAN 0.18.0 cell profiles used the ALZ Unified v17 formulation. The average effects below come from 1,024 paired searches with inexpensive samplers. The transferred generator preferences are a separate comparison.

## Results per five

Eighteen of 41 passed and eight gave warnings. Each row reports the mean with generated inputs and the change versus removing them. Positive warning changes are unfavorable. A warning is ALP ≤70% or either metabolic signal (MTS) below 70% of control.

| Search on added compounds | Hits | Hit change | Warnings | Warning change |
|---|---:|---:|---:|---:|
| Matched Gaussian | 3.227 | −0.043 | 0.151 | +0.050 |
| Fresh uniform | 3.046 | −0.033 | 0.190 | +0.032 |
| Elite mean | 2.827 | −0.295 | 0.257 | +0.083 |
| Gaussian in 23 outside neuronal training | 2.745 | −0.082 | 0.095 | +0.015 |

* In the main comparison, allowing each chemical family zero warning credit in turn, without replacing it, left **+0.027 to +0.066** warnings. Suramin accounted for 23 extra warning selections, valproic acid for 13 and 4-iodo-SAHA for 17 fewer. The 1,024 searches reuse the same records.
* In the 36 starting at ≥80% MTS, the warning change was −0.002. Low day-14 MTS rose by 0.015, including a change of +0.010 for low MTS with ALP above control. In 34 qualifying original compounds under the refit, warnings fell by 0.112 and this discordance by 0.092. Across all 41 additional compounds, **piceatannol** (196% ALP, 61% later MTS) and **CAY10398** (109%, 65%) showed the discordance. Both examples survive moving both sets of bars two pixels in the unfavorable direction for this comparison.
* Transferring the two fixed game controllers gave four hits without warnings, then one with one warning. The starting MTS alone gave two hits with no warnings. Both primary settings had failed at training. Outside neuronal training the game choices still gave four hits then one, with no warnings in either list.

## Why a second cell type does not solve this

Restricting selection to the 23 additional parents with primary [PRISM growth data](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/extension/growth.csv) gave 0.111 fewer low-growth flags per five and **0.109 more bone warnings**. In the eight original parents with coverage both directions reversed (+0.102 and −0.045). The secondary 2.5 µM comparison covered only eight additional and six original parents. Chidamide yielded 106% of vehicle in the primary cancer-line summary and 81% at 2.5 µM in the secondary one, alongside 229% ALP and 63% later MTS in the bone study. The [bone concentrations](https://www.nature.com/articles/s41598-018-34511-7) were manufacturer-specific. The 3 µM model input is not an observed concentration. The assays cannot establish injury in patients or fracture prevention.

[All scores](scores.csv) · [Effects and sensitivity](effects.csv) · [Contributions](selections.csv.gz) · [Choices](choices.csv.gz) · [Index](index.csv) · [Input hashes](lock.json) · [Replay](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/REPLAY.md)
