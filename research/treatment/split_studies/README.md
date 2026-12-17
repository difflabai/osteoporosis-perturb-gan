# Which missing osteoporosis tests could wait?

**We can put 52 readings on hold.** For 30 medicines, a repeated miss at one level means that measuring the other level can’t make that pair pass. **Keep all 5 planned follow-ups.** Each tests other levels. We found no new evidence of benefit for fracture risk or bone strength.

![Of 422 plate readings needed for full coverage, 52 could be put on hold and 370 remain. This applies only if we keep the same drug levels.](../../../docs/split-studies.svg)

[Look up any of the 168 incomplete medicines](lookup.csv) · [Current follow-ups](../active_parent/README.md) · [Methods and checks](REPLAY.md)

## What does a repeated miss tell us?

A drug has to move gene activity far enough at **both** levels. We would put a pair aside only if at least two plates tested a level, every plate missed on both the original and ParticleGAN comparisons, and the combined result also missed on both. We keep the original levels and all their measurements. A different pair or a fresh study could give a different answer. [Missing results stay missing](../parent_levels/current.csv).

Vemurafenib missed twice at the lower level. A repeat at the higher level can’t change that. This resolves three comparisons between top-ten lists if we keep those levels fixed.

| Of the 168 incomplete medicines | Medicines |
| --- | ---: |
| Have a usable blood estimate and verified identity | 128 |
| Have any immune cell reading in range | 47 |
| At least one selected level missed repeatedly | 30 |
| Of those, miss repeated across two study projects | 2 |

22 need a second level and 8 need repeats at levels already tested. **22 × 2 + 8 = 52** readings that could wait. The same fixed comparisons still miss across the earlier blood range. Halving our lower blood estimate would leave only 9 of these decisions at the same higher level. The stricter check across projects leaves bortezomib and everolimus.

## Could different plates change the answer?

Only five medicines had enough plates to check for a reversal within the blood estimate. None had two positives to go with two misses at the same level. Across all levels, four of 17 did.

At all concentrations combined, 4 of 17 medicines with two initial misses could also give two positives at the same level in some ordering. We considered all orders of the existing observations. This is a warning about replacing an old experiment with a new one. One plate of cells cannot tell us how different people will respond.

[Replays by level and project](replay.csv) · [Other rules](costs.csv)

## Which model comparisons does that settle?

We checked each pair of 33 historical top tens, 528 comparisons. The number of guaranteed ties rose from nine to twelve. Vemurafenib was the last unresolved difference in three comparisons. The first ParticleGAN list, its 750-step version and the measured substitute each tie the starting average under this rule. Ten of the 30 medicines appear in at least one top ten. These ties concern the gene and growth rules if we keep earlier misses fixed. They do not show that either model chose an effective treatment. Azacitidine remains unresolved because a different blood study changes the levels.

[All list comparisons](differences.csv.gz) · [Totals](methods.csv)

## Can another study supply the missing reading?

Neither historical release had a matching THP1 measurement in range for the incomplete cases under the same identity rule. We kept the old measurements separate and found no new level in that check. [Legacy audit](legacy.csv.gz)
