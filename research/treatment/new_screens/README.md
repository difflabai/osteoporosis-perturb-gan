# Do four more studies fill the osteoporosis gaps?

**We found two lab levels for two more medicines in other cells.** Carbamazepine and indomethacin both missed. Azacitidine still has a growth warning.

![Of 168 medicines with too little data, 44 had new readings in other cells, 4 had a level inside our blood estimate, 2 had two in one screen and none repeated the change at both.](../../../docs/new-screens.svg)

[Find a medicine](lookup.csv) · [What we fixed in advance](PLAN.md) · [Reproduce the results](REPLAY.md)

## What could we compare?

We started with 168 medicines missing a result. We found gene readings for 44 of them in liver, breast cancer or bone cancer cells. Only 4 had a usable reading at a level within our estimate of free drug in the blood. For 2 we could check two levels at least twofold apart in the same study. We asked if the drug shifted gene activity away from the disease pattern each time. **None did.**

Indomethacin had two usable levels in both 24-hour screens when we allowed a small difference in the labels. For carbamazepine, the extra pair came from a six-hour test. Neither repeated.

**Across the full list, including drugs we had checked before**, 35 of 83 medicines had sufficient data for that two-level test in at least one study. These other cell types can tell us whether a signal appears elsewhere. They cannot fill in a missing immune cell test or tell us if a medicine will prevent fractures. Our [treatment decisions](../parent_levels/current.csv) stand.

## Did two different cell types agree?

We compared liver cells and bone cancer cells after 24 hours. We kept only matching substances and levels within the blood estimate. A repeat required at least two plates per level in each cell type.

| Check | Medicines |
| --- | ---: |
| Exact levels available on paper | 18 |
| Usable readings in both studies at both levels | 18 |
| Also usable on every planned plate | 15 |
| Two usable levels if labels could differ by 1% | 22 |
| Gene change at both levels in both cells, either way | 0 |

Of the 18, 17 previously fell short and one was sensitive to the blood study used. For the two previously missing drugs, each new screen has its own limitations. For four of the 18 comparisons, one level also had an original immune cell measurement. **None had both matching levels in the original cells.** Using a higher blood estimate, the drug-free threshold, the ParticleGAN pattern or a different way to compare genes also yielded no two-cell repeat. We kept [every failed comparison](comparisons.csv.gz).

## What looked promising at first?

The azacitidine result at 10 µM also appeared in the original immune cells. It was above our lower blood estimate of 2.7 µM. A higher estimate from a brief peak put it in range. The liver screen missed at the same level. At 10 µM, PRISM gave 108% of control, an earlier PRISM experiment gave 34% and the older NCI panel gave 32%. These are different measurements, each a reason to take the disagreement seriously. This does not demonstrate stronger bone.

[Nearby growth tests](nearby.csv) · [Every gene reading](levels.csv.gz) · [Agreement with the original cells](agreement.csv)

## Did ParticleGAN pick better medicines?

**No advantage here.** Among the original ten choices from each of 33 rankings, at most 2 had usable results in both new screens at exactly 10 µM. We gave every method the same 19 previously ranked medicines with matching labels and locked its top ten again before scoring. Both screens had usable results for 19 of them. No medicine met the gene target in both. No method found a hit among the 21 ranked medicines in a separate liver screen at that level either. This high concentration tests the predictions. It often exceeds our blood estimates.

We also compared the order of the predictions with the weaker response in the two cells. A rank correlation of 1 means the order matches exactly. Zero means no consistent ordering. The two ParticleGAN runs scored −0.067 and −0.170. Substituting measured data scored −0.060 and −0.167. That is too little evidence to favor ParticleGAN. We used the archived ParticleGAN 0.18.1 runs and the [shared Alzheimer’s formulation](../formulation.source.json). We did no new fitting here.

[33 methods](methods.csv) · [Per-drug results](outcomes.csv) · [Differences and uncertainty](contrasts.csv.gz) · [Controls and checks](signals.csv)
