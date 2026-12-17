# Can we spot drugs that slow bone formation?

**We can’t rely on the score to spot a problem with bone formation.** The combined ParticleGAN and CellGemma ranking missed both warnings. One other score found both, but it depended on a single gene.

![The four-gene score found two warnings in five. Dropping CTSK left none. In a different study the full score found one, with 25 warnings among 52 compounds.](../../../docs/wider-tests.svg)

**What changed when we widened the search?** Of 79 test compounds in the epigenetic study, 48 had a matched drug RNA profile. We removed every cell line measured more than twofold from the 3 µM reference. That left 37 test compounds and 52 compounds for training in the signaling study. None had an exact 3 µM RNA measurement. The 3 µM reference belongs to the signaling study. We know the actual formation-test concentration for only a few compounds in the epigenetic study.

A formation warning means alkaline phosphatase per unit DNA at day 14 was at most 70% of control even allowing for reading error. Three compounds had that warning in the full test set. Five had a missing reading. **Every missing reading also had a low cell activity signal.** Two of the three warnings and two missing readings remained among the 37. The combined model missed the two warnings with a quarter, half and all of the training families. Swapping in measured cell profiles also missed both.

## Why the four-gene finding looked convincing

AGK2 and scriptaid came from different chemical families. Their formation readings were 63% and 64% of control. The score that found both used lower inferred activity of ACP5, CTSK, MMP9 and TNFRSF11A. We had selected these genes to study bone breakdown. This screen measured a marker of formation. Suppressing both processes would complicate the interpretation of a promising breakdown result.

* Of 10,000 random four-gene panels matched for mean and spread, 112 found both warnings in five picks. Of 66 single-cell-line omissions that kept all drugs, 60 still found both.
* We tried 19 rankings. Of 595 possible pairs among the 35 compounds with a reading, **111 pairs** would appear together in at least one top five. That is roughly one in five. It is a check on how much we searched, not a probability of patient benefit.
* Removing CTSK lost both warnings. Removing MMP9 lost one. In the other study the four-gene score had almost no agreement with lower marker readings (rank correlation −0.06). All 52 were in different chemical families from the 37. The marker there was read at day 10 and lacks a paired cell activity measurement. These data were used to train other rules and are a retrospective check.

**What would help?** Compare bone breakdown, mineral formation and cell health in the same experiment, with known levels of active drug. We have no new evidence of fracture prevention here.

[Follow-up design](CHALLENGE.md) · [Other study and gene omissions](warning_tests.csv) · [Every drug](warning_ranks.csv) · [Random panels](warning_genes.csv) · [Chance overlap](warning_pairs.csv) · [Cell line omissions](warning_lines.csv)

## How we compared rankings

We used existing results. The new [plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/909449232d97b7a06f5242bd2a4ad2888945479b), [input data](https://github.com/difflabai/osteoporosis-perturb-gan/commit/75a011fa0472bb895ab43e5fb31430edc3e9e3c6) and [predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/50f1abf89001cc25343bfd3f163762091441aa9e) were recorded in separate commits. Each method had five picks from the same 37 compounds in the main comparison. No test compound or close chemical relative could contribute training results to its own prediction.

We combined a [tissue score](../drug_readouts/PLAN.md) with a model that used chemical similarity and Google CellGemma. We compared generated cell profiles from [ParticleGAN 0.18.1](../current_v17/RELEASE.md) with measured profiles, drug text alone in the same model, and simple alternatives. Each model saw the same list of eligible test drugs. The check with a narrower concentration range removes distant cell lines before computing each average. It cannot establish the drug concentration in a person’s tissue.

[Other laboratory](https://doi.org/10.1038/s41598-018-34511-7) · [Signaling study](https://doi.org/10.1186/s13287-018-1068-x) · [Picks and results](slots.csv) · [All outcomes](outcomes.csv) · [Rankings and coverage](results.csv) · [How to reproduce](REPLAY.md)
