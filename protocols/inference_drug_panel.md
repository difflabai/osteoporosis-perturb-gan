# Rank the marketed panel from model inference

Frozen before generating or scoring new draws. The original 14-drug and four-drug checks and the subsequent literature discussion were already known. Use the entire pre-existing panel and fresh model draws. Treat literature, approved indications and candidate roles as unavailable to the ranking and decision code.

## Question

Which drugs consistently produce a predicted RNA shift opposing the observed maturation of human osteoclast cultures? The decision is whether to spend a blinded cell-assay slot. The two RNA datasets describe untreated maturation. ParticleGAN models bulk monocytes by BMD group and has no drug input.

## Matched inference

Use the frozen CellGemma E4B checkpoint and the original prompt and concentration for all 14 drugs. Run each with the discovery day-9 and the second OC-like source profiles used in the earlier experiments. Add two copies of one identical untreated prompt (drug name none, no SMILES, 0 uM) per source and seed to estimate how much reversal the model predicts without a drug. These are computational controls. For both sources use the same order, eight fresh seeds (211, 223, 227, 229, 233, 239, 241, 251), two batches of eight, and temperature 0.7. Place control copies eight positions apart, vary the order across seeds so each drug occupies each within-batch position once. Keep the matched seed and batch streams across sources. Extend the token cap to 512 and retain the 256-token prefix as a length sensitivity. Preserve all predictions and prompt hashes.

## Scoring and selection

Cross both sources with both observed maturation signatures, using the intersection of measured protein-coding genes to make comparisons possible. Use the earlier mean of negative predicted gene sign times measured maturation change. For each seed and each of the four source/signature combinations, subtract the mean of the two untreated scores. Rank the 14 mean adjusted scores within each combination. An assay candidate must place in the top three in all four combinations, beat the untreated mean in at least six of eight seeds in every combination, and have at least 10 matched genes in every full-length readout including controls. Require Spearman correlation at least 0.50 between rankings estimated from the first four versus last four seeds in each combination. Set a two-drug retest budget. Order qualifiers and descriptive runners-up by worst of the four ranks, then mean rank, then drug name. Report failures, the untreated response, and how far the leading drugs clear the controls. The 4 combinations reuse sources and draws and are not independent replications.

Check the first 256 tokens and the learned day-9 minus day-0 direction from our existing 24 donor-held-out, 20,000-update tanh networks. For this sensitivity average predictions for each gene present in at least six of eight fold-specific panels, using each fold equally. Record overlap. Neither sensitivity can promote a failing drug. Also cross-score the archived runs for the four drugs with both earlier source profiles to describe the first screen's reversal. The old runs confound seeds/order with source, while the fresh runs match them. This follow-up tests reproducibility of the model output. An efficacy claim requires an actual treatment response.
