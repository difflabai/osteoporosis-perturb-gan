# How well did training profiles recover changes in osteoclast maturation?

**Use the measured group difference as a reference.** Separate ParticleGAN fits recovered 1,055 of 1,426 additions to CellGemma’s top 1,000 source genes across held folds. The direct training difference recovered 1,051. The joint model recovered 0 and reproduced only 0.0% of the length of the measured rank change. Shrinking the direct difference toward zero gave the smallest rank error. None of these measures tests a treatment effect.

Eight contributors have day-nine measurements and five also have day-zero measurements. Comparing days mixes maturation with changes in the donor mix. These cells resorb bone. The downstream assay asks a different question about bone formation. See the [donor split and full RNA results](../current_v17/FULL_RNA.md), the [diagnostic plan](https://github.com/difflabai/copd-perturb-gan/blob/4dc092d/research/treatment/cell_state/RANKS.md) and the [intervention comparison](PROTOCOL.md).

| Estimate | Additions predicted | Also observed | Relative length | Cosine | Rank error | Error after mean shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No change | 0 | 0 | 0.000 | – | 1.0000 | 1.0000 |
| Training mean difference | 1389 | 1051 | 0.977 | 0.820 | 0.3753 | 0.3768 |
| Training difference with shrinkage | 1311 | 1012 | 0.936 | 0.820 | 0.3695 | 0.3708 |
| Mean in eight components | 1384 | 1050 | 0.977 | 0.820 | 0.3758 | 0.3772 |
| Components with shrinkage | 1318 | 1015 | 0.940 | 0.820 | 0.3701 | 0.3714 |
| Joint ParticleGAN | 0 | 0 | 0.000 | -0.012 | 1.0000 | 1.0000 |
| Separate ParticleGAN fits | 1405 | 1055 | 0.983 | 0.819 | 0.3797 | 0.3813 |

An addition is a gene that enters a top-1,000 list in the second group relative to the first in the **same fold**. Counts sum across folds and can repeat a gene. Donors enter only one held fold. The other quantities are averages across folds with equal weights. Length compares the norms of predicted and measured changes. Rank error is mean squared error divided by the error from predicting no change. A value below one means better prediction. The last column uses the second gene list in the prompt after adding the fixed Tahoe average change.

[Fold data](ranks.csv) · [Pooled prompt differences](states.csv) · [Code](https://github.com/difflabai/copd-perturb-gan/blob/4dc092d/research/treatment/cell_state/ranks.py) · [Tests](https://github.com/difflabai/copd-perturb-gan/blob/4dc092d/research/treatment/cell_state/test_ranks.py)

To reproduce, run from the COPD treatment branch’s `research/treatment/cell_state` directory using the same model revision as [the prompt comparison](PROTOCOL.md), the current project's repository root and its [reconstruction data](../current_v17/README.md).

```sh
python -B -m unittest test_ranks
python -B ranks.py "$PROJECT_ROOT" "$DATA_ROOT"
```
