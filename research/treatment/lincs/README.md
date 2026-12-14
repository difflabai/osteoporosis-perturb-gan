# Does drug RNA warn us about loss of a bone formation marker?

**Measure formation alongside cell number and metabolic activity.** Neither the chemistry rules nor the RNA models selected either of two clear warnings in five slots. There were too few warnings to meet the prespecified minimum of five. Do not use these predictions to clear a resorption candidate for safety.

[Decision rule](PROTOCOL.md) · [Original formation study](../morphology/README.md) · [Paired interpretation of ALP and MTS](../morphology/share.md)

## What the models missed

We trained on 53 signaling compounds and made predictions for 48 structurally matched parents spanning 33 families in the [second laboratory](https://doi.org/10.1038/s41598-018-34511-7). Alkaline phosphatase (ALP) was normalized per cell in training and per DNA in the second study. Neither is a direct measurement of bone formation in people.

* **Scriptaid** had ALP at 64% of control and ranked 16th with chemistry plus RNA. **AGK2** had ALP at 63% and ranked 48th. Both were below the 70% threshold, including digitization uncertainty. MTS was at least 70% at both measured times for each. ALP was unresolved for ellagic acid and valproic acid.
* The five [selected compounds](slots.csv) were GSKJ2 sodium salt, bromosporine, MS-275, daminozide and CAY10603. **CAY10603** ranked fifth and rose to second with the joint ParticleGAN feature. Its ALP was 119%, while day-14 MTS was 66%. Bromosporine also had a low day-14 MTS (65%). These are warnings on a different readout and cannot become ALP hits.
* Three chemical neighbors and the chemical kernel each found four of five under family holdout **inside the first study**. The same methods found zero in the second. Exposure, normalization and laboratory changed together.

| Ranking | ALP warnings in five | Unresolved slots | Average precision |
| --- | ---: | ---: | ---: |
| Training mean | 0 | 1 | 0.054 |
| Three chemical neighbors | 0 | 0 | 0.038 |
| Three RNA neighbors | 0 | 0 | 0.106 |
| Chemical structure | 0 | 0 | 0.038 |
| Measured RNA | 0 | 0 | 0.085 |
| Chemistry plus measured RNA | 0 | 0 | 0.053 |
| Cell-line count and agreement | 0 | 0 | 0.118 |
| Mixture plus measured contrast | 0 | 0 | 0.051 |
| Mixture plus joint ParticleGAN | 0 | 0 | 0.062 |
| Mixture plus separate ParticleGAN fits | 0 | 0 | 0.054 |

For chemistry plus RNA the average precision differences had 95% intervals of −0.014 to +0.115 against three chemical neighbors, −0.002 to +0.098 against the structure kernel and −0.400 to −0.009 against the coverage control. Mean absolute error on ALP was 0.604 times the control level versus 0.605 with chemistry. Using one quarter, one half and all training groups yielded average precision of 0.108, 0.080 and 0.053. The mixed model still found no warnings in its five slots at the 60% or 80% cutoffs, after checking MTS or after dropping the nearest example.

The matched expression data spanned 1 to 110 cell lines per test parent, median 22. None had an exact 3 µM match. Restricting to the 37 with a measure within a factor of two left the decision unchanged. The actual treatment schedule in the second laboratory differed. Only 35 of 978 landmark genes entered the osteoclast directions. Including estimated genes increased the overlap to 281 with no added hits. Osteoclast maturation and osteoblast function are different biological processes.

## How to check the comparison

The [LINCS signatures](signatures.csv) are processed 24-hour expression profiles from other cell lines. The mixture weights structure and RNA equally. [Condition matches](selected_levels.csv.gz) · [Coverage](summary.csv) · [Gene overlaps](axes.csv)

[Five-slot lists](https://github.com/difflabai/osteoporosis-perturb-gan/blob/d54238d/research/rounds/2026-12-12-lincs/picks.json) were frozen before comparing the new rankings. These are retrospective experiments on known outcomes. Intervals condition on the fitted rankings and resample chemical families 10,000 times. The counts use five slots per rule, including any unresolved slots. The [previous image comparison](../morphology/README.md) covers different subsets.

[Predictions](predictions.csv) · [Slot results](slots.csv) · [All variants](performance.csv) · [Intervals](intervals.csv) · [Errors](errors.csv) · [Learning curves](learning.csv) · [Family omissions](omitted.csv) · [Replay](https://github.com/difflabai/copd-perturb-gan/blob/0bcecf7/research/treatment/lincs/REPLAY.md)
