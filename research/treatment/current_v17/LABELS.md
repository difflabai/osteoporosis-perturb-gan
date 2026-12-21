# Can one network learn how bone cells change?

**We fixed a training problem. A simple average still predicted new samples better.** Both versions of ParticleGAN can now learn much of the difference as cells mature. We still need to measure how much bone they break down and how much new bone forms before choosing a drug.

The first study included samples on day 9 from eight people and day 0 from five. We kept every sample from each person together. Some people lacked a day, so part of this comparison reflects differences between people. The second study, [GSE225974](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225974), contributed eight blood cell samples and eight samples of osteoclast-like cells. We did not assume those samples were paired.

## What we changed

The previous shared model learned almost none of a known difference. The [ParticleGAN 0.19.0 guide](https://github.com/HyperGAN/ParticleGAN/blob/v0.19.0/docs/api.md#gantrainer) points users who need group labels to the [component example](https://github.com/HyperGAN/ParticleGAN/blob/v0.19.0/examples/pytorch_loop.py). We used those components in [our training loop](label_fit.py). We kept the ALZ network, training budget and both random seeds.

The same starting point in the model can be drawn for **both groups** in one batch. That happened to 10 of 36 and 11 of 41 distinct points in the first mixed batches. We now carry the group on each draw through generation, scoring and the penalty. We also changed how the two networks share a draw and how the starting points are updated. The comparison with the earlier trainer measures those changes together.

## Can it recover a difference we put in?

We asked it to recover a difference of **2** and then **0**. Both runs had to pass both tests. The earlier [default v21 shared model](UPGRADE.md) recovered only 0.27 and 0.20 on the first test.

| New training loop | Target 2, run 1 | Target 2, run 2 | Target 0, run 1 | Target 0, run 2 |
| --- | ---: | ---: | ---: | ---: |
| New v17, alternating | 2.030 | 1.994 | 0.075 | 0.045 |
| New v17, mixed | 1.984 | 1.915 | 0.052 | 0.028 |
| New v21, alternating | 2.160 | 2.107 | 0.105 | 0.108 |
| New v21, mixed | 1.992 | 1.977 | 0.060 | 0.022 |

All four combinations passed. Within the new loop, alternating groups also worked. Mixing both groups on each update improved the error in the known difference in both v21 runs. Only one v17 run improved. [Every control](labels/controls.csv) · [Change by recipe](labels/change.csv)

## Did it learn the real training data?

The size column is the model’s estimate of the group difference divided by the measured size. A perfect match gives 100%. Direction measures how well two changes line up. A value of 1 means the same direction, 0 means perpendicular and −1 means opposite.

| Model | Size learned | Direction vs training | Agreement between runs |
| --- | ---: | ---: | ---: |
| Original v17, alternating | <0.1% | −0.074 | 0.323 |
| Separate v17 models | 100.9% | 0.998 | 0.995 |
| Separate v21 models | 100.0% | 0.998 | 0.996 |
| New v17, alternating | 107.5% | 0.923 | 0.978 |
| New v17, mixed | 113.6% | 0.876 | 0.979 |
| New v21, alternating | 107.3% | 0.929 | 0.982 |
| New v21, mixed | 112.0% | 0.884 | 0.956 |

## What happened with new people?

On new donors in the first study the measured average had a group error of **3.30**. The default recipe with mixed groups gave **3.53**. In the second study, assuming no difference gave the lowest errors. Cell maturation here is a reference for the [bone erosion test](SEPARATE.md). It cannot tell us whether a drug prevents fractures.

Smaller errors are better. The first error measures distance from the observed difference between group averages. The second uses the energy score to judge how well the whole predicted distribution matches the observations. Both give each group equal weight and each person equal weight within a group. A prediction of no difference has no direction. Compare errors within the same table.

**People left out of training**

| Prediction | Group error ↓ | Distribution error ↓ | Direction ↑ |
| --- | ---: | ---: | ---: |
| Measured group averages | 3.296 | 1.919 | 0.647 |
| Same prediction for both groups | 4.322 | 2.152 | — |
| Original v17, alternating | 4.322 | 2.113 | −0.203 |
| Separate v17 models | 3.317 | 1.922 | 0.643 |
| Separate v21 models | 3.328 | 1.927 | 0.639 |
| New v17, alternating | 3.720 | 2.151 | 0.543 |
| New v17, mixed | 3.561 | 2.321 | 0.551 |
| New v21, alternating | 3.534 | 2.073 | 0.593 |
| New v21, mixed | 3.531 | 2.291 | 0.554 |

**Samples from GSE225974**

| Prediction | Group error ↓ | Distribution error ↓ | Direction ↑ |
| --- | ---: | ---: | ---: |
| Measured group averages | 5.092 | 3.527 | 0.186 |
| Same prediction for both groups | 4.718 | 3.253 | — |
| Original v17, alternating | 4.718 | 3.259 | 0.273 |
| Separate v17 models | 5.096 | 3.562 | 0.189 |
| Separate v21 models | 5.123 | 3.547 | 0.175 |
| New v17, alternating | 5.205 | 3.691 | 0.180 |
| New v17, mixed | 5.262 | 3.910 | 0.188 |
| New v21, alternating | 5.239 | 3.689 | 0.169 |
| New v21, mixed | 5.140 | 3.805 | 0.221 |

We [set the decision rule](https://github.com/difflabai/osteoporosis-perturb-gan/blob/e69051b6cff55996849ab501e891c198725d2bed/research/treatment/current_v17/LABEL_PLAN.md), [checked the controls](https://github.com/difflabai/osteoporosis-perturb-gan/tree/66399aaa70dc47f281fc471622cb1ab81f6e60e5/research/treatment/current_v17/labels) and [saved all 24 fits](https://github.com/difflabai/osteoporosis-perturb-gan/tree/90fbf7850b7736d811be54744a7d7f56dffd5a7e/research/treatment/current_v17/labels) before scoring the new predictions. The earlier results were already known. Each new method had to improve both errors against all five alternatives on average and on at least two of three held-out splits. We also required lower mean errors in the second study where available. None passed. We used the 3,000-update result throughout. The seeds and splits are repeated checks on the same people.

[Training fit](labels/agreement.csv) · [Every score](labels/scores.csv) · [Earlier checkpoints](labels/learning.csv) · [All decisions](labels/tests.csv) · [Treatment report](../README.md)

[What changed with the release defaults?](DEFAULTS.md)

## Reproduce the check

Use Python 3.11 and the [pinned environment](../requirements-0.19.0.txt) in this directory. The first two commands need only the published files. For refitting use the [release instructions](RELEASE.md) to set `CACHE` and `DATA` and prepare the same private donor splits. Choose a fresh folder outside the repository for `CONTROL`.

```sh
python -B label_lock.py --lock --check
python -B -m unittest test_labels test_upgrade
for arm in v17-alternating v17-mixed v21-alternating v21-mixed
do
  for seed in 22 251
  do
    python -B label_control.py "$CONTROL" --arm "$arm" --seed "$seed"
  done
done
python -B label_control.py "$CONTROL" --collect --check
for arm in v17-alternating v17-mixed v21-alternating v21-mixed
do
  for seed in 22 251
  do
    python -B label_lock.py --cache "$CACHE" --arm "$arm" --seed "$seed" --check
  done
done
python -B label_score.py "$CACHE" "$DATA" --check
```
