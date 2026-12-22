# Did combining the models help us spot fracture prevention?

**No. Using hip density alone gave a closer answer for six of the nine drugs.** We gave ParticleGAN the hip scan result and Google CellGemma’s estimate of what the drug would do in bone cells. The biggest miss was zoledronic acid. We would have underestimated its benefit.

[What changed when we used drug targets?](TARGET_FORECAST.md) Hip density alone did just as well for teriparatide and denosumab.

**Keep zoledronic acid in the comparison.** In our [three matched trials](MATCHED_EVIDENCE.md), about 3 to 6 fewer people in 100 had a new spine fracture on X-ray over two years than with placebo. One trial found more serious heart rhythm problems. Whether the drug prevents painful fractures or helps people stay mobile needs separate evidence.

## How far off were we?

For [HORIZON](https://doi.org/10.1002/jbmr.4433), we hid the fracture results of every drug in the same class from the training code. We gave it the difference in hip density change, 4.69 percentage points, and asked how much lower the odds of a new spine fracture were with zoledronic acid.

| Estimate | Lower odds than placebo |
|---|---:|
| ParticleGAN with measured tissue and CellGemma | 40% |
| ParticleGAN with generated tissue and CellGemma | 43% |
| A straight line using hip density alone | 60% |
| Reported trial estimate | 68% |

Odds compare the chance of a fracture to the chance of no fracture. These percentages are **not** counts of people helped. This analysis uses the [SABRE trial estimates](linked/pairs.csv) over trial follow-up. The [matched analysis](MATCHED_EVIDENCE_METHODS.md) counts people with a new fracture on a scan at the same two-year visit across trials.

The change in hip density was larger than any example in that training set. The largest was 4.56 points. Averaging nearby examples pulled the combined prediction toward smaller benefits. Training on more examples helped, but even the full model missed by more than the simple line.

## Did ParticleGAN add anything?

**It helped when we kept the cell model.** With the same drug inputs, using generated bone tissue lowered average error by 10.9% compared with measured tissue. It met our checks for that comparison. **Removing the molecular score was better still.** Adding the score to ParticleGAN raised error about 6%. Compared with the simple line, the combined method missed by 21% more.

All 12 comparisons pointed toward fewer fractures. Getting the direction right alone could hide serious mistakes about the size of the benefit. The estimates come from just three drug classes. Leaving out an entire class is a harder test than leaving out one drug. We would use direct fracture outcomes before changing a treatment priority.

[Full results and replay](MOLECULE_FORECAST_METHODS.md) · [Every held prediction](molecule_forecast/errors.csv) · [Earlier one-drug test](HIP_FORECAST.md) · [Why teriparatide was missing](molecule_forecast/unmatched.csv)
