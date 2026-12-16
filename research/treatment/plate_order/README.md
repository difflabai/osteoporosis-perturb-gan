# Could a model find repeat gene changes in the bone study?

**Yes. Google’s CellGemma found all four lower-level signals in ten choices.** Three came with low growth. The fourth had no growth reading. Two ParticleGAN runs found two and three. These results give no new reason to expect fewer fractures.

![Lab repeats agreed on the order 68% of the time at the high level and 59% at lower levels. Regression matched the high-level order 58% of the time. ParticleGAN matched 53% and 55%.](../../../docs/order.svg)

We paired medicines tested at the same level on the same lab plates. We asked which drug moved gene activity further in the direction we wanted. The first row shows how often the plates agreed with each other. The other rows show how often a model matched the lab. **A larger gene change can reflect harm.**

## What did the ten choices buy us?

We trained ParticleGAN to propose ways to combine 16 scores so we could rank two drugs tested side by side. We gave each method the same medicines and ten choices. A signal had to clear the [gene threshold](../individual_wells/cutoffs.csv) on the first plate and again on the other plates taken together. The lower test uses each drug’s highest repeated concentration in the lower panel. This is a check on the models. Drug levels can exceed the blood estimates.

| Repeat signals in ten picks | High level · 158 drugs | Lower levels · 158 drugs |
|---|---:|---:|
| ParticleGAN 1 | 1 | 2 |
| ParticleGAN 2 | 1 | 3 |
| Average of other cells | 1 | 1 |
| Regression | 2 | 3 |

At 10 µM, both ParticleGAN lists found azacitidine. [Growth tests disagreed](../growth_panels/README.md). A model using responses in one other cell type, PC3, found five of the eleven repeat signals. Four had growth warnings. None of the eleven cleared the check against the smaller positive blood estimate. For azacitidine, one estimate covered 10 µM and another did not.

**Why the four lower-level signals stop here**

| CellGemma pick | At the selected lower level |
|---|---|
| Colchicine | Low growth. The gene test used over 300 times the blood estimate. |
| Tirbanibulin | Low growth. The blood estimate does not cover that level. |
| Duvelisib | No growth reading. The blood estimate does not cover that level. |
| Pralatrexate | Within the estimate. Growth nearby was 21% of control. |

**Pralatrexate** also cleared the gene test at 0.37 and 1.11 µM. Both relied on **one** growth result at 0.625 µM. Counting that result twice would overstate the evidence. Both [missed a second bone comparison](../individual_wells/README.md). This CellGemma model used the drug’s representation alongside the known 10 µM reading. Three other lists also found all four.

[All methods and counts](yield.csv) · [Drug results at the selected levels](selected.csv) · [Every measured lower level](levels.csv)

## Where is the comparison still weak?

* At 10 µM we matched **156 of 158** medicines with at least one partner. The two drugs had to come from different chemical families and share at least two plates. The 1,053 comparisons used 145 chemical families and 40 lab plates. A drug gets equal weight however many partners it has. These are repeat measurements of cells. They add no new people.
* The order repeated **68%** of the time, with a 95% interval of 60–75% when varying the weight of whole chemical families. At lower levels, we could match 157 medicines. None of the pairs at 10 µM let us check whether the order would hold if both compounds moved to different positions on a plate. For 38 medicines with a matched partner at lower levels within blood estimates and adequate growth nearby, lab agreement was 55% (34–74%).
* Removing other cell measurements gave 50.8% and 52.1% agreement at 10 µM. Keeping them gave 53.4% and 55.3%. With measured cell profiles in place of generated ones, agreement was 53.3% and 55.4%. Neither run beat regression. Against either regression or the simple average of other cells, the paired uncertainty intervals for the two ParticleGAN runs included zero at 10 µM.
* We also tested 92 previously ranked compounds outside our product lists. The two new ParticleGAN lists each found zero repeat signals. There was no reliable gain in repeat hits across the comparisons.

## Are two drug levels backed by two growth tests?

Of 1,018 lower gene measurements with repeats, **346 for 87 medicines** were within our estimates of free drug in blood. 162 had adequate growth recorded nearby. Those matches used only **103** different drug and growth-level combinations.

As an extra check, we examined all pairs at least twofold apart. 31 medicines had a pair with two different nearby growth readings at or above the minimum. Requiring both growth levels to be within the blood estimate and at least twofold apart left 29. Requiring each growth test to be within a factor of 1.25 of its gene test left **13**. No pair backed by two different adequate growth readings also met the repeat gene target twice.

[Check the growth matches](shared_growth.csv) · [Counts](growth_counts.json) · [Model comparisons](orders.csv) · [How we tested it](REPLAY.md)

**What would help next?** This test can identify changes in gene activity. To learn whether one could help bone, we would need evidence of less bone breakdown with viable cells and maintained bone formation, then evidence about fractures and harms.

[Full medicine search](../../../README.md) · [What the original 33 rankings found](../shared_tests/README.md)
