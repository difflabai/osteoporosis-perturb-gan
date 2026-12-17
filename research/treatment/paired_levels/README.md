# What did 85 more comparisons tell us?

**We could compare 121 medicines at levels within our blood estimates, up from 36.** Only pralatrexate repeated the gene signal. Another growth test gave just 21% of the untreated signal. We’d set it aside.

![The number of medicines we could compare within the estimated range went from 36 to 121. None cleared both checks.](../../../docs/paired-levels.svg)

**This is a test of how we rank medicines.** We checked two levels in THP1 cells. The goal was to use measurements in other cell types to predict which medicines would consistently move gene activity away from a pattern seen in disease. The cells cannot tell us whether a drug helps with bone strength or fewer fractures.

## How we found more comparisons

| Step | Medicines gained | Running total |
|---|---:|---:|
| Earlier pairs within the estimated blood range | — | 36 |
| Select the levels within that range first | 40 | 76 |
| Include medicines missing an older model prediction | 45 | 121 |

For bupivacaine, the old pair went up to 1.11 µM. The blood estimate was 0.328 µM. We found readings at 0.041 and 0.123 µM. Neither pair passed the gene test.

We checked all the observed levels before choosing a pair. Both had to fit under the lower estimate of the peak amount of unbound drug in blood. We picked the highest two qualifying levels at least twofold apart, using what was measured without looking at the effect. The two levels needed repeats at 24 hours in the target and in at least three other cell types. The concentration in the lab can differ from the free amount at the site of disease.

Pralatrexate was the only repeat gene signal. One growth measurement at 0.625 µM had counted for both levels. It gave 86% of the untreated signal. Another study gave only 21% at that same level. We’d set it aside.

## Did ParticleGAN make better choices?

Eighteen medicines moved in the right direction every time. Only **pralatrexate** passed the size cutoff. Both ParticleGAN runs and all three main reference rules included it among ten choices. There were no other repeat signals to distinguish the lists. Colchicine passed at higher levels outside the blood estimate. [The earlier growth checks](../matched_cells/README.md) raised warnings for both. THP1 cells cannot tell us whether an intervention preserves bone formation or prevents fractures.

Each method chose ten from the same 121 medicines in 112 chemical families. A repeat required both readings at **each** of two levels to clear the gene target. Getting the direction right only requires the change to have the desired sign. A higher rank correlation means a closer match to the order in the hidden data. One would be a perfect match.

| Rule | Right direction on all four | Repeat signals | Growth warnings in ten | Rank correlation |
|---|---:|---:|---:|---:|
| Middle result across cell types | 6 | 1 | 3 | 0.23 |
| Average | 5 | 1 | 4 | 0.14 |
| Regression on measured data | 4 | 1 | 2 | 0.24 |
| Regression on all inputs | 4 | 1 | 1 | 0.23 |
| ParticleGAN, first run | 4 | 1 | 3 | 0.24 |
| ParticleGAN, second run | 5 | 1 | 2 | 0.19 |

Against regression using the same inputs, the change in rank correlation for ParticleGAN was 0.011 (95% range −0.281 to 0.292) on the first run and −0.039 (−0.347 to 0.256) on the second. Neither comparison rules out losing ground. A missing growth reading is never a clear result.

We trained on 173 different compounds with no listed chemical family in training. ParticleGAN proposed combinations of 16 inputs describing the responses of other cell types, the generated disease pattern and the two levels. [Both searches](search.csv) ran for 1,200 steps. We retained the same donor data, direct comparisons and concentrations across rules. Nine cases had enough source readings from different projects after we excluded any project shared with the target. The middle result got the direction right eight times.

## Did that close any of the original 168 gaps?

**No.** All 121 already had an answer under the original rule. The earlier screening test and this comparison have different requirements for repeated measurements and other cell types. The number we can compare across cell types is not a count of newly qualified treatments.

* Without the blood restriction we went from 153 to 239 medicines by dropping the need for an old prediction. Of the 86 additions, 41 had been missing in the original treatment search. None of the additions repeated the gene signal.
* Of the 168 originally incomplete comparisons, 50 lacked a common pair with repeats up to 1.25 µM. 118 had a pair. For 85 the pair exceeded the estimate and for 33 we lacked a usable limit.
* 17 of the gaps could change the [comparison between older lists](https://difflabai.github.io/copd-perturb-gan/searches/#differences). This work settles none of them. Measurements at the wrong levels cannot supply a missing test.

[Every medicine](all_drugs.csv) · [Observed results](outcomes.csv) · [All 44 methods](results.csv) · [Uncertainty](intervals.csv) · [Shared picks](overlap.csv) · [Design](PLAN.md) · [Reproduce](REPLAY.md) · [Earlier comparison](../matched_cells/README.md)
