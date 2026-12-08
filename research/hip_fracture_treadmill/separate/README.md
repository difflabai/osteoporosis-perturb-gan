# Does a model for each rehabilitation arm help select projected targets?

**Separate models offered projected targets to 26 of 70 participants, but the trial leaves the walking benefit uncertain.** At the ten-point threshold, the estimated gain in documented independence was +3.1 percentage points versus ordinary treadmill for everyone (approximate 95% interval −14.6 to +20.7). The original shared model recommended ordinary treadmill for all 70. These results provide no reliable basis for allocating the equipment by this rule. [Individual offers](offer_comparison.csv) · [Decision estimates](policy_values.csv)

![Differences in predicted independence and evaluated treatment offers for 70 randomized participants](walking_offers.png)

| Approach | Projected-target offers / 70 | Brier error ↓ | Estimated gain vs ordinary treadmill for all, percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| Shared ParticleGAN | 0 | 0.219 | 0.0, same assignments |
| Separate ParticleGANs | 26 | 0.221 | +3.1 (−14.6 to +20.7) |
| Training-arm rates | 24 | 0.250 | −17.3 (−42.0 to +7.4) |
| Logistic regression | 16 | 0.253 | −2.0 (−17.0 to +12.9) |

The new predicted gain from projected targets ranged from −78.3 to +62.2 percentage points, versus −0.10 to +0.24 for the shared model. The two separate-model seeds agreed on 68 of 70 offers and each recommended targets to 27 people. The average of their probabilities crossed the threshold for 26. Their individual Brier errors were 0.210 and 0.235. Widening the predicted differences produced almost no change in accuracy for the program participants actually received. [Held-out scores](model_scores.csv) · [Seed and checkpoint sensitivity](seed_scores.csv)

## Who supplied the evidence?

Seventy patients in a hip-fracture rehabilitation trial were randomized to projected stepping targets, ordinary treadmill or usual physiotherapy. Their clinical data and the parent scores had already been examined. We applied a model change from an ALZ positive control where separate networks recovered a known arm difference. Thirty-six new fits used the original participant-held-out folds, training-only preprocessing, two ALZ settings and two seeds. All twelve combinations of fold, setting and seed had a separately trained generator for each of the three assignments. Both models used the current ParticleGAN 0.16.2 Unified v17 formulation and identical nearest-quarter probability estimation. On the final checkpoint the separate approach used 3,000 updates per arm, or 9,000 across three networks. [Frozen comparison](PROTOCOL.md) · [ALZ control experiment](https://github.com/difflabai/alz-perturb-gan/pull/142) · [Participant workbook](https://doi.org/10.6084/m9.figshare.c.3653957_D2.v1)

We evaluated each fixed offer using the original one-third assignment probabilities and cross-fitted logistic adjustment. Compared with projected targets for everyone, the separate-model rule estimated a +19.9-point gain (−11.1 to +51.0). Neither fixed-program comparison had a positive lower interval bound. Intervals use twelve enrollment groups and treat offers as fixed. Sensitivity analyses retain the unadjusted inverse-probability estimate and vary the missing outcomes. Within the two prescribed settings, all 18 paired archives matched array for array. The rule missed the parent advancement criteria. [Methods and uncertainty](../README.md) · [All thresholds and missing-outcome sensitivity](policy_values.csv)

The outcome is independent level-ground walking documented four weeks after a six-week rehabilitation program. Nineteen people lacked that assessment. In the trial, 15/24 assigned projected targets and 16/23 assigned ordinary treadmill had documented independence. These counts leave the effect of adding targets uncertain. The trial supplies no subsequent-fracture comparison. [Original trial](https://doi.org/10.1186/s12877-016-0388-x) · [Full clinical outcomes](../README.md)

## Replay

Run from the parent directory in its pinned training environment. The original shared model and baseline forecasts use the parent commands. [Training and study records](../README.md)

```bash
for fold in 0 1 2; do
  for arm in conventional adaptability usual; do
    for setting in primary challenger; do
      for seed in 22 251; do
        python -B fit.py "$fold" "$setting" "$seed" --arm "$arm"
      done
    done
  done
done
python -B forecast.py --separate
python -B score.py --separate
python -B separate/compare.py
python -B separate/figure.py
```
