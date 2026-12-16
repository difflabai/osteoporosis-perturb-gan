# Which missing tests could change the answer for osteoporosis?

**12 medicines have growth data we could reuse.** We still need two gene readings for each, 24 in all before repeats. We moved 3 of the proposed pairs to lower levels. **No new medicine passed.**

[The 12 comparisons](comparisons.csv) · [What’s missing for all 168](gaps.csv) · [Find a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#needed) · [Reproduce](REPLAY.md)

**Bortezomib and secnidazole were the only two with a favorable first reading in range.** Three other [growth screens](../growth_panels/README.md) raised warnings for bortezomib. Secnidazole had one plate at the promising level and missed the second bone check. With [five extra readings](../individual_wells/README.md), the pair we would use changed and missed the target.

None of the 12 new comparisons has the same two growth measurements in two different screens. A second cell growth check would make the gene results easier to interpret.

## Would one more reading help?

We asked what could change if every new reading turned out well. We kept the old measurements and used the same rule to select two levels. The higher level is the highest available within the estimated blood limit. The lower one is the highest at or below half the first.

| What the published gene data let us do | Medicines |
|---|---:|
| Need to verify the drug form first | 1 |
| Need a positive lower estimate for free drug in blood | 40 |
| Need two new readings even to form a pair | 85 |
| One would complete the pair but the existing reading missed | 40 |
| One could give a favorable gene result if the new reading passed | 2 |
| **Still open** | **168** |

For the 40 misses, changing both levels is possible in principle. Those two fresh readings would still need checking for repeatability and cell growth. A missing measurement stays missing. These calculations do not tell us that a drug failed in people.

## Could we have missed a better pair?

We tried every pair at least twofold apart, even ones that skip failed readings. We also went back to the underlying lab samples. Both summaries use the same experiment. They are not independent replications.

| Open cases with verified identities | Published profiles | Individual samples |
|---|---:|---:|
| Pairs we checked, including levels above the blood limit | 3,703 | 5,934 |
| Both levels met the gene target with the original reference and ParticleGAN | 52 | 56 |
| Also met the original growth check | 0 | 1 |
| Met the gene target twice within a recorded limit, even using the more favorable estimate | 0 | 0 |

137 of the 167 medicines in this check had a blood estimate or an upper bound. The rest have no verified estimate here. With the individual samples, nine pairs agreed across all their plates. All nine had growth warnings. A separate pair for thioguanine lacked a blood estimate, failed the second bone check and did not agree across plates. [Every medicine](windows.csv) · [Pairs that looked promising in at least one check](sensitivity.csv)

## How we chose the 12 comparisons

Of the 23 earlier plans without a growth warning nearby, 21 kept the original pair. The selection changed for secnidazole. For chlorambucil a proposed level was too close to one already measured.

We looked for two growth measurements from the same screen at levels that would be selected with either version of the gene data. Both must fit the other blood estimates we have and still fit if we halve the lowest active estimate. We checked nearby growth warnings and set aside pairs that skip a failed gene reading. That last check took out ruxolitinib. The resulting list is for planning measurements. It ranks neither clinical benefit nor safety.

Across the three projects, the [64 comparisons](cross_project.csv) cover 51 medicines. Eleven could use the same pair of levels in more than one project. **5 of those eleven** are in this study. Each cell type still needs its own measurements.

### Can we tell which model was better?

**No.** 4 of these 12 were in at least one of the 33 top tens. Dabrafenib and riociguat appear on both CellGemma lists based on gene profiles. Neither of the two main ParticleGAN lists put any of these 12 in its first ten. A place in a list is a prediction. There are no measured outcomes for the new pairs. [What each model is missing](methods.csv)

[Earlier plans](planned.csv) · [All alternatives](options.csv) · [Reasons by medicine](same_pair.csv) · [Exact minimum counts](minimum.csv) · [Methods and limits](REPLAY.md)
