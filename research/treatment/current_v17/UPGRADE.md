# Did a better model of cell maturation improve the bone study?

**It learned the change, but a direct average did better on new donors.** Keep the existing treatment decisions. No new drug qualified for a test on the strength of this model.

The training study contained day 9 samples from eight people and day 0 samples from five. We held all stages from one person together. The comparison includes differences between people where a day is missing. The independent study GSE225974 had eight blood cell samples and eight samples of osteoclast-like cells. We did not assume pairing.

## First we checked that the model could learn a known answer

We [updated to ParticleGAN 0.19.0](RELEASE.md). With a known difference of 2 between two sets of artificial observations, the new default recipe, Unified v21, recovered **2.06 and 2.01** when we trained a separate model for each group. With identical groups, the estimates fell to 0.10 and 0.13. Alternating groups through a shared model recovered just 0.27 and 0.20 of the intended 2. Only separate fits met the [control requirements](https://github.com/difflabai/osteoporosis-perturb-gan/blob/ecdf049145954199a8ea143ac79fcd883ef18f0d/research/treatment/current_v17/UPGRADE_PLAN.md). [All control results](v21_controls.csv)

## Next we checked the fit to the training donors

A value near 100% means the model learned the size of the difference in the training data. Direction agreement is a cosine. A score of 1 means the same direction, 0 means perpendicular and −1 means opposite. Two training runs used different random seeds.

| Model | Size recovered | Agreement with training direction | Agreement between runs |
| --- | ---: | ---: | ---: |
| v17, alternating groups | 0.005% | −0.074 | 0.323 |
| v17, separate models | 100.9% | 0.998 | 0.995 |
| v21, separate models | 100.0% | 0.998 | 0.996 |

## Did the prediction hold up in other people?

**Donors held out of training**

| Source of the prediction | Error in the group difference ↓ | Error across cells ↓ | Direction agreement ↑ |
| --- | ---: | ---: | ---: |
| Training donors by group | 3.296 | 1.919 | 0.647 |
| Same distribution for both groups | 4.322 | 2.152 | — |
| v17, alternating groups | 4.322 | 2.113 | −0.203 |
| v17, separate models | 3.317 | 1.922 | 0.643 |
| v21, separate models | 3.328 | 1.927 | 0.639 |

**Independent samples from GSE225974**

| Source of the prediction | Error in the group difference ↓ | Error across cells ↓ | Direction agreement ↑ |
| --- | ---: | ---: | ---: |
| Training donors by group | 5.092 | 3.527 | 0.186 |
| Same distribution for both groups | 4.718 | 3.253 | — |
| v17, alternating groups | 4.718 | 3.259 | 0.273 |
| v17, separate models | 5.096 | 3.562 | 0.189 |
| v21, separate models | 5.123 | 3.547 | 0.175 |

On independent samples the direction agreed only weakly with the measured change. Even using the same prediction for both groups did better on both error measures there. This study tests a stage of cell development. Establishing a treatment effect needs direct measurements of bone breakdown and formation.

The first error is the distance between predicted and observed differences in the eight fitted coordinates. The second is an energy score for the cell profiles. Smaller errors are better. The pooled baseline predicts zero difference, which has no direction. We gave donors equal weight within each group, weighted the groups equally, averaged the two training runs per split, then averaged the three splits.

We used the same 3,000 updates in each comparison. With separate networks each received 1,500 updates. Both needed the correct group label in the penalty. The shared network and separate networks have different numbers of parameters. We checked the earlier [v17 comparison](SEPARATE.md) against its archived scores. This is a retrospective study. We knew the earlier results, then [saved all six new predictions](https://github.com/difflabai/osteoporosis-perturb-gan/tree/b5714b5e25e179e587df49b0b262749e5ef670ad/research/treatment/current_v17/v21) before calculating their scores. We required lower average error on both measures against each of four alternatives, wins in a majority of splits on each measure and no reversal in an independent study where available. The model fell short. We stopped before a new drug ranking with this reference.

[All splits](v21/scores.csv) · [Training checkpoints](v21/learning.csv) · [Direction by split](v21/agreement.csv) · [Which tests passed](v21/tests.csv) · [Scoring code](score_v21.py)

## Reproduce the result

From this directory, use the [environment and private cache instructions](RELEASE.md). The first two commands need only the published files. For the last two commands, prepare the `current_v17` splits as in the release check. To reproduce the same control scores, use the specified CPU environment.

```sh
python -B fit_v21.py --lock --check
python -B -m unittest test_upgrade
python -B control_v21.py "$CACHE/control" --check
python -B fit_v21.py --cache "$CACHE" --lock --check
python -B score_v21.py "$CACHE" "$DATA" --check
```
