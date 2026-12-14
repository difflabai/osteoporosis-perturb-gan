# The genetics screen recovered SPP1 but did not settle the erosion question

**The two releases agree on SPP1.** In the [repeat genetics check](VINTAGES.md), five genes qualified both times. None had an approval flag without an existing osteoporosis program in this category. SPP1 still needs evidence that changing its activity helps preserve bone.

The [functional check](cells/README.md) distinguished a repeatable SPP1 increase during maturation from a failed prediction of bone erosion. A five-gene ParticleGAN score doubled the squared error of the training average in eight donors.

**Keep the [TUG-891 concentration check](../ffar4/clarification.md) first.** SPP1 ranked first with the separate ParticleGAN model. The measured mean and the joint fit also recovered it. It is one target, even though eleven credible sets met the threshold and several studies reused participants. The signal does not identify the direction of an intervention or show fracture prevention.

## What changes for bone treatment research?

- **FFAR4, FFAR1, FFAR2, GPR84 and GPR35** had no direct qualifying genetic record. We also found no qualifying result for these five in the separate postmenopausal, hip fracture and site-specific density checks. Neither this result nor an RNA score can choose a dose or distinguish lower resorption from cell loss.
- **TNFSF11**, the RANKL gene, appears in both rounds. Nine direct credible sets cleared 0.5, with a maximum of 0.909. That count does not represent nine independent cohorts. The strongest reported spine and femoral-neck density scores exceeded 0.96. Keep those separate from fractures. The [fracture analysis](../fractures/TRIALS.md) examines outcomes in treated people.
- **SOST and FDPS** have direct approval records here, yet neither had a qualifying direct genetic hit. The maximum SOST score was 0.234 and FDPS had no direct record in this dataset. GIPR had neither. These examples show why using this cutoff to exclude drug programs can mislead.
- **No further repurposing lead** met the combination of the genetics screen, a named mechanism with at least one approval flag somewhere and no direct clinical record. The phase 2 or later hits for the main combined list were ESR1, TNFSF11, CTSK and DPP4. A registry or approval flag can describe the use of a drug as a comparator.

The Google list found SPP1 and CCR1. CCR1 came from an ICD-coded study, which the deliberately narrow text check omits. That exclusion illustrates sensitivity to vocabulary. There is no evidence here that the ICD code is erroneous.

## Did the models choose better targets?

**Neither primary test passed the [decision rule](PROTOCOL.md).** Each list had 20 distinct genes among 872 eligible targets. We replayed the [full RNA contrasts](../current_v17/FULL_RNA.md) from ParticleGAN 0.18.0, using the same ALZ Unified v17 settings. The Google comparator used the magnitude of each gene’s predicted response in the original CellGemma panel after blank correction. The ranking cannot establish that a drug binds a particular protein.

| [Genetic evidence](risk_scores.csv) | Hits with score ≥ 0.5 | Hits at ≥ 0.8 | Average precision at 0.5 |
| --- | ---: | ---: | ---: |
| Separate ParticleGAN | 1 | 1 | 0.151 |
| Measured expression change | 1 | [1](risk_strict_scores.csv) | 0.151 |

The joint model retrieved 1 and Google retrieved 2 at 0.5. A uniform draw would average 0.16 given 7 qualifying targets. We [froze these lists](https://github.com/difflabai/osteoporosis-perturb-gan/commit/1013f70) before opening the disease genetics rows. The [source audit](source_traits.csv.gz) traces every match to a study, variant and phenotype. No qualifying burden test surfaced among these eligible genes. The evidence table and source studies can have different quality flags. We retain the source flags.

**After seeing the results**, we also [kept the lists fixed](narrow_scores.csv) and required a plain disease name, a single disease mapping and positive case and control counts. This retained 5 qualifying targets overall and 1 on the primary list. This sensitivity analysis excludes useful subtypes and coded diagnoses too. Even a plain name can include indirect phenotypes.

| [Clinical development](clinical_scores.csv) | Phase 2 or later | Approvals alone |
| --- | ---: | ---: |
| Separate ParticleGAN plus genetics | 4 | 2 |
| Genetics alone | 4 | 4 |

A uniform draw would average 0.41 given 18 qualifying targets. Measured change plus genetics retrieved 4. Drug count alone retrieved 1. Average precision was 0.093 for the primary and 0.086 for drug count. Only 10 eligible targets had [approval records](clinical_strict_scores.csv). We [froze these lists](https://github.com/difflabai/osteoporosis-perturb-gan/commit/56d1fb2) before opening the [clinical rows](clinical_evidence.csv.gz). Mechanism and clinical data can overlap. A stopped, negative or comparator program can still count. The [follow-up filter](investigate.csv) excluded targets with any matching clinical record, even phase 1 or unknown. It required a named drug ID with an approval flag somewhere.

[All primary and comparator predictions](combined.csv.gz) · [Genetic selections](risk_selected.csv) · [Clinical selections](clinical_selected.csv) · [Lead coverage](genetic_coverage.csv) · [Narrow check](narrow_coverage.csv) · [Shared code and reproduction instructions in COPD PR 120](https://github.com/difflabai/copd-perturb-gan/pull/120)
