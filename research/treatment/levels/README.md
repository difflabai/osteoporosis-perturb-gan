# Can we fill the missing measurements for osteoporosis?

**The extra data did not resolve the azacitidine question.** We need to know whether a short exposure slows bone breakdown while preserving bone formation. The second study used cancer cells. None measured bone erosion.

## What happened in other cells?

We found 15 exact drug matches in a [second dataset](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM4150378). At 10 µM, azacitidine pushed gene activity in the intended direction in both repeats in K562 cells, in neither repeat in MCF7 cells and in one of two repeats in A549 cells. The [original leukemia cell measurement](../repurpose/README.md#two-related-drugs) and this K562 result could reflect a response shared by blood cancer cells. That is a possible explanation, with no measurement of bone function.

Of 60 drug and concentration pairs for each cell line, repeat directions disagreed for 24 in A549, 30 in K562 and 31 in MCF7. These measurements cannot fill a missing THP1 reading. The [human exposure comparison](../coverage/README.md) still depends on the study and route.

## Could the model tell us what to measure?

We hid **1,271 lower readings for 183 medicines** and kept a high reading for each. The model learned from 207 other compounds, excluding the test families. We checked all the hidden measurements. We also let each method choose ten medicines to test at one lower level. Of the 183 eligible readings nearest 1 µM, 8 crossed our gene activity threshold.

| Method | Average error, lower is better | Positive readings in ten picks |
| --- | ---: | ---: |
| ParticleGAN | 0.03354 | 3 |
| ParticleGAN with reordered examples | 0.03345 | 4 |
| Best individual method in training | 0.03358 | 4 |
| Regression combining predictions | 0.03340 | 4 |
| Predict the same average for every drug | 0.03330 | 1 |
| Copy the high reading | 0.04667 | 3 |

The registered repeat stopped at step 449. Reversing the order of the same examples allowed it to finish. That row shows the extra check. The failure still counts.

The comparison chosen in training was the CellGemma drug model. ParticleGAN’s difference in average error versus regression was **+0.00014 (−0.00031 to +0.00059)**. The interval covers zero. The near ties and the ten choices do not support switching to ParticleGAN. For the constant average, ties use drug ID. These are single gene activity readings. The drug search requires both gene and growth results at two plausible concentrations.

There were 409 hidden measurements across 92 medicines within available estimates of free blood levels. The missing cases can differ from the cases we could check. We retained 3 pairs of estimates for genuinely unmeasured levels as research questions. **None changed a drug verdict.**

[Registered design](PROTOCOL.md) · [Frozen predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/2e621014406891e215689b63979785c4f6193947) · [Independent study choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/ba24344454d1516f56792ad65f0fc6711c779527) · [All errors and ranks](performance.csv) · [Differences by family](paired.csv) · [Measurements](choices.csv) · [Both repeats](replicates.csv) · [All pairs](pairs.csv) · [Reproduce the work](REPLAY.md)
