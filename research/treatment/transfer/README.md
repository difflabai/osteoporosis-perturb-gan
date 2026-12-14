# Positive density results cannot validate the ranking

**Require fracture, tolerability and negative controls in a new comparison.** With alendronic acid and raloxifene as references, the linked ranking chose odanacatib and risedronic acid. The structural fingerprint chose ibandronic and zoledronic acids. The [zoledronic acid comparison](../trial_effects/TRIALS.md) was the only one here with a fracture endpoint. The other three measured density.

All four met their specified statistical criterion. No hit rate or average precision can distinguish these models. The [larger odanacatib study](https://pubmed.ncbi.nlm.nih.gov/31676222/) found excess stroke risk despite reduced fractures. Neither reference compound is in the candidate set. Both references, risedronic and ibandronic acids were in the earlier neuronal assay training data. Removing candidate overlaps leaves two candidates for two slots. Removing reference-target matches leaves only one for two slots.

## Same patient outcomes, same budget

[Lists committed before results download](https://github.com/difflabai/osteoporosis-perturb-gan/blob/baf472e/research/rounds/2026-12-12-pretrained/picks.json) · [Protocol](PROTOCOL.md) · [Pairwise scores](pair_scores.csv) · [Drug ranks](ranks.csv)

| Method | Verified hits | Unknown | Hits averaging ties | Average precision |
|---|---:|---:|---:|---:|
| Linked networks | 2 | 0 | 2.00 | 1.000 |
| Use the measured disease profile instead | 2 | 0 | 2.00 | 1.000 |
| ChemBERTa and the tau networks | 2 | 0 | 2.00 | 1.000 |
| CellGemma with separate ParticleGAN | 2 | 0 | 2.00 | 1.000 |
| CellGemma with reference cells | 2 | 0 | 2.00 | 1.000 |
| CellGemma before cell input | 2 | 0 | 2.00 | 1.000 |
| Morgan fingerprint | 2 | 0 | 2.00 | 1.000 |
| Shared target and action | 2 | 0 | 2.00 | 1.000 |
| Generated RNA reversal with separate ParticleGAN | 2 | 0 | 2.00 | 1.000 |

Hit counts use two choices and a fixed order for ties. The fourth column instead divides credit equally at a tie. Average precision uses only resolved outcomes. [The full comparison](comparison.csv) includes the other baselines and the range of paired hit differences under all assignments of unresolved outcomes. The same unknown always receives the same value for both methods. Rows labeled strict sensitivity apply the initial cognitive direction or omit the Bayesian verdict from known results, where relevant. [The linked ranking did not qualify for expansion](decision.csv). This assessment reuses the trial outcomes. It cannot be counted as a new clinical sample.

## What is being transferred?

The [forward pass](forward.py) reads the last CellGemma prompt state, before any output sampling, given the molecular structure, name, constant model concentration and gene ranks. It also captures a control before the cell input. Each vector is compared with its no-compound counterpart. [The chemistry code](chemical.py) adds a pretrained ChemBERTa representation and hidden layers of three neuronal tau and viability networks. We combine ranks within each reference and take the better of the two reference scores. The weights were fixed. No model was updated using clinical outcomes. Similarity to a treatment cannot establish direction, tolerable exposure or net benefit.

The released tokenizer for ChemBERTa failed to preserve the complete molecular notation for 1 of 6 molecules including references. Across all projects this affected 22 of 37 inputs. The [explicit parser](chemical.py) kept whole atom symbols and stereochemical annotations, with zero unknown tokens here. We checked that the original tau predictions are reproduced by the reused network layers.

[Inputs](trial_inputs.csv) · [Chemical checks](chemistry.csv) · [Target and action controls](mechanisms.csv) · [Token hashes](contexts.csv) · [Model details](environment.json) · [Reproduce](../trial_effects/REPLAY.md)
