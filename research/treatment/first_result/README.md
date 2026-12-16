# Can we answer more questions with fewer tests for osteoporosis?

**Earlier lab counts.** [See the updated blood measurements and lab decisions](../exposure_gaps/README.md).

**Yes, when the two levels are fixed in advance.** Both must change gene activity enough. If the first misses, the second cannot make that pair pass. A missing measurement by itself tells us nothing.

**40 of 42 incomplete comparisons** already missed the gene target at the higher level. Adding only a lower reading cannot rescue those pairs. All 42 still count as incomplete. A repeat or different levels could give another answer.

Bortezomib and secnidazole met the gene target at one level. [Reasons to set them aside](../clinical_overlap/README.md) still apply. A second level would address only the missing gene result. Each would also need a repeat. For secnidazole, the planned new level is higher than the existing one.

[See the 42 partial results](partial.csv) · [Look up a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [See the planned comparisons](stages.csv)

## What if we had stopped after one result?

We replayed 157 comparisons with both readings. **150 would have needed only one** if we had checked the lower level first. Checking the higher level first would have saved 152. We would have reached the same decision about each pair. The ParticleGAN disease pattern gave the same counts.

Every one of these 157 comparisons eventually fell short. This makes stopping early especially effective here. We cannot promise the same savings for a new set of drugs. We would still need both gene readings and growth results for any success. Azacitidine was counted separately. Where its two readings passed, the replay kept both.

10 of the 42 partial results have two blood estimates. In 6, the same higher reading missed across the range. For the other 4, the estimates change which levels we can use. The shortcut should not decide those cases without settling exposure first.

## Did a model pick the better level to test first?

64 pairs from 60 chemical families had predictions for **both** levels before the hidden results were compared. Each method could choose which reading to request first. We counted a saving only when the measured first reading missed the gene target.

| Which level first? | Second readings saved out of 64 |
|---|---:|
| Always lower | 61 |
| Always higher | 61 |
| ParticleGAN 0.18.1 | 60 |
| CellGemma drug, measured or generated profile | 61 each |
| Linear combination of predictions (ridge regression) | 63 |

ParticleGAN saved one fewer reading than the fixed order. The second training run stopped at step 449. A check with a different order of examples saved 59. We did not count it as a completed repeat. Across all three projects, ParticleGAN and lower first each saved **151 of 162** second readings. Ridge regression saved 156. These counts describe different projects, with some medicines in more than one. No method supplied missing evidence.

[All methods and uncertainty](order.csv) · [Each decision](choices.csv) · [Historical pairs](pairs.csv)

## Where would new evidence help compare the models?

Of the 23 [possible follow-ups](../common_levels/README.md), **8** appeared in at least one of the 33 original top tens. All 8 need two new gene levels. None of these eight appeared on either ParticleGAN list. Azacitidine appeared on both lists but the result depends on which blood study we use. It does not have a new independent measurement in this comparison.

To compare the first ParticleGAN list with chemical neighbors, there are no shared medicines to cancel. With the unknowns, ParticleGAN could finish anywhere from **5 fewer to 6 more** successes in ten selections. We cannot tell which list is better for the full lab check. [The original one-level question](../repurpose/README.md) has different results.

[All differences between lists](bounds.csv) · [Which drugs distinguish them](slots.csv) · [Rules and inputs saved before the replay](https://github.com/difflabai/osteoporosis-perturb-gan/commit/4aef2f97b9f84ed2159e9a1a73c7e9cc7e69cd72) · [How to check this](REPLAY.md)
