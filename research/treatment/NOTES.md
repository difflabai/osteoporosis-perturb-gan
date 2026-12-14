# Osteoporosis treatment study notes

[What to test next](README.md) · [Project overview](../../README.md) · [Data and methods](EVIDENCE.md)

**Give fracture prevention priority over changes in density.** In [eight placebo comparisons](trial_effects/README.md), all three vertebral fracture endpoints and all five density endpoints favored treatment. This panel cannot tell a model from random selection. [The linked networks](transfer/README.md) ranked odanacatib first despite the separate evidence of excess stroke risk. The zoledronic acid comparison in men has a measured fracture benefit.

[Trial results and serious event counts](trial_effects/TRIALS.md) · [Populations and exposures](trial_effects/populations.csv) · [Model comparison](transfer/comparison.csv)

[Japan’s minodronate trial](human_use/README.md) found fewer new vertebral fractures in women with prior fractures. It provides a useful comparator. Two associated RNA signals tracked cell maturation but missed measured erosion.

In a [separate denosumab trial](biopsy/DENOSUMAB.md), markers of both breakdown and formation fell in 24 of 24 treated women. Our broad maturation model had difficulty detecting the treatment in biopsies. Use targeted controls for both processes.

## What can a cell screen add?

The [linked networks](mechanisms/README.md) and a [search over 16 preferences](feedback/README.md) did not reliably distinguish a marker change from loss of viable cells. A lower warning count with generated inputs reversed on [41 more chemical parents](feedback/extension/README.md). Two perfect five-compound lists from a simpler search also proved unreliable. Retain explicit checks of both processes.

[Learning from the same screen](feedback/within/README.md) led one controller to four hits missed by regression in five slots. Two simpler pairings tied the best ten-slot result. [RG-108 and DMOG](feedback/within/FUNCTION.md) have mixed evidence on mineral formation and bone strength.

With [apremilast](pde4/README.md), reported reductions in a marrow osteoclast marker coincided with larger reductions in total cell counts. The [investigator note](pde4/share.md) asks for matched values. A [separate comparison in human biopsies](biopsy/ESTRADIOL.md) found a six-marker score more informative than the broad model.

## Earlier follow-up priorities

**Test the bisphosphonate response model in an unselected cohort before using it to prioritize follow-up.** For drug discovery, start by resolving the TUG-891 concentration. These results cannot tell an individual which treatment will prevent a fracture.

[Replication request and figure](pharmacogenetics/share.md) · [Questions about outcome labels](pharmacogenetics/clarification.md) · [Fracture analysis](fractures/README.md)

[A check of human targets](human_targets/README.md) recovered SPP1 with both ParticleGAN and measured RNA. It gave no basis for choosing an FFAR4 dose.

## What could change care?

A [six-variant model](pharmacogenetics/README.md) trained in the other country distinguished large spine density losses from large gains during treatment in 201 selected women. Its AUROC was 0.777 in Belarus and 0.803 in Lithuania. In both countries the predicted share losing density differed from the observed rate by about 15 percentage points. The prespecified clinical and genetic model missed its target. Osteoclast RNA weights made prediction worse.

[Simulating 68 follow-up slots](https://github.com/difflabai/alz-perturb-gan/blob/4b8bd4b/research/treatment/monitoring/README.md), the six-variant logistic model reached 47 of the 79 large losses. ParticleGAN 0.18.0 reached 41. The same cohort supplied the earlier estimates. This exercise cannot establish that an extra visit changes fracture risk.

Keep both prediction equations fixed. Include small changes, measure persistence and scan precision, and compare like drugs and follow-up periods. Choosing between treatments requires fracture outcomes, an alternative treatment and harms. The [study in 12 treated women](bp_response/share.md) illustrates how sequencing depth can appear predictive.

[Across 11 drugs](fractures/share.md), 24-month hip density differences predicted vertebral fracture effects better than the mean in development. Refitted intervals included a tie. In [seven follow-up trials](fractures/FOLLOWUP.md) with mixed scan sites and times, drug class did better. Adding predicted osteoclast RNA failed the primary test. These trials overlap [earlier work](https://github.com/difflabai/osteoporosis-perturb-gan/pull/21).

## Which compound is worth comparing?

For [TUG-891](ffar4/README.md), measured erosion fell in all five pairs by **39.2% on average**. [The reported concentrations conflict](ffar4/clarification.md). Resolve the units before any comparison with related compounds. Require less erosion in independent human donors at verified exposure, alongside viable mature cells and preserved formation. Lower RNA or fewer cells alone cannot establish that effect.

In [four probes compared at 10 µM](ffar4/model/README.md), ParticleGAN plus CellGemma picked TUG-891. It had the least erosion, but the separate osteoclast viability signal was only **42.7%** of vehicle. Keep 4-CMTB as a comparator. The ranking failed two of six pairs and changed when we removed one seed.

## What did ML add?

* [SPP1 increased during maturation](human_targets/cells/README.md) in two culture series. The five-gene ParticleGAN score doubled the squared error of the mean for actual erosion in eight donors.
* In [one exposure series](genistein/model/share.md), CellGemma matched a concentration in its own repeats 10 times out of 12 and in measured RNA once out of four.

* The [ParticleGAN maturation score](ffar4/README.md) increased squared error for measured erosion by 25% over the training mean. [Separate fits](current_v17/FULL_RNA.md) also missed the best expression baseline.
* [Eight compounds had higher ALP despite low MTS](morphology/share.md). Check the formation marker together with the cells that produce it.
* In the [cell-profile comparison](cell_state/README.md), a secondary ParticleGAN and CellGemma ranking found two of three low-ALP warnings. Using measured cells matched it. Adding structure to the model found none. [RNA comparison](lincs/README.md) · [Held donor ranks](cell_state/GENES.md)

[Full evidence and replay](EVIDENCE.md) · [Shared sources](EVIDENCE.md#where-the-evidence-overlaps) · [Earlier reports by commit](previous.csv) · [Scoring rules](../PROTOCOL.md)
