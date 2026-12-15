# Can an existing medicine slow bone loss in osteoporosis?

## Our model picked azacitidine twice

We screened **186 medicines listed in the US or Canada** for changes in how bone-removing cells mature. ParticleGAN ranked **azacitidine** fourth and fifth. In leukemia cells, **decitabine** crossed the same RNA cutoff at 0.37 µM versus 3.33 µM for azacitidine.

![In one THP1 cell series, decitabine first crossed the 0.076 RNA cutoff at 0.37 µM and azacitidine at 3.33 µM. Both passed at 10 µM.](../../docs/search.svg)

We matched four drugs to a [test in bone-forming cells](repurpose/README.md#what-about-cells-that-form-bone). Only **azacitidine and decitabine** passed its checks for a formation marker and cell activity. Both can [suppress blood cell production](repurpose/README.md#exposure-and-harm). These results cannot tell us whether fractures would be less frequent.

Only **71 of 186** medicines had two measurements within the estimated free blood peak. None passed both RNA and growth checks. Free drug levels in bone remain unknown.

## What to test next

- **Test the mechanism behind the lower-dose signal.** Decitabine also opposed a [second human cell comparison](repurpose/README.md#another-view-of-maturation). The deciding measurement is how much bone viable cells remove at plausible exposure.
- **Set gemcitabine aside.** It was the only medicine to pass at two concentrations within an estimated free blood peak. The separate growth test fell to about 8% and 5% of control.

[The bone formation comparison](repurpose/README.md#what-about-cells-that-form-bone) also explains why a single marker can mislead. Gemcitabine had the highest marker reading, but metabolic activity fell below our cutoff.

## How the models compared

Using RNA responses in a different cell type found five hits in ten picks. ParticleGAN found two in each run. The repeat only finished after we changed the example order.

![RNA passes in ten picks. The model using PC3 cells found five, each CellGemma profile one, average weights two and each ParticleGAN run two.](../../docs/methods.svg)

Switching to measured profiles left all ten picks unchanged in each run. Reversing the order of the 24 examples allowed the second run to finish, so it provides a sensitivity check only.

[How we searched](repurpose/PROTOCOL.md) · [Model scores](repurpose/performance.csv) · [Saved picks](../rounds/2026-12-15-products/picks.json)

[Explore all medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Decisions and data](repurpose/README.md)

[Full report](../../RESEARCH.md) · [Eight placebo comparisons](trial_effects/TRIALS.md) · [Study notes](NOTES.md) · [Data and methods](EVIDENCE.md) · [Model comparison](transfer/README.md)
