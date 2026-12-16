# Did the wider search find a drug to pursue for osteoporosis?

**We’d set linifanib and rabusertib aside.** None of six plates met the gene target for linifanib. One of five did for rabusertib.

Of 55 compounds we could check at two levels within the blood estimate, none met the gene target twice. Three of the 55 had too little data before. This search covers compounds outside our two product lists. We cannot assume they are sold today.

[Results by compound](drugs.csv.gz) · [Earlier leads, plate by plate](earlier.csv) · [How to verify this](REPLAY.md)

## What changed?

Linifanib missed on all three plates at each level. Rabusertib missed on both higher plates. One of three lower plates passed. The [first report](../other_exposures/README.md) had only one combined measurement at each level for these two drugs. We could separate the plates behind it.

The other earlier possibilities also fell short. None of the nine pairs met the gene target at both levels even on average. Two of the old pairs would no longer be selected at any blood level because we found an intervening measurement.

## How much could we compare?

We looked for two lab concentrations that the estimated peak of free drug in blood could cover. We used the highest such level and the highest one no more than half as large. We counted each compound once per row.

| How far we got | Compounds |
|---|---:|
| Searched beyond the product lists | 930 |
| Had a blood estimate | 86 |
| Had a usable gene reading within that estimate | 63 |
| Had two suitably spaced readings | 55 |
| Had at least two separate plates at each level | 32 |
| Met the gene target on average at both levels with repeats | 0 |

Even when we accepted one plate per level, none met the gene target twice. [All blood comparisons](blood.csv) · [Counts including the earlier approval records](counts.csv)

Quinacrine, tolbutamide and clofibric acid now have a pair. Each still lacks a repeat at one or both levels. We had to change the pair for 13 more compounds when we recovered intervening levels.

A plate repeats a laboratory measurement. Several plates can come from the same cell line and tell us nothing about how responses vary between people. This cell test cannot show whether bone formation is preserved, bone loss slows or people avoid fractures.

## Could a missing blood measurement hide a lead?

We tried every pair that **any** blood estimate could select. This tests the effect of missing information. It cannot tell us those levels are attainable.

| What would be possible | Compounds |
|---|---:|
| At least one pair with repeats | 679 |
| Gene target met on both averages, allowing single plates | 21 |
| Gene target met on both averages and every plate, with repeats | 7 |
| Also had cell growth at least 80% of control at both checks | 0 |

Seven compounds had a repeat gene signal at some pair. **Every one raised a growth warning.** Counting averages alone left one other possibility that cleared the growth check. Only two of three higher plates and none of three lower plates passed. It also failed the second bone comparison.

We found an identity problem with that sample, BRD-K75649340. The recorded chemical structure matches [thioguanosine](https://pubchem.ncbi.nlm.nih.gov/compound/Thioguanosine) despite the label “tioguanine.” [Thioguanine](https://pubchem.ncbi.nlm.nih.gov/compound/6-Thioguanine) is a different molecule. We kept the [records](labels.csv) separate.

[Pairs that met both averages](signals.csv) · [All possible pairs](windows.csv.gz) · [What the drug names tell us](labels.csv)

## Did the models find repeatable changes?

We had frozen rankings for 107 compounds with an earlier approval record. At 10 µM we could compare the first plate with the remaining plates together for **92**. This asks about a gene change at one high lab concentration. A change on this test can fail at lower concentrations or on individual plates.

CellGemma picked both repeat signals with measured profiles and again with ParticleGAN profiles. Each list also had one unresolved result. Copanlisib passed every plate and lacked a growth comparison. Dasatinib had a growth warning and mixed plates. **Both gene signals occurred above the blood estimates.** Neither ParticleGAN search list found either. One choice in the second list lacked a repeat. Fifteen compounds in the full comparison lacked a repeat.

We found no reliable advantage for either ParticleGAN run. We checked all 33 lists of ten without replacing missing results. A small count leaves large uncertainty. [Every method](methods.csv) · [All choices and unknowns](historical.csv) · [Pairwise uncertainty](differences.csv)

[Original plan](PLAN.md) · [Main report](../../../README.md)
