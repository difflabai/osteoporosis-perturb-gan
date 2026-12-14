# TPPU and osteoclast formation

**Keep the direct human [erosion comparison](../ffar4/README.md) ahead of TPPU.** In a [mouse study](https://doi.org/10.1016/j.jpet.2026.103835) the eight marker means at 0.1 µM were all lower, with a median reduction of 66%. We estimated about **5% fewer TRAP-positive cells**. The first tested concentration meeting our 25% count threshold with preserved metabolic signal was 10 µM, a hundred times the nominal input to the prediction. The study did not directly measure erosion. There is no inference of reduced human fractures.

[Question for the authors](share.md) · [Rules fixed before reading graph heights](PROTOCOL.md) · [Why TPPU came up](https://github.com/difflabai/alz-perturb-gan/blob/fc01873/research/treatment/ephx2/EXTENDED.md)

![Eight markers and counts in mouse cell cultures at three concentrations and the directions of two human-profile predictions.](response.png)

## What the mouse study measured

These are approximate ratios of published means from Martins and colleagues, Figures 1 and 2. Expression was measured at 24 and 72 hours, the MTT metabolic readout on day three, and differentiation on day five. A lower early RNA mean can coexist with a similar later cell count. Both may change with cell composition. No individual culture trajectory is available. The figure legends state six animals per group with two biological replicates. We do not know which observations share an animal.

| Nominal TPPU | TRAP-positive count | Reduction from vehicle | Range from moving bar tops | MTT relative to stimulated vehicle | Median marker reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| Vehicle | 55.9 | – | – | 100% | – |
| 0.1 µM | 53.2 | 4.7% | 3.4–6.0% | 97% | 66% |
| 1 µM | 43.2 | 22.6% | 21.4–23.8% | 96% | 83% |
| 10 µM | 29.6 | 47.0% | 45.9–48.0% | 104% | 89% |

We moved the measured and control bar tops independently by two pixels with fixed axes. The ranges describe reading precision only. The original letters on panel E distinguish 10 µM from vehicle. The viability plot also shows 5 and 100, with the latter at roughly 71% of stimulated vehicle. MTT does not resolve viable osteoclast number or toxicity in people. Panel F starts near 56% suppression in the vehicle group and reaches 76% at 10 µM. Its denominator needs clarification. We used the count in E for the threshold. The dose labels in Figure 1 include an extra volume unit. We used µM following the prose, the images in D and Figure 2. [Bar readings](height.csv) · [Axes](calibration.csv) · [Relative effects](effect.csv) · [Thresholds](cell_check.csv)

## Did a drug-specific prediction help?

The [frozen masked outputs](https://github.com/difflabai/alz-perturb-gan/commit/fc01873) use Google CellGemma E4B and the same two human profiles as our [ParticleGAN 0.18.0 Unified v17 analysis](../current_v17/README.md). We knew the authors reported decreases before comparing the actual signs and magnitudes. The constant decrease rule reflects this prior. The question is how much the predictions add.

At **0.1 µM** and the 8,192-token cap, CellGemma's average signed vector got **seven of eight** mouse directions right. The original short response gave a nonzero change only for MMP9. The two longer profiles individually got four and five of eight right. MMP9 itself had opposite signs in the two. Dropping each seed left five or six matching signs in the average. EPHX2 had zero predicted residual in both profiles and both lengths despite lower measured RNA in the two Figure 2J readings. A zero here indicates no decoded contrast, which gives no evidence about expression of the target in a treated sample. [Expression in human cells](../ffar4/expression.csv) · [Changes](responses.csv) · [Coverage](coverage.csv)

| Prediction at 0.1 µM | Signs out of 8 | Cosine with relative changes |
| --- | ---: | ---: |
| Equal decrease | 8 | +0.974 |
| Opposite of measured human maturation | 5 | +0.672 |
| Empirical projection | 5 | +0.672 |
| Separate generators | 5 | +0.672 |
| Conditional generator | 1 | −0.703 |
| TPPU, 320 tokens | 1 | +0.473 |
| TPPU, 8,192 tokens | 7 | +0.628 |
| Matched weak control CHEMBL2336735, 8,192 tokens | 2 | −0.583 |

TPPU beat its matched control, but two other predictions fit at least as well on cosine, EC5026 (+0.644) and a different weak control (+0.654). We have no measured outcomes for those exposures in this study. Log ratios slightly favored TPPU over the direct reference (+0.749 vs +0.743), still below a constant decrease (+0.913). No 0.1 µM comparison beat all required controls. Predictions in human cells and a small mouse marker set differ in species, timing, assay and gene selection. A decrease in a marker or cell count is insufficient to prioritize a drug for fracture prevention.

[All models and doses](alignment.csv) · [Omissions and gates](decision.csv) · [Human baselines](baseline.csv)

## Reproduce

Use the [pinned environment](../requirements.txt) and original images from [the author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169322/). Keep the images outside the repository. Set `NEURON` to the [Alzheimer’s checkout](https://github.com/difflabai/alz-perturb-gan/pull/166) including commit `fc01873`, `AIRWAY` to the [COPD checkout](https://github.com/difflabai/copd-perturb-gan/pull/120) and `SEH` to a local data directory. The decoding command also uses the [locked model snapshot](../genistein/model/README.md) and the previously published RNA vectors. No GPU is required for the replay.

```sh
cd research/treatment/ephx2
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$SEH"
curl -fsSL https://cdn.ncbi.nlm.nih.gov/pmc/blobs/17fc/13267943/e65e921316f3/nihms-2171129-f0001.jpg -o "$SEH/plate1.jpg"
curl -fsSL https://cdn.ncbi.nlm.nih.gov/pmc/blobs/17fc/13267943/220548b81cc1/nihms-2171129-f0002.jpg -o "$SEH/plate2.jpg"
python -B bars.py "$SEH"
python -B agreement.py "$NEURON" "$AIRWAY" --decode
python -B figure.py
python -B -m unittest test_tppu
```

Each script verifies saved results unless passed `--write`. Without `--decode` the second command uses the saved contrasts. Each panel has local search boxes for horizontal edges near the hand-identified labels. The calibration fits pixel position to the printed ticks, separately above and below axis breaks in 2B and 2I. The maximum tick residual is under two pixels. The lowest-dose bars for TRAF6 and MMP9 sit just above the break, requiring short extrapolations below the lowest upper labels. For 10 µM the CTSK and MMP9 height ranges reach zero. We omit that log comparison. Every comparison to higher doses uses the same 0.1 µM forecast and only tests sensitivity to the concentration mismatch.
