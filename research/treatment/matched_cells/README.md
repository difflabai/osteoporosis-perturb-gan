# What happened to the two bone leads?

**Two of 153 drugs repeated the gene signal. Both had growth warnings.** Combining model scores with new measurements found both, but the result depended on just two drugs.

[Back to the search](https://difflabai.github.io/osteoporosis-perturb-gan/#matched-cells) · [Every medicine](gaps.csv) · [What we hid](outcomes.csv) · [All 52 rankings](results.csv)

![Of 153 medicines, 2 passed the gene test, 27 had distinct growth readings with no warning, and none met both conditions.](../../../docs/matched-cells.svg)

Each row asks a separate question about the same 153 medicines. Neither of the two gene hits was among the 27 with separate growth readings and no nearby warning.

## Which medicines are worth another test?

Colchicine was above our blood estimate at both levels. For pralatrexate the same growth reading was used twice. At that exact level another test found only 21% of the untreated signal. We would set both aside. THP1 cells cannot show that a bone stays strong. A useful signal would have to separate reduced breakdown from cell injury and loss of bone formation. Ultimately we need fewer fractures and preserved mobility with tolerable harms.

| Drug | Two tested levels in µM | What stopped it |
|---|---|---|
| Colchicine | 0.37037 and 1.11111 | Even the lower level was about 39 times the free blood estimate of 0.0096 µM. A growth test at 0.625 µM gave 24% of the control signal. |
| Pralatrexate | 0.37037 and 1.11111 | Both levels used the same growth test at 0.625 µM. The signal was 86% in one run and 21% in another. The two RNA plates were shared across levels. |

For pralatrexate, [the other screens](../growth_panels/match.csv) near 1 µM gave 52% and 21% of control. The [older comparison](../lower_dose/README.md) used a higher pair. We keep its warning. The [prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9f3d9c4d-9386-4451-b712-0fbdc5478d8f) describes risks including bone marrow suppression. We have no evidence here of fracture prevention.

## Could we borrow a missing result?

We found the same medicine at **two exact levels** in at least three other cell lines for **18 of 168 missing comparisons**, using the earlier blood limits. Across 156 medicine and cell line pairs, no line cleared the gene threshold on every reading. This does not settle any missing result in THP1 immune cells. The controls below show why.

No other line provided both exact levels for any of the five outstanding plans, even allowing readings within a factor of 1.25. Of the 18 other-cell matches within blood estimates, only maribavir appears among differences that could change the earlier lists. We still need the measurements for colchicine and tirbanibulin at much lower levels.

## What happened when we hid known results?

We picked two lower levels by the availability of repeats. They could be above the blood estimate. 36 of 153 pairs fit that estimate. Each method picked ten drugs from the same 153 in 144 chemical families. **Right direction** means all four readings moved the way we hoped. **Gene hits** also had to exceed the size fixed in advance. The last column measures how well the full ranking matched the hidden results, from −1 for opposite order to +1 for the same order.

| How we picked ten | Right direction | Gene hits | Hits within blood estimate | Rank correlation |
|---|---:|---:|---:|---:|
| Middle reading across lines | 5 | 1 | 1 | 0.20 |
| Fit to saved scores | 2 | 0 | 0 | 0.05 |
| Fit to new readings | 5 | 1 | 1 | 0.21 |
| Fit to both | 5 | 2 | 1 | 0.15 |
| ParticleGAN, run 1 | 1 | 1 | 0 | 0.07 |
| ParticleGAN, run 2 | 4 | 0 | 0 | 0.13 |
| CellGemma drug description | 2 | 1 | 0 | 0.04 |
| Linked networks with generated cells | 2 | 0 | 0 | 0.03 |

The combined linear fit picked both signals. That was one more per ten than the median (paired 95% interval 0 to 3) and two more than the model using the old scores alone (0 to 5). The first ParticleGAN list picked only colchicine. The second picked neither. There are two hits in all, and both have growth warnings. The gain is too uncertain to change the ranking rule.

Only the combined fit among the three full linear models found both. Some smaller training sets did as well. The median picked pralatrexate even though its value was below the cutoff. Ranking high and predicting an actual pass are different tasks.

We also tried using the middle result from other cell lines to call each drug directly. It predicted zero hits and missed both hits. After removing source projects that also tested the target cells, only **14** comparable drugs remained, and the correlation for the middle reading went from 0.20 to 0.07. The smaller set also contains different drugs. We can’t attribute the change to shared experiments alone.

## How did we recover growth comparisons?

One nearby test can be the closest to **both** gene concentrations. We caught this while reviewing the results. We checked all drugs again with the [same two-reading rule used for planning](../growth_panels/REPLAY.md). We kept the gene results, choices and original screen unchanged.

| Counting drugs with growth readings at two levels | Drugs |
|---|---:|
| Looked clear with the nearest readings | 63 |
| Remove uses of a single reading twice | −44 |
| Remove drugs with a nearby warning | −4 |
| Recover with two distinct readings and no warning | +12 |
| **Usable growth comparisons** | **27** |
| Of these, supported by at least two screens | 14 |
| Of the 27, within the earlier blood estimate | 6 |

These are growth comparisons in laboratory cell lines. The readings can be close to the tested levels without matching them exactly. They cannot establish tolerable exposure or safety in people.

[Growth matches](growth.csv.gz) · [Nearby warnings](warnings.csv.gz) · [Paired differences](paired.csv) · [Overlap across projects](support.csv) · [Frozen rules](PLAN.md) · [Reproduce this check](REPLAY.md)
