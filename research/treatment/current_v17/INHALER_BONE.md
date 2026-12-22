# Should our budesonide result change how we judge fracture risk?

**No. Our model’s warning was unreliable.** We flagged budesonide for a closer look at bone loss. The choice changed in 304 of 343 comparisons that described exactly the same drugs. In the largest one-year comparison, fractures were reported in **46 of 2,144** people with budesonide and **44 of 2,125** without it.

**Writing the same amount two ways changed our warning.** We would drop the drug-specific flag. The hip scan result still warrants a closer look at longer follow-up. [See both entries side by side](INHALER_PLASMA.md)

**Why keep the question open?** A smaller study found a little more hip bone loss with budesonide. It could have been a chance difference. The study excluded people with severe osteoporosis and a single year says little about long-term fracture risk. The next useful comparison would track fractures and loss of independence over several years in people who already have fragile bones.

![The original model flagged budesonide. Of 343 combinations of equivalent chemical descriptions, budesonide was flagged 39 times, fluticasone furoate 134 times and fluticasone propionate 170 times. One-year fracture percentages were similar in ETHOS.](../../../docs/inhaler-bone.svg)

## Why did we flag budesonide?

We asked which of three inhaled steroids looked least protective in two bone cell models. The first result came mostly from the cells that break down bone. Using only the cells that form bone picked fluticasone furoate. Switching from ParticleGAN to the measured or compressed tissue also picked budesonide when using both cell types. This is a check we chose for the project. It gives no information about whether a regulator is reviewing a product.

**Changing only the writing was enough.** With both other drugs fixed, five of six rewrites of budesonide changed the pick to fluticasone furoate. If we averaged the scores instead, fluticasone propionate took the slot. No name, concentration or molecular identity changed. We would not single out one drug for extra monitoring from this result.

## What did the hip scans show?

In the [one-year KRONOS extension](https://pmc.ncbi.nlm.nih.gov/articles/PMC6664772/#Tab2), hip density fell by **0.87%** with budesonide added and **0.32%** with just the other two inhaled medicines. The 0.55-point difference barely passed our 0.5-point threshold for follow-up. The 95% interval ranged from 1.30 points worse to 0.21 better. Changing the threshold to 0.6 would flag none of the three drugs. The study’s main bone test was at the spine.

A steroid can also reduce attacks that require treatment. The [COPD analysis](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/INHALER_BONE.md) looks at who might benefit. The scan and flare-up studies used different groups. We cannot calculate a combined benefit for any one person.

These results do not establish which inhaler is safest or support changing treatment.

**What about longer use?** Five people on budesonide and three on placebo had a new spine fracture in a three-year study. Nearly half lacked paired spine X-rays. [Three unobserved cases could change the direction](INHALER_TRIALS.md#did-longer-follow-up-settle-the-bone-question).

[Compare the trials, fractures and pneumonia](INHALER_TRIALS.md) · [See what changed our ranking](INHALER_MATCH.md) · [Check the original plan](INHALER_BONE_PLAN.md)
