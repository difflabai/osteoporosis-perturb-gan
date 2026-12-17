# Did counting cells uncover a treatment lead for osteoporosis?

**No.** Four medicines with incomplete results now have cell counts near two gene measurements. All 13 first readings fell short. Repeating those same readings has low priority.

**Gemcitabine.** It raised a bone formation marker in another study, but cell activity was low. In these images the counts stayed between 14% and 17% of control at all six levels. The images concern lung cancer cells and cannot establish what happened in bone.

![Gemcitabine in lung cancer cells. 16% and 14% of control at 0.123 and 0.041 µM.](../../../docs/image-counts.svg)

[Results by medicine](drugs.csv) · [See the model comparison](MODELS.md) · [Back to the drug search](https://difflabai.github.io/osteoporosis-perturb-gan/#image-counts)

## What did the images add?

We compared the cell counts reported in [a separate image study](https://github.com/broadinstitute/lincs-cell-painting/tree/061870127481dcd73c29df85ebcfddeac2ed0828/profiles/cell_count) after 48 hours. If there are fewer cells, a change in gene activity could reflect cell loss or slower growth. We would need a bone-specific comparison that shows less loss without disrupting formation.

| How far we got | Medicines |
| --- | ---: |
| Same drug in both sources | 279 |
| Two image levels within the earlier blood estimate | 117 |
| Also had gene readings near two levels | 82 |
| Also had repeat gene tests at both levels | 45 |
| Passed both repeats at both levels | 0 |

Of the 117 with images at two levels, **80** lacked growth results from our earlier PRISM screen near those levels. Of those 80, **6** were among the medicines with too little data. For 4 we could link the new counts to gene readings at two levels.

Carbamazepine, dabigatran etexilate, isosorbide mononitrate and lacosamide all had image counts that did not trigger a warning on the matched tests. None of the [13 first readings](new_pairs.csv) reached the gene target. None of the 4 had repeat gene readings at both levels. Their original verdict stays open.

We used concentrations within a factor of 1.25 of each other and required different levels for both tests. Matching reported concentrations gave 81 pairs of levels across drugs, one per medicine. Widening to a factor of two gave 112 medicines. Neither check found a drug with two repeated gene changes.

## What should we set aside?

The image study had no eligible match for azacitidine or alpelisib, the two high gene matches that cleared the earlier growth screen. The [growth studies on azacitidine](../growth_panels/README.md) still disagree.

Six of nine high-level gene matches had image data. Five of those six had low counts at the two highest levels. The warning held up to stricter checks for midostaurin, tirbanibulin and valrubicin.

Within the [earlier blood estimates](../parent_levels/current.csv), 12 drugs had low counts at two or more levels and 4 did under the stricter rule. The estimate is a screen for plausible exposure. It cannot establish what reached bone. No image concentration under the new blood estimates came within a factor of two of either level in the five current plans.

**Why the stricter rule matters.** Seven of 112 comparisons with solvent alone raised a warning. All seven came from row A. We checked different batches, plate positions and cutoffs. A stricter warning also had to hold across repeats away from outer rows. None of the seven solvent comparisons passed that check. Counts can also change when the imaging software misses cells. A clear count cannot establish safety.

[Every level](linked_levels.csv) · [RNA links](linked_rna.csv) · [Earlier high-level matches](../specificity/README.md) · [Proposed tests](plans.csv) · [Position effects](POSITIONS.md) · [Reproduce the comparison](REPLAY.md)
