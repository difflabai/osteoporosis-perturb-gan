# Did we find more comparisons near likely blood levels?

**We could compare 591 more drug pairs.** Among the clearest new pairs, only pralatrexate reached the gene target on a repeat test. Other tests found poor cell growth. We’d set it aside.

![We can check 663 drug pairs at identical levels and 591 more at similar fractions of the two blood estimates.](../../../docs/blood-bands.svg)

[Look up all 1,254 pairs](lookup.csv) · [Which medicines had data?](coverage.csv) · [Gene results](levels.csv) · [Growth results](growth_sources.csv)

## What changed for osteoporosis?

We matched 48 medicines in 1,021 pairs. Among the 148 clearest new comparisons, the order repeated 78% of the time. After excluding every pair with a growth warning in the other screens and choosing the clearest quarter again, it fell to 66%.

In the 148 clearest new pairs, 136 had two misses on the repeat plates. The other 12 all involved pralatrexate. The same drug supplied all 33 above-target repeats among the 256 clearest pairs overall. Its gene changes repeated at 0.37037 and 1.11111 µM. Both missed a [second bone pattern](../individual_wells/README.md). Neither level tells us how well bone cells function.

We found 366 new pairs without a recorded warning. Among the 92 with the biggest differences, neither drug met the gene target on the repeat plate. Missing growth readings still matter.

**Why we wouldn’t advance pralatrexate.** Both gene tests relied on a single [PRISM measurement](../growth_panels/prism.csv) at 0.625 µM. It gave 86% of control. An [earlier run](../growth_panels/earlier.csv) gave 21% at that very same concentration and material ID. Two [NCI screens](../growth_panels/nci.csv) at 1 µM gave 52% and 21% of control. They use different methods. These are cancer cell tests, and they tell us nothing directly about fracture prevention.

## How did we get more out of the lab tests?

The same concentration can be too high for one drug and well within reach for another. We matched readings at similar fractions of the estimated peak level of free drug in blood. Both had to be between a quarter and the full peak. One fraction could be at most twice the other. Neither estimate tells us how much active drug reaches the tissue.

The exact comparison uses the same concentration for both medicines anywhere within their estimated limits. The new comparison can use a different concentration for each drug. A pair can qualify both ways. We counted 430 such pairs once. The chart combines both sets.

| Which pairs? | Clearest quarter | Drugs kept | All pairs correct | Quarter correct |
|---|---:|---:|---:|---:|
| Same concentration | 166 of 663 | 56 | 64.5% | 73.1% |
| Similar fraction of peak | 256 of 1,021 | 48 | 60.7% | 74.0% |
| New pairs only | 148 of 591 | 47 | 62.3% | 78.2% |
| Four different plates | 240 of 960 | 48 | 60.7% | 76.1% |
| Fits both peak estimates | 242 of 968 | 47 | 59.9% | 73.2% |
| Upper half only | 132 of 527 | 33 | 55.0% | 66.9% |
| No quarter floor | 375 of 1,500 | 60 | 61.6% | 74.0% |

The clearest quarter has the largest difference between the two first readings. We then checked which scored higher on another plate. Each drug gets equal weight. The clearest new pairs did better than 996 of 1,000 draws from drug-free samples. Yet the 95% range for the gain over keeping all new pairs ran from −0.2 to +28.4 percentage points across chemical families. Every drug reused its well position. Swapping both first and repeat plates for the main group reduced agreement from 74% to 69%. We would want a fresh check.

## Could ParticleGAN improve the comparison?

On the same 696 eligible comparisons the measured scores got 68% right. The two fixed ParticleGAN searches got 65% and 66%. The ParticleGAN gene pattern alone gave essentially the same order as the measured pattern.

| Method | All pairs correct | Quarter correct | Drugs kept |
|---|---:|---:|---:|
| Direct score | 60.6% | 67.5% | 40 |
| Solvent adjustment | 60.2% | 66.2% | 40 |
| ParticleGAN pattern | 60.2% | 67.1% | 40 |
| CellGemma measured | 42.5% | 44.3% | 40 |
| CellGemma generated | 43.2% | 45.6% | 40 |
| Other cells | 56.4% | 62.6% | 40 |
| Measured regression | 62.2% | 69.4% | 40 |
| Regression | 62.3% | 69.1% | 40 |
| ParticleGAN search 1 | 58.3% | 64.8% | 40 |
| ParticleGAN search 2 | 58.6% | 65.7% | 40 |

The pattern uses the ParticleGAN version of the disease score. The searches combine multiple signals, including CellGemma, with the weights already learned in the [high-level comparison](../close_calls/README.md). Each method could choose its own quarter. We kept missing predictions out of this table. A reliable order could help us decide which readings to repeat. It cannot fill in the missing drug tests.

[Study plan](PLAN.md) · [Additional checks](GROWTH.md) · [Drug-free pairs](background.csv) · [Uncertainty](ranges.csv) · [Reproduce](REPLAY.md)
