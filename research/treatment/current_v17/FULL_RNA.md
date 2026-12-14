# Reconstructing the full expression change in osteoclast maturation

**Keep a simple measured reference.** At the locked final step, separate ParticleGAN fits had 1.3% higher mean squared error than the strongest baseline across 19,482 genes. On genes outside each fold’s 256-gene panel, error was 1.2% higher. Neither generator passed the [test fixed in advance](RECONSTRUCTION.md). [Agonist test](../ffar4/model/PROTOCOL.md)

## How the models compared

We used eight donors with day-nine RNA, five also measured at baseline. Intermediate stages contributed to the reconstruction fit for training donors. The stage difference can include donor composition. These group comparisons measure disease or maturation. Treatment response requires a separate observation.

| Method | All genes, MSE | Outside panel, MSE | Cosine | AUC |
| --- | ---: | ---: | ---: | ---: |
| Direct mean | 0.024338 | 0.018422 | 0.876 | 1.000 |
| Direct with shrinkage | 0.024400 | 0.018403 | 0.876 | 1.000 |
| Mean in eight components | 0.024312 | 0.018396 | 0.876 | 1.000 |
| Components with shrinkage | 0.024405 | 0.018395 | 0.876 | 1.000 |
| Zero | 0.097347 | 0.060230 | – | 0.500 |
| Conditional generator | 0.097349 | 0.060231 | -0.318 | 0.333 |
| Separate generators | 0.024637 | 0.018613 | 0.875 | 1.000 |

MSE measures squared error of the group contrast per gene in this study's expression units. Absolute values cannot be compared across tissues. Cosine and AUC use all genes. AUC gives the fraction of held case–reference or late–early pairs ordered by the dot product with the predicted contrast, with half credit for ties. Each metric averages over folds. We compared to the best of five prespecified simple alternatives separately for each set of genes. This is a stringent descriptive comparison on the same folds. It does not validate choosing the best baseline on future cohorts.

A high cosine and perfect separation of the two observed stages are possible here even for a simple empirical rule. Neither shows that a molecule would preserve formation or limit erosion.

## What changed in the calculation

A score that maps 256 genes into standardized components is useful for projection. To predict changes in the original gene units we fitted the reverse map, including genes outside that panel, using only training rows. We reconstructed each contrast without rescaling it to unit length. A weak predicted difference therefore stays small. Held subjects never determined the gene list or the mapping. The two model seeds were averaged before scoring. The shrinkage control estimated noise from training donors, including within-person covariance when stages were paired. It kept a fraction between zero and one of the original mean change. See [all folds](recon_folds.csv), [all checkpoints](recon_summary.csv) and [group directions](recon_vectors.csv.gz).

## Replay

Use the GSE246769 count and series files from the [model replay](README.md). Use the [pinned environment](../requirements.txt) including ParticleGAN 0.18.0 and the ALZ Unified v17 settings. The code checks the training hashes and replays both types of generator. The default verifies the released tables. Add `--write` to regenerate them.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B reconstruct.py /path/to/data
python -B -m unittest test_reconstruct
```
