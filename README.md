# Did we find a drug worth trying for osteoporosis?

**No. One lab result needs a closer look.** **Azacitidine** met both checks only when we used a brief blood peak from one study. We found no evidence here that it prevents broken bones.

![Osteoporosis. Of 329 medicines, 1 depends on the study, 160 fell short and 168 had too little data.](docs/decision.svg)

Of 329 medicines, **160** fell short and **168** still lack data. We found patient comparisons for three of those 168. **Melatonin deserves a closer look.** One study found less bone loss at a hip site in women with low bone mass. We still don’t know whether it prevents fractures. [What the studies measured](research/treatment/direct_trials/README.md)

Blood studies let us check avanafil, doxapram and nalbuphine. All three fell short on gene activity. Only doxapram had repeat samples at both levels. [What changed](research/treatment/exposure_gaps/README.md)

## What’s worth testing next in the lab?

In the study that met both checks, the average time at the higher lab level could be **at most about 35 minutes**. The lab measured gene activity after **24 hours**. Could a brief exposure slow bone breakdown without harming the cells that build bone? See the [study comparison](research/treatment/coverage/README.md) and [blood cell risks](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3495a71a-cc04-4776-851f-f185956f32af).

[Look up a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [View the report](https://difflabai.github.io/osteoporosis-perturb-gan/) · [Data and methods](research/treatment/repurpose/README.md)

<details>
<summary>What were the two checks?</summary>

1. **Gene activity.** Did the drug counter the changes in gene activity seen as cells that break down bone mature? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

In the first search, 70 of 71 medicines fell short on gene activity. One passed that check but slowed cell growth too much. We checked medicines listed in the US or Canada. We needed two lab readings and an estimate of the highest level of free drug in the blood. If either was missing, we couldn’t judge the drug. Levels in bone may differ.

[See the separate lab comparison](research/treatment/repurpose/README.md#exposure-and-harm)

![In one THP1 cell series, decitabine first crossed the 0.076 RNA cutoff at 0.37 µM and azacitidine at 3.33 µM. Both passed at 10 µM.](docs/search.svg)

</details>

<details>
<summary>Did ParticleGAN improve the search?</summary>

**No.** We asked each method to pick ten drugs. ParticleGAN picked **two** with the gene change we wanted in an early test. A simpler model using measurements from another type of cell picked **five**.

This comparison counted gene changes at a single level. Both ParticleGAN runs found the same two drugs, azacitidine and crizotinib. Neither met the gene requirement at the lower fixed level. The [second model fit failed](research/treatment/repurpose/PROTOCOL.md#numerical-amendment-before-opening-outcomes) until we reversed the training order. Treat it as a check on how much the setup matters.

![Early gene changes in ten picks. The model using PC3 cells found five, each CellGemma profile one, average weights two and each ParticleGAN run two.](docs/methods.svg)

**Can we predict what’s missing?** We hid 1,271 lower readings for 183 medicines. In ten picks, ParticleGAN found three positive readings. A simpler method found four. A second study had no bone cells. [See the comparison](research/treatment/levels/README.md)

**Can other cells fill the gap?** We checked 138 medicines. Other cells missed both drugs that cleared the gene target twice. None supplied the missing lower reading for bortezomib. [Check the evidence](research/treatment/paired_cells/README.md)

**Can a lower reading fill the gap?** For 41 medicines, the higher reading already missed the gene target. Adding only a lower reading cannot make that pair pass. [See which tests matter](research/treatment/exposure_gaps/README.md#which-level-first)

**Could a better estimate change the result?** Acalabrutinib is the only one of 82 additional comparisons that could meet the gene target at two levels. We still need matching growth data. [What binding could explain](research/treatment/media_limits/README.md)

**Did the results hold up when we required repeat measurements?** 121 of 160 medicines still fell short. We could recheck 115 at the original levels and 6 at other measured levels. The remaining 39 need more data. [Check the repeats](research/treatment/exposure_gaps/README.md#repeat-measurements)

[How we combined the models](research/treatment/repurpose/README.md#what-particlegan-did) · [All model results](research/treatment/repurpose/performance.csv)

</details>

[Full report](RESEARCH.md) · [Treatment decisions](research/treatment/README.md) · [Study guide](STUDY_GUIDE.md)
