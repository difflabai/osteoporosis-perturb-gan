# Did 100 more gene tests uncover a drug for osteoporosis?

**No. Linezolid and probenecid came closest.** Both changed gene activity at a level that could fit the blood estimates. Neither did so at any lower level tested. There is no evidence here that either prevents fractures.

![Of 143 missing gene tests, we recovered 100. Nine met the target. Two fit the earlier blood estimate. Neither passed a lower test.](../../../docs/second-lab.svg)

[Find a drug](https://difflabai.github.io/osteoporosis-perturb-gan/#second-lab) · [All 143 gaps](older_wells.csv) · [Compare the models](MODELS.md) · [Data and checks](REPLAY.md)

## What did we recover?

For 143 of 329 medicines, the first lab had no usable result at the level we needed to compare models. We matched the exact chemical structure for 135 in [another lab’s data](https://perturbseqr.maayanlab.cloud/download). **100 had enough genes for a fair comparison.** The other 35 had too few. The last eight had no match.

We compared each drug’s effect in leukemia cells with the changes that occur when human cells mature into cells that remove bone. We looked for drugs that pushed in the opposite direction. Of the nine matches, six used more drug than the earlier blood estimates supported. For one, umeclidinium, a [separate blood study](FOLLOWUP.md) also put the lab level far out of range.

| New match | Why it stops here |
| --- | --- |
| Linezolid | All five lower tests went in the wrong direction. Growth at the high level is unknown. |
| Probenecid | All six lower tests went in the wrong direction. A second bone pattern also missed. |
| Bortezomib | A lower level matched, but the new test used about 183 times the blood estimate. [Growth results raise concerns](../growth_panels/README.md). |
| Nalbuphine | A lower level matched. The new test used about 246 times the estimate. |
| Gedatolisib | A strong high-level change. The lower test missed and raised a growth warning. |
| Afatinib, ixazomib and mycophenolic acid | All three missed at the next lower comparison. All had low growth at the high level. |
| Umeclidinium | The lower test missed. The high test exceeded the reported blood levels. |

[By medicine](medicines.csv) · [Every lower comparison](old_levels.csv) · [Growth and exposure](FOLLOWUP.md)

**Secnidazole fell short.** One original reading passed our first gene test. It missed a second bone pattern and weakened in an [earlier recheck](../individual_wells/README.md). We now have an independent measurement at a higher level that fits the blood estimate. It missed both patterns. A separate growth test also fell to 27% of control.

## Did our earlier signals repeat?

Of the 22 original matches, **four repeated, four missed and 14 are unresolved**. The four that repeated were colchicine, duvelisib, idelalisib and tirbanibulin. Each used more drug than the earlier blood estimates supported.

**Azacitidine and alpelisib remain unresolved.** The second lab reported 561 and 740 genes respectively. We needed at least 863. We tried using just those genes on drugs with known results. The shorter tests gave 14 and 11 false alarms and missed 13 and eight of 43 signals. [How we tested missing genes](FOLLOWUP.md#can-a-shorter-test-work)

## Why are the main totals unchanged?

The new measurements use a different technology and give one combined result at a single level. The original decision needs two reliable levels and a check on cell growth. Of the **168 medicines still missing data** under that rule, 101 now have an additional score. Of those, 13 met the gene target and none also fit the earlier blood estimates. We still need to measure what a drug does to bone removal and formation at achievable exposure, with tolerable harms.

[Original search](../README.md) · [Count each group](populations.csv) · [Public data and reproduction](REPLAY.md)
