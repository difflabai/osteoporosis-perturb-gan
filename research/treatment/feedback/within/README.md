# The game controller recovered four different bone marker hits

**The first controller and ridge regression each found four hits in five, with no hits in common.** The second controller found two and raised one warning. We would keep regression as the reference for the next screen. The two new choices worth checking against other measurements are **RG-108 and DMOG**. Neither is ready to advance as a treatment.

## What the controller found

This [human stromal cell screen](../../morphology/README.md) used manufacturer-specific concentrations. A hit required day-14 alkaline phosphatase per DNA (ALP/DNA) at least equal to untreated control and both metabolic readings (MTS) at least 80% of control. A warning meant ALP/DNA at most 70% or either MTS below 70%. These criteria measure neither net bone formation nor patient safety. Initial MTS also contributes to the hit definition. The 3 µM value in the forecasts is a prompt input only.

We used 29 compounds from 17 families to identify good examples and 12 from eight other families to choose preferences. Among 38 test compounds from 34 different families, 17 passed and eight gave a warning. The [linked forecasts](../extension/README.md) combine the trained networks with CellGemma, ParticleGAN, ChemBERTa and chemistry. A second ParticleGAN 0.18.0 learned 16 preferences over these forecasts and other inputs. The cell profiles retain the ALZ Unified v17 settings. The controller comparison changes its own settings only.

| Five choices | Seed 22, hits / warnings | Seed 251, hits / warnings |
|---|---:|---:|
| First MTS | 2 / 1 | same rule |
| Fixed linked score | 1 / 2 | same rule |
| Ridge regression on the 29 | 4 / 0 | same rule |
| Ridge on 17 from half the training families | 4 / 0 | same rule |
| ParticleGAN with ALZ settings | 1 / 3 | 3 / 1 |
| ParticleGAN with game settings | 4 / 0 | 2 / 1 |
| Earlier game preferences from two other assays, same inputs | 3 / 2 | 3 / 1 |
| Average of the best 20 initial settings | 1 / 3 | 3 / 1 |
| Same average on half the training families | 3 / 0 | 5 / 0 |

* **The first game controller** found daminozide, CBHA, RG-108 and DMOG. All four still passed after allowing ±2 pixels on both treatment and control bars. RG-108 and DMOG were absent from every other five-compound list except variations of this controller. Removing generated cell inputs after selection preserved all four. Removing initial MTS left two.
* **Regression** found UNC1999, CAY10591, MI-2 hydrochloride and 3-deazaneplanocin A. UNC1999 had day-14 MTS around 82% and fell below the threshold with the conservative reading.
* **The second game controller** found CAY10591 and splitomicin and flagged AGK2. It had performed better in selection, five hits versus four in the first run. Across all 24 proposals in each run, the mean test yield was 2.08 both times. Choosing the winner on eight families could not reliably tell the difference.

[Do the distinctive hits carry over to mineral deposition or bone strength?](FUNCTION.md) · [Measured values](../measured.csv) · [Training and selection](search.csv)

## What if the laboratory had ten slots?

![Regression plus the first controller found eight hits without warnings. With the second it found five and one warning. Two simpler combinations also reached eight.](coverage.png)

**We asked this after seeing the two disjoint lists.** The first five regression choices plus the first controller reached eight hits in eight families with no warnings. Seven survived the conservative readings. Dropping credit for any one family left at least one more hit than either regression alone or MTS alone at ten choices. Both of those gave six hits with two warnings.

The gain depended on which controller we used. Pairing regression with the other controller gave five hits with one warning. Pairing it with a second regression trained on fewer families or with the second population’s average of the 20 best starters on those fewer families gave eight hits with no warnings. Keeping the first game preferences but dropping the generated profile inputs also gave the same eight hits. Combining rankings is worth distinguishing from crediting a particular generator. None met the [decision rule](COVERAGE.md) for a repeat.

[Every combination, budgets five to ten](coverage.csv) · [Figure code](coverage_plot.py) · [Original study and compound numbers](https://doi.org/10.1038/s41598-018-34511-7)

## How much did the forecasts matter?

Regression used the same neural predictions as the controller. It was simpler to fit, but still depended on the upstream networks. We checked the fixed preferences, then **refitted** the regressions with progressively fewer forecasts. Table entries give hits / warnings among ten.

| Forecasts available | Trained on 29 | Trained on 17 | Pair of these rankings |
|---|---:|---:|---:|
| All | 6 / 2 | 8 / 0 | 8 / 0 |
| Drop generated cell profiles | 6 / 1 | 8 / 0 | 7 / 1 |
| Drop all CellGemma inputs | 5 / 2 | 8 / 0 | 7 / 0 |
| Drop all neural forecasts | 5 / 2 | 5 / 2 | 5 / 2 |

The smaller regression found eight with no warnings on its own. It included DMOG at rank eight. The two comparisons showing a three-hit gain lost one hit at most when dropping credit for a family. Their descriptive paired family tests gave two-sided tails of 0.45 and 0.25. The full training set gained just one hit, lost under the same sensitivity. The result depends on which training families we used. No consistent gain met the [rule for follow-up](INPUTS.md).

Removing all CellGemma-based inputs **after** selecting the first game controller changed the order but preserved the entire five. Removing all neural forecasts dropped DMOG. This can change joint inputs, so no individual network earns credit for a particular hit. [The two distinctive compounds](FUNCTION.md) have mixed evidence on more relevant measurements.

[Fixed preferences and removed inputs](input_checks.csv) · [Individual choices](input_lists.csv) · [Refit design](INPUTS.md) · [Refitted weights](refits.csv) · [Lists](../../../rounds/2026-12-13-inputs/picks.json) committed in [33fd8d0](https://github.com/difflabai/osteoporosis-perturb-gan/commit/33fd8d0) · [Refit results](refit_results.csv)

## Audit trail

These are historical tests. We already knew the biological results. Within this comparison, the optimizer could use the later outcomes of development families only. We fixed the [five choices](../../../rounds/2026-12-13-within/picks.json) in [d72793b](https://github.com/difflabai/osteoporosis-perturb-gan/commit/d72793b) before joining those lists to the outcomes. The [ten choices](../../../rounds/2026-12-13-coverage/picks.json) in [3a1e702](https://github.com/difflabai/osteoporosis-perturb-gan/commit/3a1e702) followed the five-slot result. They test an idea raised by the bone data. They cannot independently validate it. We skipped duplicate compounds and filled open slots in regression order.

[Same-assay design](DESIGN.md) · [Family assignments](membership.csv) · [Training and selection labels](development.csv) · [Preferences](settings.csv) · [Search](search.csv) · [Proposals](proposals.csv.gz) · [Selection history](history.csv.gz)

[Five-slot results](yield.csv) · [Compound readings](picks.csv) · [Family sensitivity](pairs.csv) · [All proposal yields](distributions.csv) · [Decision](decision.json) · [Extra slots](COVERAGE.md) · [All budgets](coverage.csv) · [Replay](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/within/REPLAY.md)

[All three assays](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/within/README.md) · [Earlier cross-study results](../README.md)
