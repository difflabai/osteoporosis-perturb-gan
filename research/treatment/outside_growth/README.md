# Which osteoporosis experiments have the clearest data?

**Timing correction, 17 December.** The second lab used several cell health tests with different reading times. [Checking the source records](../cell_readouts/TIMES.md) shows which conclusions still hold. The original archive labels overstated how closely these tests matched.

**2 of the 12 proposed experiments have well documented checks from two labs.** Mebendazole and triclabendazole have the clearest data for planning the next gene tests. Neither has shown it can prevent fractures here. No medicine earned a treatment recommendation.

![2 medicines still need two gene readings each. We changed the levels for one proposal.](../../../docs/paired-checks.svg)

[Find these medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#paired-list) · [All local plans](next.csv) · [All three searches](three_studies.csv) · [How to reproduce this](REPLAY.md)

## What changed?

We started with a lab that measured growth. We found another that checked cell health in several ways. A fall can be a warning about the cells. A steady signal cannot tell us that a drug works or is safe. We looked for two levels that the second lab had tested in the same cells with the same method.

| What we can check | Experiments |
|---|---:|
| Original plans with nearby readings in the second lab at both levels | 1 |
| Same tests and cell lines at both levels | 1 |
| Still works across the blood estimates we checked | 1 |
| If we can also change the two proposed levels | 3 |
| With exact drug identities, sample quality checks and original well records | **2** |

The last two rows allow us to choose compatible levels again. We used the experimental records to pick the levels before looking for a favorable signal. These are exploratory designs. We already knew the overall results. Each still needs **two gene measurements** in the original cell type, before repeats. The cells in the second lab are different from the cells used to study osteoporosis. No test here measured bone strength or fractures.

**The best documented plans are for mebendazole and triclabendazole.** We changed the levels for triclabendazole. Tiagabine has a second check with less documentation.

All 12 original proposals still fit the blood estimates we checked. For mebendazole we could keep both levels. For triclabendazole we could move both lower and use the same two levels as mebendazole.

## What could mislead us?

**Azacitidine still needs caution.** The new lab’s average can hide disagreement among cell lines. At the higher alternate pair, three lines had a low signal at the top reading. The [earlier growth concerns](../growth_panels/README.md) remain.

Sanger did not add a pair under the same growth and cell rules. None of the 33 prediction lists included either of the two best documented medicines in its first ten.

The immune panel covered a pair within the earlier estimate for 10 medicines. Only isoniazid had both measurements near its original gene tests. Its gene result still fell short. These tests did not measure bone loss.

We could check 46 of 161 earlier comparisons with the same tests at both levels. Of these, 27 lacked the original growth data but already missed the gene target. A new cell check cannot change that. We also checked the 9 comparisons where the old analysis used one growth reading for both levels. None of the nine has a second pair with enough of the same cell lines. Gemcitabine illustrates another limit. Its short cell test raised no warning near either level, but an earlier growth test did. We kept the warning.

[All 329 medicines](coverage.csv) · [Same tests](same_tests.csv.gz) · [Each cell line](next_lines.csv) · [Every alternative](menu.csv.gz) · [Model comparison and common results](RESULTS.md)

## Did the models help?

Across the three searches we tested predictions on 659 measurements for 99 medicines. Only one crossed the new lab’s main warning threshold. ParticleGAN’s first ten missed it. None of the 324 measurements within the earlier blood estimate crossed the threshold. **Too few warnings to pick a model.** Neither ParticleGAN nor CellGemma can supply the missing gene measurements.
