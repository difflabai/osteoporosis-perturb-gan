# What data would change the osteoporosis search?

**Two medicines need a second level. Another depends on the study.** Of the 53 incomplete medicines on any model’s top-ten list, 51 missed a lab check in every pair we could select. Riociguat and valrubicin each had one usable level. No new drug passed. No test here measures fractures, mobility or daily activity.

![168 incomplete medicines. Every eligible pair missed a check for 148. One usable level for 16. A gene result above the blood estimate for 3. Check identity for 1.](../../../docs/missing-tests.svg)

[Find the 148 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#need-new) · [One usable level](https://difflabai.github.io/osteoporosis-perturb-gan/#one-level) · [Model comparisons](MODELS.md) · [All 168 gaps](gaps.csv)

## Which experiment would help?

**Dabrafenib would inform 182 comparisons.** Seven lists chose dabrafenib and 26 didn’t. That gives 7 × 26 = 182 comparisons. Its earlier readings missed at least once in every pair. We could study lower levels using one growth screen. No top-ten choice has matching checks from two labs under the strict rule. For that stronger documentation, see mebendazole and triclabendazole outside the top tens. We still need both gene readings.

**Vemurafenib could settle 3 comparisons.** The first ParticleGAN list and the average of its starting examples have nine drugs in common. Bosentan already fell short. Vemurafenib is the other choice. Another blood estimate changes which readings count. Resolve that discrepancy before selecting two new gene and growth tests.

The first question counts how many lists disagree about including one drug. The second asks where it is the last unknown difference. We held the earlier misses fixed. These are ways to prioritize measurements, not evidence a medicine works.

We compared each of the 33 top-ten lists with each other list once. Of 528 comparisons, 519 have at least one unknown difference. 4 medicines on the lists have [a growth test we could use](options.csv) at two proposed levels. Testing all 4 would inform **284 comparisons and settle none**. Every one still has other unknowns. The lists, including repeat runs, often overlap. They are not independent votes.

## Could a different blood study be enough?

We let the estimated amount of free drug in blood vary from zero to beyond every lab level. Each time, we took the highest measured level that fit and the nearest one at half that level or below. Both needed a large enough gene change and adequate cell growth. We kept the same cells, time and rules. This deliberately includes unrealistic limits.

| Why the original comparison is incomplete | Medicines |
|---|---:|
| Every possible pair missed the gene target at least once | 145 |
| A pair met the gene target but raised a growth warning, with no better pair | 3 |
| Only one usable level | 16 |
| A pair met the gene target only above the blood estimate | 3 |
| The drug identity needs checking | 1 |
| Total | **168** |

The first two rows give **148**. They stay incomplete. Another lab level can change the answer. Only **acalabrutinib, doxazosin and fluticasone propionate** could reach the gene target twice with a different estimate. The first needed five times the highest estimate we used. The other two needed over a thousand times theirs. Each lacked growth data and missed in the individual samples.

The individual samples gave us pairs for **11** of the 16 single-level medicines when we ignored the blood limit, including riociguat and valrubicin. None of the 11 met the gene target twice. Azacitidine remains separate. A promising result depended on the blood study, the original samples disagreed and other growth tests raised warnings. These samples overlap the published averages. They add no donors.

**If we reopen earlier misses too**, another 4 medicines have at least one pair with enough gene change and no recorded growth warning. Some lack growth data. The closest case is **pralatrexate**. Two gene readings held up in the original samples. They shared one growth reading. An older estimate overlaps the needed range by only about 0.0014 µM. The combined blood peak instead selects a pair with a growth warning. Other screens also raised warnings. We would keep it aside. Decitabine and lapatinib missed in the individual samples. Duvelisib lacks growth data for its alternative pairs.

[Exact pairs, estimates and individual samples](possible.csv) · [Other blood studies](../source_check/README.md) · [Earlier estimates](../media_limits/review.csv) · [Other growth tests](../growth_panels/README.md)

## How much turns on a single test?

| Ways to recheck the 148 | Still short at every possible limit |
|---|---:|
| Both the measured and ParticleGAN disease patterns give this answer | 148 |
| Allow any two levels at least twofold apart, even skipping a miss | 147 |
| Each possible pair includes a missed gene target measured on at least two plates | 112 |
| Also require two plates for both levels and no shared growth reading | 79 |
| Also check individual plates, solvent controls, alternative pairs and both disease patterns | **33** |

These are sensitivity checks. Sparse readings can fail the stricter evidence requirements even when the observed scores are identical. Blood concentrations are only a guide to exposure in tissue. Growth in other cells cannot establish safety.

[Earlier results](../parent_levels/current.csv) · [Both labs](../outside_growth/README.md) · [Smallest sets to compare](closest.csv) · [Methods and checks](REPLAY.md)
