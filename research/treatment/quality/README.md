# Which osteoporosis results have repeat measurements?

**Earlier lab counts.** [See the updated blood measurements and lab decisions](../exposure_gaps/README.md).

**120 of the 157 medicines still fell short with repeated measurements.** We could use the original levels for 114 and other levels for 6. **37** need more data. Azacitidine remains uncertain.

Bortezomib’s one encouraging level had quality-passing samples on two plates. Secnidazole’s had only one. Both still need another level and an independent check. The [bortezomib study](../clinical_overlap/README.md) found no clear bone benefit and raised a concern about nerve damage.

[Check each medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#repeats) · [All repeat counts](quality.csv) · [Original results](../clinical_levels/README.md)

## What do we mean by a repeat?

The original screen used combined gene readings that passed the source’s checks. We went back to 6,963 sample records behind 3,498 profiles in THP1 leukemia cells, including rejected profiles. We asked for a passing sample on **two different lab plates at each drug level**. That tests how much evidence supports a comparison. A quality flag cannot tell us whether individual wells changed in the same direction.

| What happened to the 157 medicines that fell short? | Medicines |
|---|---:|
| Two plates at each original level | 114 |
| Two plates at other measured levels, still fell short | 6 |
| Could no longer check both levels | 37 |

We kept the original cell type, 24-hour time, blood estimates and thresholds. For the second row, we removed concentrations without repeat measurements and applied the same selection rule across every exposure estimate. The measured reference and the ParticleGAN reference gave the same conclusions. See [the selected levels](windows.csv).

**Which gaps would take the least work to check?** Emtricitabine would need one level repeated. In each case the other level already missed the target with two plates. Filling just the missing result cannot make that fixed pair pass. The 37 incomplete comparisons lack repeats at 75 distinct medicine and level combinations in total.

**Azacitidine is counted separately.** At the two levels behind the favorable result, two of three samples passed at each. Requiring every sample to pass would remove both levels. The result still depends on [which brief peak in blood we use](../coverage/README.md). Neither test tells us whether it prevents fractures.

Stricter versions give different counts. Requiring two passing plates in **each contributing profile** kept 114 of the 157 original comparisons. Requiring two passing plates at each level **and no failing sample** kept 111. These are sensitivity checks. We have the combined gene measurements and the flags for individual samples. We cannot subtract a failed sample from a combined score.

## Can we recover an incomplete test?

For 19 incomplete comparisons the lab tried two sufficiently separated levels in range. Only 14 had even **one** passing sample at both levels. None had two passing plates at each level. Of 95 profiles for the 19 comparisons, 78 failed the combined check. Of 123 samples in those rejected profiles, 36 passed individually. 81 of the 87 failed samples were flagged for variable bead counts. No failed profile contained two passing plates. The flags cannot supply gene measurements.

Even allowing a factor of 1.25 between readings within each level recovered no pairs. Even allowing levels up to 1.5 times apart in each band gave no complete pair.

Of those 14, only secnidazole was also on our list of 23 proposed comparisons. Its missing higher level still needs a reading. Chlorambucil had a single quality-passing sample near one planned level. It cannot fill the gap. Across all 23 [follow-up plans](../common_levels/measurements.csv) there were 44 missing gene readings. A passing sample existed at **none** of those exact levels. Only 1 had one within a factor of 1.25.

Of 40 [higher readings that missed the gene target](../first_result/partial.csv), **29** had at least two passing plates. Among the 14 possible pairs with one passing well each, 5 cover disagreements between the original rankings. No ranking receives credit for missing readings.

## Did the models save work?

Among the 47 repeated pairs with predictions for both levels, testing the lower level first would have avoided 44 second tests. ParticleGAN 0.18.1 would have avoided 43, a linear model 46 and the CellGemma drug model 44. The unfinished second ParticleGAN fit remains missing. All these medicines fell short in the original test. We cannot estimate how many promising medicines a method would identify from this comparison.

[All methods](order.csv) · [Plan recorded before comparing methods](https://github.com/difflabai/osteoporosis-perturb-gan/commit/16b6856246d5a4ef923ee3cc8f7c828e50f0b81a) · [Reproduce the audit](REPLAY.md)

These are technical repeats in one cell line. They add no participants. The comparison cannot establish bone strength or prevention of fractures.
