# Fitting each stage separately recovers maturation but misses bone function

**Keep the human erosion measurement ahead of the RNA rank.** Two generators reconstructed almost the entire training gap. The direction they learned put the active losartan metabolite and parent first on the 100 nM panel. The models missed the functional tests, and that exposure is far above the [regimen-specific free estimate](../EVIDENCE.md#why-these-concentrations) for the metabolite. This does not reopen the case for [losartan](../bone_exposure/README.md).

## The prespecified follow-up

The [synthetic check](https://github.com/difflabai/alz-perturb-gan/blob/056542f/research/treatment/current_v17/CONTROL.md) passed with separate generators. We applied the [same recipe and fixed total budget](INDEPENDENT.md) to the original osteoclast training groups while holding out entire donors. This is a diagnostic using known outcomes and previously generated CellGemma responses.

| Source | Score, lower is better | Pooled | Empirical | Alternating | Separate |
| --- | --- | ---: | ---: | ---: | ---: |
| Held GSE246769 donors | Energy | 2.152 | 1.919 | 2.113 | 1.922 |
| Held GSE246769 donors | Contrast error | 4.322 | 3.296 | 4.322 | 3.317 |
| External GSE225974 | Energy | 3.253 | 3.527 | 3.259 | 3.562 |
| External GSE225974 | Contrast error | 4.718 | 5.092 | 4.718 | 5.096 |

The training magnitude was 100–102% of the observed contrast and the two seeds agreed at cosine 0.991–0.997. The new fits beat the alternating model on both measures in all three internal folds but won only one of three against the empirical reference. Both gains over alternating batches reversed on the separate series. [Agreement](independent_agreement.csv) · [Learning](independent_learning.csv) · [Tests](independent_tests.csv)

## What changed in treatment choice?

1. **Bone erosion.** Against the [measured day-nine erosion](../ffar4/README.md), fitting the linear conversion on training donors and predicting held donors gave RMSE 3.52 percentage points, versus 2.70 for the training mean and 3.02 for alternating fits. Squared error rose 70% over the mean, despite lower absolute error (1.98 versus 2.42). The new regression beat the mean after only one of eight donor omissions. Before calibration the score ordered 5/7 within-fold pairs but missed all three donors with the most erosion. [Prediction](independent_erosion_prediction.csv) · [Ordering](independent_erosion_uncalibrated.csv) · [Learning curve](independent_erosion_curves.csv)
2. **Acute GIP response.** Measured changes pointed against the separate fits in 6/8 donors, with mean cosine 0.101 and one-sided sign-flip P 0.098. The empirical contrast had mean 0.106. Cell survival and bone formation remain unmeasured by this score. [All references](independent_gip_maturation.csv)
3. **Known drug class.** CellGemma with separate fits placed risedronate third and zoledronate fourth, recovering two of five bisphosphonates in the first five among 14. The threshold was four. Restricting the comparison to the 310 shared maturation genes also gave 2/5. [Full ranking](independent_bisphosphonate.csv) · [Common genes](independent_gip_ranks.csv) · [Class controls](independent_gip_class.csv)

A lower error for expression would still require a functional readout before prioritizing an inhibitor. Use the [direct bone results and concentration check](../ffar4/README.md) for that decision. The [exposure audit](https://github.com/difflabai/alz-perturb-gan/blob/98f9594/research/treatment/plasma/README.md) also flags raloxifene at the 29 nM laboratory reference. These thresholds qualify a screen and cannot infer fracture reduction.

## Replay

Use [the original data](README.md#replay), [GIP input files](../gip/README.md#replay) and [OSF files](../ffar4/sources.csv). The same environment applies to the two [artificial controls](balance_22.csv) and [second seed](balance_251.csv). Previously saved fits are replayed by default. Use `--train` in a fresh copy without `independent/*.npz` to retrain.

```sh
python -B -m unittest test_condition test_independent test_contrast
python -B mixed_check.py
python -B independent.py "$BONE"
python -B independent_drugs.py "$GIP" "$OSF" "$BONE"
```
