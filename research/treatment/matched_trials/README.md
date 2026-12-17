# Did rosiglitazone prevent fractures?

**We found no clear fracture protection.** Two Alzheimer’s trials recorded fractures on dedicated forms. We recovered counts for **2,947 people** in the safety groups. At the higher dose, a larger share of people on rosiglitazone had a fracture in both studies. The studies are too small to settle whether the drug caused that difference.

![Fractures per 1,000 people over 48 weeks. Placebo, lower dose and higher dose were 24, 28 and 37 in study 1, and 35, 27 and 39 in study 2.](../../../docs/matched-trials.svg)

**Why this drug?** Both final ParticleGAN lists for [Alzheimer’s](https://difflabai.github.io/alz-perturb-gan/#matched-trials) picked rosiglitazone. Neither the model nor any other [bone list](picks.csv) picked it in the top ten. The source of the fracture comparison is a side-effect check in people with Alzheimer’s. They were not selected for osteoporosis. We would keep rosiglitazone off the list for fracture prevention.

## What we could recover

The public safety tables separate hip, wrist and other injuries. One person can appear several times. In the full study reports, we found **93 people with at least one new fracture** during treatment across the two longer studies. They had 102 fracture events. The forms include fractures after trauma as well as those without reported trauma and those where the cause was unclear.

| People with at least one fracture | Placebo | Lower dose, 2 mg | Higher dose, 8 mg |
|---|---:|---:|---:|
| [Study 1](https://www.gsk-studyregister.com/trials/AVA102672) · 48 weeks | 12 / 496 | 14 / 494 | 18 / 489 |
| [Study 2](https://www.gsk-studyregister.com/trials/AVA102670) · 48 weeks | 17 / 487 | 13 / 490 | 19 / 491 |
| [Separate study](https://www.gsk-studyregister.com/trials/105640) · 24 weeks | 3 / 165 | 2 / 166 | 0 / 165 |

At the **lower dose**, one 48-week study found about four more people with fractures per 1,000 and the other found eight fewer. Our combined risk ratio was **0.93**, with a 95% interval of **0.55 to 1.56** assuming the same effect in both studies. At the **higher dose**, there were about 13 and 4 more people per 1,000. The combined risk ratio was **1.28** (**0.79 to 2.06**). A ratio of one would mean equal risk. With only two studies, allowing for different effects widens both intervals substantially. The same placebo group serves both comparisons within a trial. We kept the 24-week study out of both estimates.

## Why the registry alone was insufficient

The [serious-event terms](terms.csv) in study 1 could represent between **3 and 7** people with fractures on placebo. The form gives **12**. This makes sense because the form includes fractures regardless of severity. The two sources can cover different periods as well. We could calculate a range for the listed serious reports, but could not recover all fractures by adding those reports together. Missing rows for nonserious fractures do not imply zero.

**Other evidence adds to the concern.** A [14-week study](https://pubmed.ncbi.nlm.nih.gov/21367933/) reported greater loss at the narrow part of the hip on rosiglitazone, with an uncertain difference. In a [longer diabetes study](../other_trials/SOURCE_CHECKS.md), adding rosiglitazone to metformin led to 1.5 percentage points more loss at the whole hip by week 80. We excluded the disputed spine labels and kept the different sites and populations apart. In [ADOPT](https://pubmed.ncbi.nlm.nih.gov/18223031/), women with type 2 diabetes had more fractures on rosiglitazone than on either of two other diabetes medicines. These separate trials should not be treated as extra placebo groups.

A reason to reconsider would require fewer fractures in people at risk of osteoporosis and acceptable harms. Neither a gene change nor these incidental safety findings could establish that result. The original gene comparison still lacks two levels within our blood estimate.

[Source counts](form.csv) · [Absolute differences and intervals](absolute.csv) · [Combined estimates](combined.csv) · [How we checked](REPLAY.md) · [Back to the search](https://difflabai.github.io/osteoporosis-perturb-gan/#matched-trials)
