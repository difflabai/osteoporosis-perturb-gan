# Ranking existing drugs from osteoclast inference

**No drug earned a blinded resorption-assay slot under the rule frozen before this run.** The panel rankings were repeatable within each combination of source and signature (split-half Spearman 0.565 to 0.842), and every primary projection matched at least 154 measured genes. Across combinations, no drug stayed in the top three or beat the untreated mean in at least six of eight draws everywhere. On the day-9 profile scored against the independent signature, all 14 drugs averaged below the untreated prompts. A relative rank of first or second in that comparison is compatible with zero benefit on this RNA endpoint. [Decision](decision.json) · [Full ranking](ranking.csv) · [Repeatability](repeatability.csv)

## What the inference suggests

| Drug | Day 9, paired signature | Day 9, independent signature | OC-like, paired signature | OC-like, independent signature | Fewest draws above untreated in any column |
| --- | ---: | ---: | ---: | ---: | ---: |
| Losartan | 1 | 2 | 3 | 9 | 2/8 |
| Pravastatin | 3 | 3 | 6 | 6 | 2/8 |
| Raloxifene | 8 | 1 | 9 | 1 | 4/8 |
| Zoledronic acid | 2 | 14 | 1 | 10 | 0/8 |
| Telmisartan | 12 | 8 | 10 | 7 | 2/8 |

**Losartan gave the clearest discovery-cohort signal.** Its mean rank across the four primary comparisons was 3.75, the best of the panel. The separate neural trajectory readout placed it first and second on the two input profiles. On the paired observed signature, its mean margins above untreated were +0.314 and +0.142. On the independent signature they were −0.013 and +0.040. The networks learned from the discovery cohort, so their agreement sharpens that hypothesis without independently validating the drug. Pravastatin had the best worst-case rank (6) and also fell below untreated in the day-9/independent comparison. [Ranks, margins and draw counts](by_context.csv)

**The losartan prediction makes a specific molecular claim that could be tested.** The model emitted a negative MMP9 residual in 14 of 16 losartan generations across both inputs, compared with 1 of 32 untreated generations. MMP9 increased during maturation in both datasets, by +5.16 and +1.02 in log-normalized expression units. CCL2 also received a negative residual in 14 of 16 losartan generations, but its measured maturation change was +0.73 in the paired cohort and −3.18 in the independent cohort. The same predicted response can therefore move a drug's score in opposite directions. These frequencies count signed genes in model text. No drug-treated cells were measured. [Gene contributions, signs and untreated counts](gene_contributions.csv)

**The scoring signature changed the ordering more than changing the input did.** With the same model outputs, switching the signature gave rank correlations of 0.103 and −0.015 across the 14 drugs for the day-9 and OC-like sources. Keeping the signature fixed and changing the input gave correlations of 0.521 and 0.473. Raloxifene led both independent-signature rankings. Zoledronic acid placed first and second for the paired signature. Telmisartan placed seventh to twelfth throughout. [Context comparisons](context_comparisons.csv)

![Four ranks per compound and minimum number of draws exceeding the untreated predictions](ranks.png)

**Output length affects some descriptive ranks.** Losartan ranked 1, 1, 3 and 9 at the 256-token prefix, versus 1, 2, 3 and 9 at the full readout, in the table's column order. Pravastatin ranked 7, 5, 7 and 7 at the prefix. Of the 256 new responses, 251 reached the extended 512-token cap. All scores use the emitted leading signed residual genes and assign no effect size to a gene sign. [Full and prefix projections](by_context.csv)

## What was measured

Google CellGemma E4B predicted signed transcriptional responses to the project's frozen 14-drug panel at a nominal 1 µM. Each drug was tested with two untreated source profiles, the average day-9 osteoclast culture and the average OC-like culture. In each case, we compared the predicted response with two measured RNA changes, day 9 minus day 0 in five paired donors, and OC-like cultures minus mixed PBMCs in the second cohort. Reversing either change yields a positive score. The second change includes cell-composition differences. Both projections used the same 18,448 genes measured in both datasets. [Decision rule frozen before the new draws](../../protocols/inference_drug_panel.md)

Two identical untreated prompts in different batch positions estimated the reversal the model predicts in the absence of a named drug. The reported margin subtracts their average from the drug's score in the same seed, profile and signature. This controls for a generic predicted shift in this prompt format. An untreated prompt can itself be imperfect, and the rank alone forces a winner even if every margin is small. The eight matched model seeds estimate generation variability. They supply no additional donors. The four source/signature combinations reuse the same two sets of model outputs. [All raw predictions](generations/) · [Untreated scores](untreated.csv) · [Individual projections](draw_scores.csv)

The drug names, structures and frozen pretrained weights were available to inference. No indication, clinical result or literature score entered the ranking or selection code. The 14-drug panel was originally assembled with three established controls, and earlier project outputs were already known. ParticleGAN has a BMD condition and no drug input. The separate neural sensitivity projects CellGemma responses onto the learned day-9 minus day-0 output of 24 existing 20,000-update networks. It includes 483 genes shared across at least six donor-held-out folds and both cohorts. That sensitivity uses the discovery cohort again. [Per-gene signatures](signatures.csv) · [Scoring implementation](../../scripts/score_inference_panel.py)

## Why the earlier losartan and telmisartan answers differed

Using the archived four-drug follow-up generations, changing only the scoring signature moved losartan from losing to telmisartan in all four draws to beating it in three of four. The mean losartan-minus-telmisartan difference changed from −0.039 with the independent signature to +0.049 with the paired discovery signature. For the original day-9 source, losartan led in both draws under either signature. These are recalculations over the common gene universe. The new experiment fixes seed, drug order and within-batch position across input profiles and crosses both signatures on each generated text. [Archived crossover projections](archived_cross_scores.csv)
