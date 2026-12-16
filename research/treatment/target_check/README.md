# Does a protein match help us find a drug for osteoporosis?

**We found the same two signals with a simple average.** One ParticleGAN list found both alpelisib and azacitidine. Their gene changes repeated without a growth warning at this one level. The other list, which needed a numerical fix, found neither.

The alpelisib test was above our blood estimate. For azacitidine, the answer still depends on which blood study we use.

**What we can check now.** We were missing a fair comparison for 168 medicines. We found measurements of how 70 of them interact with a protein they act on. For 7, reports agreed closely enough for us to compare them with our blood estimates. One of the three with a repeat test cleared the gene cutoff twice. Sunitinib raised a growth warning. A protein measurement can flag an implausible experiment. It cannot tell us how the drug changes cells or whether it improves fractures or everyday mobility.

![Of 168 unresolved drugs, 70 had a measurement on the same protein, 42 had binding constants from at least two reports, and 7 met our stricter blood and source checks.](../../../docs/protein.svg)

[Find a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#proteinstable) · [Counts](reach.csv) · [Every measurement](measures.csv.gz) · [Sources](documents.csv)

## Could the protein data predict missing tests?

We tried two ways to learn from other drugs and cells. First we looked at how other drugs acting on the same protein had performed. Then we used published gene readings from cells where that protein’s activity had been changed. A drug can act on several proteins. A change in a protein’s activity may affect a cell differently from a drug.

* We had that second kind of evidence for **76 of 168** incomplete comparisons. We kept those results separate from measurements of the actual medicine.
* To check the idea, we hid the drug readings for **158 medicines** with repeated tests at the same concentration, 10 µM. We could match 30 to a training drug with the same protein and direction. We had other-cell data for 75. The earlier results were public, so this is a retrospective check.
* Each method got ten choices. A change had to clear our gene cutoff on the first plate and again on the rest combined. Overall, **11 repeated**. Of those, 8 had a growth warning, 1 lacked a growth result and 2 had no warning. One concentration cannot pass our two-level test.

**ParticleGAN did not improve the shortlist.** We asked it to combine 16 clues including our trained models, Google’s CellGemma and the new evidence. The first search with protein data found two repeat signals. The best earlier list found five, counting growth warnings too. The comparison without protein data failed for seed 22 and the search with it failed for seed 251. Separate higher precision replays filled in both comparisons. Swapping generated inputs for measured ones kept 19 of 20 places across the two runs. Removing the four new clues while keeping the weights kept 12. Neither change lost a repeat signal.

**Next decision.** Resolve why the azacitidine blood estimates differ before ordering more gene tests for it.

<details>
<summary>Which methods found repeat results?</summary>

| Ten picks per method | Repeated | No warning | Warning | Growth unknown | Squared error |
|---|---:|---:|---:|---:|---:|
| Earlier ParticleGAN repeat | 1 | 1 | 0 | 0 | 0.003424 |
| Original Regression without ParticleGAN | 3 | 2 | 1 | 0 | — |
| Ridge all | 1 | 1 | 0 | 0 | 0.003346 |
| Ridge coverage | 1 | 0 | 1 | 0 | 0.003405 |
| Ridge original | 2 | 1 | 1 | 0 | 0.00329 |
| Supplement Earlier ParticleGAN | 1 | 0 | 1 | 0 | 0.003443 |
| Supplement Target ParticleGAN repeat | 0 | 0 | 0 | 0 | 0.003456 |
| Target ParticleGAN | 2 | 2 | 0 | 0 | 0.003382 |
| Target uniform | 2 | 2 | 0 | 0 | 0.003365 |

The last column is the mean squared error on all 158 readings combined across plates. Earlier rankings lacked comparable calibrated predictions. “Original” refers to the earlier study. “Earlier ParticleGAN” fits a fresh search with the original 12 inputs. “Target” adds four protein features. “Repeat” denotes the second seed. A retry reverses the order of the training examples after a numerical error. “Supplement” denotes a separate [numerical check](NUMERICS.md). The primary comparison keeps its failures. In both runs the measured replacements and omitted features yielded the same repeat count as their paired full model.

The simpler regression with all 16 clues found 1 repeats. With 12 it found 2. Its mean squared error went up by 0.0000555 (95% family resampling interval -0.0001479 to 0.0002776). Of 200 trials with shuffled protein links, 134 found as many or more repeats than the full regression. See [the learning curve](curve.csv) and [the shuffled results](negative.csv).

[All primary results](performance.csv) · [Paired checks](contrasts.csv) · [Separate replays](supplement_performance.csv) · [Which picks changed](completed.csv) · [Measurements](evidence.csv)

</details>

## What counts as a match?

We matched the exact medicine and its recorded human protein. 64 had a binding constant. Of those, 42 had the same kind of measurement in at least two documents. For 25 medicines, some of those readings differed at least tenfold. A drug can have both a consistent and a disputed match at different proteins.

We kept a link if the action had a known direction, at least two reports agreed within a factor of ten, and even our lower estimate of the free peak in blood reached the largest report value. We took the median within each document first. The same link had to qualify using only journal publications and, separately, only the exact parent form of the drug. Two reports can reuse a laboratory or a dataset. The blood comparison cannot establish how much drug reaches the tissue. [What each filter changes](coverage.csv) · [By protein](potency.csv)

Our [earlier plans](plan_check.csv) would reuse growth data at two levels for 5 medicines. None had a consistent binding comparison supported by two documents at both proposed levels. These gaps remain open.

[Study plan](PLAN.md) · [Model rules](MODELS.md) · [Reproduce this report](REPLAY.md) · [What the main search found](../../../README.md)
