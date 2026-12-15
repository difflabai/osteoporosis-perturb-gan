# Can an existing medicine slow bone loss in osteoporosis?

## Our model picked azacitidine twice

We screened **186 medicines listed in the US or Canada** for changes in how bone-removing cells mature. ParticleGAN ranked **azacitidine** fourth and fifth. In leukemia cells, **decitabine** crossed the same RNA cutoff at 0.37 µM versus 3.33 µM for azacitidine.

![In one THP1 cell series, decitabine first crossed the 0.076 RNA cutoff at 0.37 µM and azacitidine at 3.33 µM. Both passed at 10 µM.](docs/search.svg)

We matched four drugs to a [test in bone-forming cells](research/treatment/repurpose/README.md#what-about-cells-that-form-bone). Only **azacitidine and decitabine** passed its checks for a formation marker and cell activity. Both can [suppress blood cell production](research/treatment/repurpose/README.md#exposure-and-harm). These results cannot tell us whether fractures would be less frequent.

## What did ParticleGAN add?

Using RNA responses in a different cell type found five hits in ten picks. ParticleGAN found two in each run. The repeat only finished after we changed the example order.

<details>
<summary>Compare the ten-pick lists</summary>

![RNA passes in ten picks. The model using PC3 cells found five, each CellGemma profile one, average weights two and each ParticleGAN run two.](docs/methods.svg)

We compared how drugs look to a chemistry model, our trained assay networks and Google’s CellGemma. We also used gene activity measured in other cells. ParticleGAN 0.18.1 generated cell profiles for CellGemma and learned how to combine those signals. We saved each method’s ten picks before checking them against published measurements.

</details>

## What to test next

Can we slow bone breakdown while keeping cells healthy and preserving new bone formation?

[Explore all 186 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Search results](research/treatment/repurpose/README.md) · [Full report](RESEARCH.md) · [Methods and models](STUDY_GUIDE.md)

[Treatment decisions](research/treatment/README.md) · [How we combined the models](research/treatment/repurpose/README.md#what-particlegan-did)
