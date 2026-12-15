# Did we find a drug worth trying for osteoporosis?

**No drug passed both lab checks.** We could assess **71 of 186 existing medicines**. Only one changed gene activity enough at both drug levels. It slowed cell growth too much. We lacked data for **115**.

![Osteoporosis. Of 186 medicines, 0 passed both checks, 71 fell short and 115 had too little data.](docs/decision.svg)

These cell studies can’t tell us whether a drug would prevent broken bones. We found no reason to change treatment based on these results.

## What’s worth testing next in the lab?

Gemcitabine was the only drug to meet the gene activity requirement. Cell growth dropped to 8% and 5% of normal in a separate test. The next question is whether we can slow bone breakdown while preserving new bone formation.

[Look up a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [View the report](https://difflabai.github.io/osteoporosis-perturb-gan/) · [Data and methods](research/treatment/repurpose/README.md)

<details>
<summary>What were the two checks?</summary>

1. **Gene activity.** Did the drug counter the changes in gene activity seen as cells that break down bone mature? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

Of the 71 medicines we could assess, 70 fell short on gene activity. One passed that check but slowed cell growth too much. We checked medicines listed in the US or Canada. We needed two lab readings and an estimate of the highest level of free drug in the blood. If either was missing, we couldn’t judge the drug. Levels in bone may differ.

[See the separate lab comparison](research/treatment/repurpose/README.md#exposure-and-harm)

![In one THP1 cell series, decitabine first crossed the 0.076 RNA cutoff at 0.37 µM and azacitidine at 3.33 µM. Both passed at 10 µM.](docs/search.svg)

</details>

<details>
<summary>Did ParticleGAN improve the search?</summary>

**No.** We asked each method to pick ten drugs. ParticleGAN picked **two** with the gene change we wanted in an early test. A simpler model using measurements from another type of cell picked **five**.

This comparison counted gene changes at a single level. Both ParticleGAN runs found the same two drugs, azacitidine and crizotinib. Neither met the gene requirement at the lower fixed level. The [second model fit failed](research/treatment/repurpose/PROTOCOL.md#numerical-amendment-before-opening-outcomes) until we reversed the training order. Treat it as a check on how much the setup matters.

![Early gene changes in ten picks. The model using PC3 cells found five, each CellGemma profile one, average weights two and each ParticleGAN run two.](docs/methods.svg)

[How we combined the models](research/treatment/repurpose/README.md#what-particlegan-did) · [All model results](research/treatment/repurpose/performance.csv)

</details>

[Full report](RESEARCH.md) · [Treatment decisions](research/treatment/README.md) · [Study guide](STUDY_GUIDE.md)
