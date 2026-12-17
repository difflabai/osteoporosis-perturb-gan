# Did the osteoporosis gene signal repeat without a drug?

**Only pralatrexate repeated among 152 drugs at levels within our blood estimates.** All three signals came from the same two plates. The higher selected level raised a growth warning. We found **no repeats in the corresponding drug-free samples** at these levels. The two levels in between were tested on a different pair of plates. Both missed. This cannot tell us whether the drug would prevent fractures.

![152 drugs with a matched comparison. 1 repeated at one or more levels, 1 at both selected levels and zero passed the growth check as well.](../../../docs/solvent-repeats.svg)

[Look up the 152 drugs](lookup.csv) · [First positives](single.csv) · [See both levels](selected.csv) · [Drug search](https://difflabai.github.io/osteoporosis-perturb-gan/#solvent-repeats)

## What stood out?

Pralatrexate repeated at three levels. No drug-free comparison did. All three came from neighboring wells on the same two plates. At the higher selected level, nearby cell growth was only 21% of normal.

| Pralatrexate in µM | Positive plates | Plate series | Nearby growth result |
|---:|---:|---|---|
| 0.37 | 2 of 2 | A | Clear |
| 0.77 | 0 of 2 | B | Clear |
| 1.11 | 2 of 2 | A | Clear |
| 2.31 | 0 of 2 | B | Warning |
| 3.33 | 2 of 2 | A | Warning |

Both scores cleared the cutoff on both plates at 0.37, 1.11 and 3.33 µM. The lower two levels rely on a single growth result near them, while the upper level carries a warning. The same plates and 20 shared solvent positions appear in all three comparisons. These are three changes in concentration and only one pair of plates. [Earlier bone checks](../plate_order/README.md). The concentrations changed with the plate series. We cannot separate the effect of one from the other.

## What changed when we matched the plates?

We checked whether two separate plates both showed the desired shift in genes in leukemia cells. We matched the drug, concentration, cell label, time and well position. On those same plates we checked positions containing only the liquid used to carry the drugs. Each drug-free position had to be present on every plate in that comparison. Where there were more than two plates, we counted every pair.

* At levels within the [earlier blood estimate](../equal_repeats/README.md), we compared 152 medicines across 622 drug levels. There were 631 groups after splitting by cell label, compound ID and well position. We used 54 plates and 1,075 distinct solvent wells. Only **92** medicines could be checked at both selected levels in the same cell group. Unmatched comparisons remain open.
* The chart counts a drug once when **any** eligible pair is positive. The table below asks how often a **random pair** cleared our threshold. Each medicine gets equal weight across its available levels. Rates for the drug and solvent use the same plates. Neither measure represents a patient’s chance of benefit.
* The blood estimate concerns free drug, meaning the portion unbound to proteins. It cannot establish how much drug reaches bone. Low growth near a gene reading is a warning. A clear reading cannot establish safety.

| Levels compared | Medicines | Repeated with drug | Repeated without drug |
|---|---:|---:|---:|
| Within blood estimate | 152 | 0.18% | 0% |
| 10 µM lab benchmark | 154 | 5.27% | 0% |

The 95% range for excess repeats in percentage points was 0 to 0.55 on resampling families and 0 to 0.66 on resampling plates in blocks. Omitting pralatrexate or its plate block eliminated the difference. At 10 µM the excess was more widespread. That level often exceeds the amount of free drug in blood.

## What did ParticleGAN add?

We checked whether the ParticleGAN score also cleared its cutoff on both plates. Within the blood estimate the repeat rate went from 0.18% to 0.18% when we required agreement. No medicine passed both selected levels and the nearby growth check. We also kept the [earlier lists of ten](../repeat_pattern/README.md) fixed. At 10 µM all ten drugs in each list had matches. The adjusted repeat rate was 56.1% by the first reading, 42.8% for the full pattern and 51.7% and 55.0% for the two ParticleGAN runs. These lists used some of the same observations to choose drugs.

[Plan](PLAN.md) · [What we measured](within.csv) · [Uncertainty](intervals.csv) · [Compare the lists](rankings.csv) · [How to reproduce](REPLAY.md)
