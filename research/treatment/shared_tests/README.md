# Could we compare the models fairly for osteoporosis?

**ParticleGAN had no clear advantage.** Each run picked one medicine with a repeat gene change, azacitidine. A model using another cell type found five in ten. Four of the five had growth warnings.

At two levels within the blood estimates, only pralatrexate repeated the change at both. Near the higher level, growth was just 21% of the control signal.

![In ten picks each, both ParticleGAN runs and chemical similarity found one repeat. CellGemma drug features found three, and one other cell type found five, four with growth warnings.](../../../docs/methods.svg)

## What could we check with existing data?

We gave every method the same medicines and ten places. A repeat means the gene change cleared the target on the first lab plate **and** on the rest of the plates taken together. Each plate is a technical repeat of the cell test.

| Question | Medicines we could check | Met the gene target |
|---|---:|---:|
| One high level, 10 µM | 158 | 11 |
| Also near 1 µM, with repeats at both | 120 | 2 |
| Two levels within the blood estimate, with repeats | 62 | 1 |
| Within the estimate, using averages even with only one plate | 102 | 1 |

Each row uses its own eligible medicines. We used the lower estimate of the free drug peak in blood for the last two rows. Azacitidine and penicillin V had different pairs at the higher estimate. The result for pralatrexate used just one active estimate. At 10 µM, 13 medicines cleared the first plate alone. Eleven cleared the repeat test and 7 cleared the target on every plate and on average.

**Pralatrexate was the one repeat at both levels in range.** At 1.11 and 3.33 µM, each of two plates cleared the gene target. Near those levels, the [PRISM panel](../growth_panels/prism.csv) measured 86% and 21% of control growth respectively. We required at least 80% at each. The [second gene comparison](../individual_wells/other_views.csv.gz) also fell short at the lower level.

ParticleGAN picked azacitidine twice at 10 µM. It passed on both plates but missed at the lower level. The original growth check looked favorable. [Two other tests disagreed](../repurpose/README.md). We still set it aside. The second ParticleGAN run required a change in the order of its training examples after a failed run. It is a sensitivity check.

The model using one other cell type found five repeat signals. Only two passed on every plate. The difference against either ParticleGAN run was four per ten. When we varied the mix of chemical families, the 95% range stretched from a tie to eight more for that model. We cannot call a reliable winner. Using drug information alone, CellGemma found three. Adding measured or generated cell profiles found zero here.

Our gene pattern compares maturing bone-removing cells from eight donors with baseline samples from five of them. Normal maturation and differences between donors can affect the result. A [second group](../repurpose/FOLLOWUP.md) gives another reference for the same drug measurements.

We would look for less bone breakdown while preserving living bone cells and bone formation. These gene changes cannot show fewer fractures. The two projects that supplied the gene patterns do not provide additional drug-treated donors.

## Which gaps should we close first?

**Colchicine, dabrafenib and regorafenib** are the [smallest set](subset.csv) that could tell us something about the same disagreements as all 12 [growth-covered pairs](../missing_levels/comparisons.csv). This is a way to compare lists. It gives no reason to take these drugs.

Imagine two lists each pick the same medicine. Whichever way it turns out, the difference between the lists stays the same. We counted only medicines chosen by one side.

| What two new gene levels per medicine could cover | Count |
|---|---:|
| Possible pairs with growth data | 12 |
| On a list where they could affect the difference | 4 |
| Smallest set reaching the same sides of those disagreements | 3 |
| Comparisons reached, out of 64 | 22 |
| Comparisons reached on **both** sides | 0 |
| Additional comparisons we could settle completely | 0 |

All three would check choices by other methods. They tell us nothing about unique ParticleGAN picks. A fair comparison needs measurements for those choices too. Azacitidine already has conflicting growth results.

Two ParticleGAN runs against 32 other methods give 64 comparisons, many with overlapping picks. We tried every subset of relevant medicines. We counted each side once when at least one missing result on that side could be checked. The smaller set does not cover every missing drug. Even if every planned pair gave a clear answer, the remaining gaps could still prevent a decision. [Every difference](bounds.csv) · [Missing drugs](information.csv) · [Alternatives](strategies.csv)

## Why the model counts changed

The earlier test counted a single gene result. A model using one other cell type found five in ten. Each ParticleGAN run found two. We went back to individual samples and required repeat plates in THP1 cells, used as a stand-in for cells that break down bone. That left 158 of the 186 original medicines. 28 lacked a second plate. The [original lists](original.csv) keep those results unknown. The chart uses fresh top tens from the [unchanged rankings](../repurpose/rankings.csv) among the medicines we could check. Neither analysis alters the [full lab decisions](../plasma_review/current.csv).

ParticleGAN 0.18.1 combined chemical features, our trained assay networks, Google’s CellGemma and measurements in other cells. Replacing generated cell profiles with measured ones left the number of repeats in each final ten unchanged. We report all 33 methods. These are retrospective results. The same drug and lab samples can appear across methods.

[Plan and selections before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/commit/1f0df46d824ac332276c419ce62974d2a9868763) · [All model scores](methods.csv) · [Every repeat signal](signals.csv) · [Earlier chart](original.svg) · [How to verify](REPLAY.md)
