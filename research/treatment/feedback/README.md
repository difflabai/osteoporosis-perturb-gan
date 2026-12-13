# Does a controller trained in two other assays recognize bone formation signals?

**Keep the metabolic checks beside the formation marker.** In the [historical osteogenic panel](../morphology/README.md), 17 of 38 eligible chemical parents crossed the combined threshold and eight had a warning. A hit required day-14 alkaline phosphatase per DNA at least equal to control and both metabolic readings (MTS) at least 80%. This measures a marker in cultured cells. The 3 µM input is only a prompt anchor. The [paper](https://www.nature.com/articles/s41598-018-34511-7) used manufacturer-specific concentrations. There is no estimate here of matrix strength, fracture prevention or tolerable exposure.

[Learning from the same screen](within/README.md) led one controller to four hits missed by regression in five slots. Two simpler pairings tied the best ten-slot result. [RG-108 and DMOG](within/FUNCTION.md) have mixed evidence on mineral formation and bone strength.

We learned 16 preferences on chemical families from two other assays with no target-study reward. The [shared report and figure](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/README.md) cover both uses of ParticleGAN 0.18.0, with the ALZ Unified v17 formulation for cell profiles and a second search over model preferences. Later outcomes were known from prior work. Each comparison used five slots.

| Rule | Population 22, hits / warnings | Population 251, hits / warnings |
|---|---:|---:|
| Initial MTS alone | 2 / 1 | same rule |
| ParticleGAN, ALZ settings | training failed | training failed |
| ParticleGAN, game settings | 2 / 2 | 4 / 0 |
| Elite average | 0 / 3 | 2 / 2 |
| Fresh uniform | 5 / 0 | 3 / 0 |
| Matched Gaussian | 5 / 0 | 5 / 0 |

The two Gaussian lists shared **2,4-DPD, anacardic acid and CBHA**. All selected hits survived the lower readings with ±2 pixels on both treatment and control bars, and the check using only later measurements. One additional parent in the full panel had adequate later MTS with missing ALP. Initial MTS already ruled it out in the joint test.

**The five-of-five result was unusual.** Only 47 of 1,024 new Gaussian searches reached five, versus 74 with scrambled source outcomes. With generated profiles, the average was 2.528 hits and 0.808 warnings. Removing the two generated coordinates and recalculating spread gave 2.518 hits and 0.925 warnings. The estimated warning reduction survives zeroing any one family's credit, ranging from 0.022 to 0.123 per list. Fewer selections of chidamide account for 97 of 120 fewer warnings. Its ALP per DNA was 229% of control while day-14 MTS was 63%. The elite average lost hits with the same generated inputs. On the [other 41 compounds](extension/README.md), all three samplers lost hits and gained warnings with the generated inputs.

The [precision checks](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/feedback/NUMERICS.md) reproduce the primary training failures without biomedical inputs. During the [independent controller replay](standalone/yield.csv), only one second-population pick was shared with its original list. Its yield changed from four hits without warnings to three with one warning.

[Fixed lists](https://github.com/difflabai/osteoporosis-perturb-gan/commit/b19a70a) · [Independent lists](https://github.com/difflabai/osteoporosis-perturb-gan/commit/db932e2) · [Actual measurements](measured.csv) · [Choices](picks.csv) · [All rules](yield.csv) · [Repeats](stability/repeats.csv) · [Paired differences](stability/paired.csv) · [Loss of one family](stability/drop_credit.csv)
