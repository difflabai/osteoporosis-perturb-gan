# Would better blood measurements change the bone cell search?

**Of 39 drugs with uncertain blood levels, 29 had two lab levels we could compare in at least one scenario.** None passed both checks. Ten still need another level. No measurement here showed stronger bone or fewer fractures.

![39 drugs with uncertain blood levels. 10 lacked two levels. 29 had a possible pair. None passed both checks.](../../../docs/free-drug.svg)

[Look up a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [What each drug needs](medicines.csv) · [Study reports](EVIDENCE.md) · [Reproduce the comparison](REPLAY.md)

## What would help?

Dabrafenib still needs lower gene tests. One lab provides growth data near the proposed levels. A second lab could check cell health. A result would help compare 182 pairs of lists. Fracture prevention needs evidence in people. [How we counted the comparisons](../what_changes/README.md)

**Podofilox is close to a cutoff.** The largest reported total after topical use was 41.02 nM. The first pair of averaged gene readings needs 41.15 nM. Even treating the entire amount as free drug would leave a small gap. Rounding matters here. At the individual well level the first pair needs only 28.49 nM. That assumes at least 69.45% free at the highest reported value. Only one plate covered the higher level. The pair missed the gene target.

**Suvorexant and ambrisentan gained pairs** when we used the alternate free fractions. The four suvorexant study estimates were too low. For ambrisentan, one of four means covered both levels at the reference fraction. That group had three people. Both scoring methods missed. Albendazole and gemcitabine reached the gene target in averaged data under at least one estimate. Neither cleared growth.

## Could we use the readings we already have?

We need two gene tests at different drug levels. If the higher level is within reach in blood, the lower one must be at most half as high. A gene match also needs a separate check of how well cells grew. The amount of drug free to move through the body can be much lower than the total amount in blood.

We looked at the 39 medicines where our first estimate was uncertain or missing. For 13 we had at least an upper estimate. Even at that upper estimate, **6 had no usable level**. For the remaining 26 without an upper estimate, we allowed the entire range in the lab. That deliberately generous assumption lets us ask whether finding better blood data could help.

| Among the 39 with uncertain blood levels | Drugs |
|---|---:|
| No pair, even in the most generous scenario | 10 |
| A possible pair, still missing repeats | 3 |
| A possible pair with two plates at each level | 26 |

A possible pair means the two results exist for at least one value we tried. The blood level in a person could be lower. We used the individual wells for these counts. [Check each level and the averaged results](gaps.csv). The original unresolved outcomes stay open.

**At least 37 more readings** would be needed for two plates per level in this group alone. That adds to the [earlier minimum of 422](../equal_repeats/README.md) for drugs with a positive blood estimate. A plate can carry many readings. Repeating one does not add a donor.

## What if the binding estimate is wrong?

We could apply a second source of blood protein binding information to **157 of 329 medicines**. This overlaps the group above. We held total drug constant and tried the alternative estimates of the fraction free in blood. The available pairs changed for 29 drugs using the averaged gene profiles and 32 using individual wells.

| Drugs with two averaged gene tests within reach under at least one estimate | Count |
|---|---:|
| With earlier sources | 93 |
| Gained with the other estimates | 2 |
| Lost with the other estimates | 3 |
| With the other estimates | 92 |

Neither the measured scores nor the ParticleGAN scores gave us a drug that passed both checks under the other estimates. Some sources may reuse earlier measurements. [Compare estimates by medicine](drugs.csv) · [Check the sources](sources.csv)

We also rechecked 6 of the [12 proposals with growth data](../active_parent/README.md). 2 had a pair we had provisionally kept. All 2 still fit. We left the other proposals with their recorded evidence. [Check each plan](plans.csv) · [See each group](study_groups.csv)

These are comparisons of existing data. A peak in blood does not tell us how much drug reaches bone, how long it stays there or what harms patients might experience.
