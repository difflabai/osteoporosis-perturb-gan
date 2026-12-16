# Could drug binding explain the missing osteoporosis results?

**81 of 82 possible additional comparisons still miss the gene target.** Only acalabrutinib met the gene target twice. We lack matching growth measurements. Azacitidine still depends on the blood study. We found no new reason to try a drug in people.

We compared what was added to the dish with the peak amount of free drug in blood. Some of the drug in the dish may have bound to proteins. We asked what would change if cells actually saw less drug. **These are hypothetical comparisons.** We kept all [329 reported decisions](../exposure_gaps/current.csv) unchanged.

## What would help with the 168 open comparisons?

| First problem to solve | Medicines |
|---|---:|
| Need more lab readings at any blood level | 17 |
| Have two readings but no blood measurement | 28 |
| Need lower lab readings even if we use total drug in blood | 39 |
| Some existing blood estimates already cover two readings | 2 |
| Allowing for binding could bring two readings into range | 82 |
| **Still open** | **168** |

We assume the drug is at least as available in the dish as it is in blood. That can be wrong. We also checked every possible cutoff without that assumption. Among the 82 comparisons in the last group, 64 have at least one possible pair with usable samples from two or more plates at both levels. These repeat samples do not add people.

[Find a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Results for every medicine](limits.csv) · [Methods and checks](REPLAY.md)

## Which medicine needs a closer look?

**Acalabrutinib needs two things.** We need to know how much was free in the dish and whether the cells kept growing at the same levels. Its estimated free peak in blood was 0.0313 µM. Two higher lab tests at 0.0391 and 0.156 µM met the gene target using both our original comparison and ParticleGAN. Each has three usable plates, combined into one profile. A separate comparison using cells that break down bone gave weaker scores at both levels. We would need to see less bone breakdown without losing bone formation or cell function.

**Duvelisib** already fell short at the levels we could compare. An alternative pair needs an unusually large adjustment, at least 93% of the way from free to total peak in the main estimate. It has no matching growth data either. **Azacitidine** remains dependent on the study. Some blood peaks reach the two levels and others cannot, even with this adjustment. An earlier estimate for pralatrexate briefly overlaps a favorable pair, but those gene readings share one growth test and the [combined blood measurement](../bounds/clinical.csv) selects different levels.

[Every potentially favorable pair](review.csv) · [Original and separate gene results](../extended/signals.csv.gz) · [Why a brief peak matters](../coverage/README.md#why-one-peak-changed-the-answer)

Even if we ignore the blood limit entirely, none of the 168 open comparisons has a pair that clears both checks under the original selection rule. A new result would have to come from better lab evidence. No test here measured fractures.

## Can we predict what was free in the dish?

**We do not have a reliable substitute for measuring it.** In 35 comparisons for 13 medicines, the observed fraction was lower in the dish than in blood five times. The simple binding estimate missed by a typical factor of 1.76. Using other drugs tested in the same medium did slightly better at 1.62. Neither can establish the missing measurements for these experiments.

[Measured values and predictions](errors.csv) · [Model comparison](benchmark.csv) · [Analysis plan](PLAN.md) · [What to measure next](../exposure_gaps/README.md)
