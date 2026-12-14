# Extended neural training for osteoporosis research

**The network trained directly on the energy score had the lowest final error in both cohorts.** We trained ParticleGAN, a variational autoencoder (VAE) and an energy-trained multilayer perceptron (MLP) for 40,000 updates per fit. The comparison includes two BMD groups and two seeds per family, for 12 completed fits and 480,000 updates. The [protocol](../../protocols/long_training.md) fixed the endpoint and evaluation cohorts before training.

## Predicting the distribution of blood-monocyte profiles

Each fit saw 32 people in its BMD stratum. Each generator produced 512 profiles on the same 32-probe panel. The energy score measures the distance between a held-out person's expression profile and the predicted distribution while accounting for dispersion. Lower is better. Values below average the two fits for each person and then average people in that cohort. The external cohort differs in population, array platform and age distribution.

| Neural generator | Development holdout, 16 people | External cohort, 26 people |
| --- | ---: | ---: |
| Energy-trained MLP | **4.090** | **8.303** |
| Variational autoencoder | 4.177 | 8.412 |
| ParticleGAN, native EMPF | 6.514 | 9.569 |

Relative to the VAE, the energy-trained MLP reduced the external score by 0.109 (paired 95% bootstrap interval 0.078–0.142). Relative to ParticleGAN, it reduced the score by 1.266 (0.998–1.525). The intervals resample people within BMD strata and condition on the fitted networks. The panel, two seeds and two cohorts limit generalization. These are bulk blood profiles from people with higher and lower BMD. [Individual scores](energy_by_person.csv) · [Paired comparisons](paired_differences.csv)

## What changed with longer training?

![Held-out errors for the generators and osteoclast networks across checkpoints](learning_curves.png)

- **Energy-trained MLP.** Held-out energy improved from 4.169 at 300 updates to 4.090 at 40,000. Most of the improvement was present by 5,000 (4.092). The 20,000-to-40,000 difference was −0.009 (95% interval −0.035 to 0.018).
- **ParticleGAN.** Held-out energy went from 4.638 at 300 updates on the long schedule, through 5.180 at 20,000, to 6.514 at 40,000. The largest late failure occurred in the low-BMD seed-29 fit, which finished at 10.245 with 33.2% of generated coordinates outside the possible percentile-rank range. All four final ParticleGAN fits had higher development error than their matched energy-trained MLPs.
- **VAE.** Held-out energy was 4.061 at 1,000 updates and 4.177 at 40,000. The external study evaluated only the prespecified 40,000-update endpoint. The early development minimum has no external score in this experiment.

The energy-trained MLP directly optimizes a sample estimate of the primary metric. Other metrics give a more qualified result. The VAE produced 3.7% invalid rank coordinates across its four final fits, compared with 6.9% for the energy-trained MLP and 17.6% for ParticleGAN. The VAE also had slightly smaller external variance error. All scores used raw outputs. On external donors, supplying the correct BMD group improved the MLP's mean energy score by 0.101 over supplying the opposite group. The corresponding improvement for the VAE was 0.089 and the ParticleGAN difference was −0.064. [Checkpoint curves](learning_curves.csv) · [Per-seed and per-group diagnostics](diagnostics.csv) · [BMD group comparison](group_specificity.csv)

Use the energy-trained MLP as the neural reference when comparing new generators on this metric. Its invalid ranks require attention before using individual synthetic profiles as biological inputs. Longer training here evaluates profile generation. The CellGemma drug hypotheses still depend on measurements of drug response.

## Supervised networks

**Osteoclast maturation.** We completed 48 donor-held-out fits (two network architectures, eight folds and three seeds). At 100 updates, the hidden-layer network's mean squared error was 0.08734 and the linear network's was 0.09631. At 1,000 updates the values were 0.08717 and 0.08712. At 20,000 they were 0.08718 and 0.08717. Each model receives only four culture-day indicators. Both learned essentially the same day-specific expression means. [Training and held-out errors](maturation/summary.csv)

**BMD classification.** Raising the shallow network's L-BFGS iteration ceiling from 1,000 to 10,000 reproduced its individual predictions to numerical precision. It converged in 22–51 iterations. The deeper network converged in 35–91. There were no convergence warnings. Their development AUROCs were 0.792 and 0.777, respectively. Both reached 0.536 externally. In the external population both assigned every participant a low-BMD probability below 0.026, including all 12 lower-BMD participants. The solver ceiling does not explain this transfer failure. [Solver diagnostics](bmd_classification/solver.csv) · [Individual predictions](bmd_classification/predictions.csv)

## Reproduction

All 84 generator checkpoints retain optimizer and random-stream state. The verification command checks exact update counts during rescoring, recreates updates 301–1,000 for each generator family, and checks saved supervised predictions against raw cohort data. The development holdout and external cohort had previously been examined in the shorter pilot. The longer experiment used the same data to isolate duration and model choice. Evaluation on additional independent people remains open. [Commands and environment](../../STUDY_GUIDE.md#extended-neural-training)
