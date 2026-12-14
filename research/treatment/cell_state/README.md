# A secondary model caught two formation warnings. Measured profiles matched it.

**Keep the formation and cell checks together.** Of 79 compounds in a different laboratory, 74 had readable alkaline phosphatase (ALP) measurements and three were at or below 70% of control. The primary ParticleGAN and CellGemma ranking chose none of those three in its [first five](https://github.com/difflabai/osteoporosis-perturb-gan/commit/5a8d6da). This is too few warnings to pass our minimum of five even for a perfect ranking. The endpoint is a potential harm signal. It does not measure fracture prevention.

[Three-screen figure](https://github.com/difflabai/copd-perturb-gan/blob/1fcd6fc/research/treatment/cell_state/share.md) · [Comparison code and replay](https://github.com/difflabai/copd-perturb-gan/blob/1fcd6fc/research/treatment/cell_state/REPLAY.md) · [Profile ranks](GENES.md) · [Protocol](PROTOCOL.md)

## Where the two warnings came from

We fitted the first laboratory’s responses for 72 signaling compounds. The [validation panel](../morphology/README.md) of epigenetic compounds contained 50 chemical families. We held out relatives of each query. The primary score combined structure with the change in CellGemma’s drug representation between day zero and day nine profiles from separate ParticleGAN 0.18.0 fits. These are osteoclast profiles. The independent assay measures a marker of bone formation in different cells. Neither the 3 µM model input nor a printed concentration establishes active exposure.

| Warning in the second laboratory | ALP per DNA, % of control | Primary rank | Separate fits without structure | Measured profiles without structure |
|---|---:|---:|---:|---:|
| 4-iodo-SAHA | 55.6 | 13 | **2** | **2** |
| Scriptaid | 64.2 | 27 | **4** | **4** |
| AGK2 | 62.9 | 63 | 34 | 29 |

The comparison without structure used the same blank subtraction, cell-state change and family split. The two selected warnings survived a two-pixel reading error, both metabolic checks and exclusion of the nearest training compound. Tightening the cutoff to 60% left one. Both separate fits and measured profiles recovered the same two in the original screen. Secondary performance cannot overturn a failed primary test.

**Bromosporine**, the third primary choice, had ALP around 126% and day-14 MTS around 65%. **CAY10603** ranked 15th and showed 119% and 66%. The [same discrepancy appears for other compounds](../morphology/share.md). MTS reflects a metabolic signal and does not identify the cause of the drop. The heights come from [Dhaliwal et al.](https://doi.org/10.1038/s41598-018-34511-7). Technical repeats and distinct compounds supply no additional donors.

## How much did the model add?

* Primary average precision was 0.068. The difference against three chemical neighbors had a paired family interval of −0.004 to +0.129. Against the structure kernel it was +0.003 to +0.120. In 4.28% of 10,000 draws there were no warnings to rank. The point estimates in all these comparisons depend on three events.
* Primary mean absolute error was 0.557, 0.558 and 0.550 with a quarter, half and all training families. The structure-only error with full data was lower at 0.539. In the [48-parent RNA overlap](matched.csv), neither the primary nor the measured RNA mixtures found a warning. Separate cell profiles without structure found one.
* [After scoring](chance.csv), we calculated that five random distinct choices would find no warning 82% of the time if all five missing outcomes were clear and 58% if all were warnings. This context changes no test.

[All predictions](predictions.csv) · [Observations](observed.csv) · [Five choices per rule](slots.csv) · [Performance and sensitivities](performance.csv) · [Family intervals](intervals.csv) · [Training size](learning.csv) · [RNA overlap](matched.csv) · [Decision](decision.csv)
