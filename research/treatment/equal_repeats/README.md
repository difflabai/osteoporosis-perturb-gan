# Would repeating the lab tests help with osteoporosis?

**115 of 168 incomplete comparisons need at least one new drug level.** For 13 others we could fill in the repeats without changing levels. Every reading we have at those levels missed the gene target. We found no new candidate for bone strength or fracture risk.

![Of 168 incomplete comparisons, 81 need two new levels, 34 need a second level, 13 need repeats and 40 need a blood or identity check.](../../../docs/repeat-cost.svg)

[Look up the medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#repeat-cost) · [Download the missing tests](medicines.csv) · [Original results](../parent_levels/current.csv)

**Mebendazole and triclabendazole still need gene readings at two new levels.** We have [growth checks from two labs](../outside_growth/README.md) to help interpret the results. We’d still need evidence that bone breakdown slows while bone formation continues.

## How much work is missing?

We counted individual lab plates at 24 hours, including usable samples that were missing from the original combined data. Each medicine needs readings at two amounts that fit our estimate of free drug in blood. The lower amount must be at most half the higher one. Here we asked for two plates per level.

| What’s missing | Medicines |
|---|---:|
| Two new levels | 81 |
| A second level, including some that also need a repeat | 34 |
| Repeats at levels already tested | 13 |
| A blood measurement | 26 |
| A positive lower estimate, where we only have a range starting at zero | 13 |
| A check of which form of the drug was tested | 1 |
| Total | **168** |

Vemurafenib is one plate short under the current estimate. The three readings we have at those levels all missed. Other blood estimates change the levels, so that repeat alone could not settle the earlier comparison.

For the 128 with a usable estimate and verified identity, full coverage would require **at least 422 additional drug readings**. That’s 196 new levels measured twice and 30 repeat readings at existing levels. One lab plate can carry many readings. We didn’t count controls, failed tests, cell growth or checks in different donors. This is a minimum for coverage, not a proposal to run every test.

## Did anything hold up in range?

Across all 329 medicines, 174 had two suitable levels in individual samples. 92 had repeats at both. In 80 cases we could check both levels on at least two of the same plates. Pralatrexate met the gene target on both plates at both selected levels. The higher level had a growth warning. The lower level failed the independent bone pattern. Two other lower readings shared a single growth check and both missed the second pattern. The two plates came from one project. [Why this matters](../individual_wells/README.md)

Azacitidine remains a separate, mixed result. At the two levels selected here, none of the three plates at either level cleared this gene threshold. The earlier study used a different way to combine the data. [Growth tests also disagreed](../outside_growth/README.md).

[All individual results](testing.csv) · [Every pair with two hits per level](all_signals.csv) · [How we counted](REPLAY.md)

## How often did a hit repeat?

At a common high concentration of 10 µM, we had between two and 11 plates per drug. We gave each medicine the same weight and tried every way to draw two different plates. When the first plate met the target, the second did so **75% of the time**. The 95% range across chemical families was 54–88%. This high level can exceed the amount in blood.

| Same amount in the same cell type | Medicines | How often a positive repeated |
|---|---:|---:|
| Any two plates | 158 | 75% |
| Any two plates, limiting the list to drugs in more than one project | 16 | 42% |
| Same list, drawing from different projects | 16 | 32% |

Only one drug had a hit in at least two projects. A project code groups experiments in the same archive. It doesn’t establish independent labs or donors. The 95% range for the last row was 0–67%. We can’t tell how much changing projects affected agreement.

For 85 medicines we could hold a third plate aside. When the average gene pattern of the first two passed, the third passed 57% of the time. When both passed separately, the third passed 56% of the time. Both rates depend on which medicines were tested.

## Did ParticleGAN help?

**We wouldn’t change the ranking method.** We trained on 184 other compounds. Each method chose ten medicines from the same 158. The main score averages the weaker reading from two plates. A higher number is better. A double hit means both plates met the target. The expected count averages over every way of choosing two plates per medicine.

Both ParticleGAN runs picked alpelisib, azacitidine and crizotinib, each with at least two positive plates. The first two had a clear result in the original growth test. The 10 µM gene reading was above the blood estimate for both. Crizotinib had a growth warning. Both runs picked exactly the same medicines as when we replaced the generated inputs with the measured versions at the same weights.

| How we chose ten | Weaker score | Expected double hits |
|---|---:|---:|
| ParticleGAN, run 1 | 0.0182 | 1.43 |
| ParticleGAN, run 2 | 0.0382 | 1.43 |
| Regression | 0.0579 | 2.43 |
| Model using PC3 cells | 0.0695 | 3.23 |

The PC3 model selected six medicines with two positive plates somewhere in the archive. Five raised growth warnings. The weaker ParticleGAN result was 0.0513 below the strongest comparison. The 95% range for the difference ran from −0.1124 to −0.0203.

The drug readings, training data and comparison scores are historical. We kept the original decision for every medicine. The experiment can compare predictions about gene activity, not effects on people.

[All 50 methods](methods.csv) · [Ten picks per method](picks.csv) · [What repeated](confirmation.csv) · [Plan](PLAN.md) · [Reproduce the checks](REPLAY.md)
