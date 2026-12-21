# Does changing ParticleGAN’s settings help predict bone cells?

**We found a fix for part of the error. We still get a better prediction from measured samples.** The model produced too little variation. Restoring how the measurements vary together cut the error for new people from **2.3138 to 1.9771**. Choosing 64 measured examples gave **1.9207**. Lower is better. This check does not change which medicines we would study.

Some groups in training varied in just two independent directions out of eight. Restoring the measured structure helped a lot. We still have few people and some missing sample days.

## What improved and what got worse?

We kept the [same people and training splits](LABELS.md) and ran 24 more fits with [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0). We tested the default recipe at the same model size, training budget and number of predictions. It estimated the average difference between the groups a little better. Its description of the full range of samples got worse.

| How we predicted the people held out | Error in the group difference ↓ | Error for the full distribution ↓ |
| --- | ---: | ---: |
| Use the measurements in each group | 3.2959 | 1.9188 |
| Ignore the group labels | 4.3224 | 2.1519 |
| Previous v21 settings with [corrected labels](LABELS.md) | 3.5314 | 2.2909 |
| Only change how distances are weighted | 3.5800 | 2.3554 |
| Only remove added noise | 3.5431 | 2.2903 |
| **Default v21** with both changes | 3.5137 | 2.3138 |
| Also use the example’s starting points | 3.4066 | 2.2529 |

We measured the average distance from the true group difference and the energy score, which rewards both accuracy and realistic variation. Units are specific to this study. No change beat all nine comparison methods on both errors under the [decision rule](DEFAULT_PLAN.md). We used the last of 3,000 updates, regardless of earlier scores. [Learning curves](defaults/learning.csv) · [Each comparison](defaults/tests.csv)

## Is 64 too few?

For each group, give every method room for just 64 predictions. The selection rule adds one measured example at a time to best represent the training data. Random sampling uses the expected score over all draws. We kept each person’s total weight equal within a group. The two model settings use the same capacity.

| Approach | Error for the full distribution ↓ | GSE225974 separately ↓ |
| --- | ---: | ---: |
| All training measurements, no limit | 1.9188 | 3.5272 |
| 64 random measurements | 1.9420 | 3.5503 |
| 64 selected measurements | 1.9207 | 3.5182 |
| 64 generated points, previous v21 | 2.2909 | 3.8051 |
| 64 generated points, default v21 | 2.3138 | 3.9361 |
| Adjust their spread only | 2.2959 | 3.8583 |
| Adjust their average only | 2.0095 | 3.7031 |
| Adjust both | 1.9931 | 3.6156 |
| Adjust average and how measurements vary together | 1.9771 | 3.6227 |

The default captured **77.7%** of the measured spread on average. We estimated every adjustment from training samples alone. Matching their average forces a tie on the group difference. That cannot qualify as an improvement over the measurements. [8 to 64 examples](defaults/sizes.csv) · [Variation by group](defaults/spread.csv) · [Results for both settings](defaults/changed.csv) · [Which adjustments helped?](defaults/decisions.csv)

## How we checked

This is a retrospective comparison. We knew earlier results. We recorded the [settings plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/72eb22b34d611d78cf2ced55e964a30b50fbc7fc), checked a known difference of 2 (recovered 1.944–2.049) and zero (0.025–0.045), then [saved the models](https://github.com/difflabai/osteoporosis-perturb-gan/commit/dd0cf7586b708e4b68921b977e61b52214e86c28) before scoring. We set the [equal-size rule](https://github.com/difflabai/osteoporosis-perturb-gan/commit/f4a891c1b56cd5bbdd9c7f061978cd68f6ff4505) and later the [variation check](https://github.com/difflabai/osteoporosis-perturb-gan/commit/ae2037a1602c506fb6d4a36f55bdd16b4f6e59ba) before running each follow-up. We report all of them. Seeds, repeated splits and generated rows add no people. None measures drug response.

[Known differences](defaults/controls.csv) · [After scaling](defaults/spread_controls.csv) · [Model checksums](defaults/lock.json) · [Study design](LABEL_PLAN.md)

<details>
<summary>Reproduce the results</summary>

In this directory, use Python 3.11 and [the pinned environment](../requirements-0.19.0.txt). These commands use only published files.

```bash
python -B -m unittest test_recipe_defaults
python -B recipe_lock.py --check lock
python -B recipe_score.py --check
python -B recipe_budget.py --check
python -B recipe_spread.py --check
```

For a full rerun, prepare `CACHE` and `DATA` using [the release instructions](RELEASE.md). Keep all source material and individual data outside the checkout. Each synthetic fit is shared across projects.

```bash
set -e
CONTROL="$(mktemp -d)"
STATS="$(mktemp -d)"
for seed in 22 251; do
  for test in shift null; do
    for arm in v21-mixed geometry plain default example; do
      python -B recipe_fit.py "$CONTROL" "$arm" "$seed" "$test"
    done
    python -B recipe_spread.py --folder "$STATS" --control "$test" --seed "$seed"
  done
done
python -B recipe_lock.py --check controls "$CONTROL"
python -B recipe_spread.py --check --folder "$STATS"
for arm in geometry plain default example; do
  for fold in fold0 fold1 fold2; do
    for seed in 22 251; do
      python -B recipe_lock.py --check train "$CACHE" "$arm" "$fold" "$seed"
    done
  done
done
python -B recipe_lock.py --check lock
for script in recipe_score recipe_budget recipe_spread; do
  python -B "$script.py" "$CACHE" "$DATA" --check
done
```

The size comparison uses expected **squared** error in the group difference so random draws and paired subsets can be checked exactly. The displayed root mean square in [the file](defaults/sizes.csv) differs from the mean distance in the first table. The energy score uses the same definition throughout. See the [size plan](BUDGET_PLAN.md) and [variation plan](SPREAD_PLAN.md).

</details>
