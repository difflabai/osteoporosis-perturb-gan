# Did a second study confirm the melatonin result?

**Melatonin’s benefit at the hip is still uncertain.** The first trial found less bone loss at one hip site. We found a second trial with usable hip scans from only 18 of 27 people. The results went in opposite directions in the two exercise groups.

![Two small groups disagreed. Melatonin −0.10 and Placebo +0.04 for light resistance · 9 scans. Melatonin 0.00 and Placebo −0.10 for heavy resistance · 9 scans. Change in T-score at the femoral neck after one year. Higher is better.](../../../docs/trial-check.svg)

[Explore the results](https://difflabai.github.io/osteoporosis-perturb-gan/trials.html) · [Trial groups](pairs.csv) · [How to check the numbers](REPLAY.md)

## Did we find more comparisons?

**Yes. We went from 6 to 7 of the 168 medicines with missing lab data.** The one medicine with a first comparison was raloxifene. We also found another trial for melatonin. These comparisons can change which questions we pursue. The missing lab measurements remain missing.

We searched **7,958 additional randomized trials**. The earlier [parallel trial search](../other_trials/README.md) missed studies in which people switched treatments, studies with more than one assignment and even some ordinary trials with the wrong design label. We checked the actual groups, then compared results for the same outcome with and without a single drug.

| Medicines | Earlier comparisons | First comparison here | Total with comparisons |
| --- | ---: | ---: | ---: |
| 168 with missing lab data | 6 | +1 | 7 |
| All 329 | 11 | +1 | 12 |
| 91 on at least one top ten | 2 | +0 | 2 |

3 additional trials provided comparable summaries for 4 medicines. **2 trials involving 2 medicines studied people with low bone density.** We checked the exercise groups and the fracture trial separately from a diabetes study. We count a medicine once even if several trials studied it. These are counts of available evidence across different populations and outcomes. They cannot establish benefit or guide someone’s treatment.

## What changed for melatonin?

**We’d lower its priority for a new fracture study.** In [81 postmenopausal women with low bone mass](https://pubmed.ncbi.nlm.nih.gov/26036434/), the earlier study found a 1.4% advantage in bone density at the neck of the thigh bone after one year. We found [another one-year trial](https://clinicaltrials.gov/study/NCT04233112?tab=results) that tested both exercise and melatonin. Holding the exercise program constant lets us isolate the drug comparison.

| Exercise group | Change with melatonin | Change with placebo | Difference, approximate 95% interval |
| --- | ---: | ---: | ---: |
| Light resistance | −0.10 (4 people) | +0.04 (5) | −0.14 (−0.30 to +0.02) |
| Heavy resistance | 0.00 (3 people) | −0.10 (6) | +0.10 (−0.11 to +0.31) |

These are changes in the **T-score** at the femoral neck. A higher score means denser bone. The earlier percentage change and these scores have different units, so we left them separate.

* **Who finished?** Of 27 people with osteopenia, 19 finished. One couldn’t have the hip scan because of implants. Only three of seven in the active loading plus melatonin group had that scan. The registry reports no serious events among the 19 in its safety table. We cannot infer safety for all 27.
* **Could the difference be chance?** Both intervals include zero. The group of three had a reported standard deviation of 0.0, likely affected by rounding. Allowing more variation [widens both intervals](uncertainty.csv). We don’t know if exercise changes how well the drug works.
* **What about the spine?** The [paper](https://pubmed.ncbi.nlm.nih.gov/41059603/) highlighted improvement within the group that received both treatments. The registry shows mean spine T-score changes of +0.1 on both melatonin and placebo with active loading. For the whole hip the corresponding changes were −0.1 and +0.03. Improvement from a person’s own starting point cannot isolate a drug effect.

Before committing to a large trial we’d want consistent drug-specific effects across comparable groups, including follow-up of people who stopped. Neither trial establishes fewer fractures.

## A comparison that did show fewer spinal fractures

**Raloxifene is an established treatment.** We almost missed [this study](https://clinicaltrials.gov/study/NCT00205777?tab=results) because the registry labels it as a single group. The initial randomized phase actually included raloxifene and placebo in postmenopausal women with osteoporosis. The [three-year paper](https://pubmed.ncbi.nlm.nih.gov/18665787/) also reported more blood clots, leg cramps and widening of blood vessels with active treatment.

| New spinal fractures over three years | Raloxifene | Placebo | Hazard ratio, 95% interval |
| --- | ---: | ---: | ---: |
| Prior spinal fracture | 2.74% | 4.80% | 0.574 (0.340 to 0.968) |
| No prior spinal fracture | 1.84% | 3.13% | 0.592 (0.289 to 1.212) |

These are the reported percentages and time-to-event comparisons, using the trial’s fracture analysis. We didn’t convert percentages to event counts, compare its unequal follow-up extensions for safety, or infer a difference in efficacy between the two subgroups. Results for spinal fractures cannot establish prevention of hip fractures.

In a [separate diabetes trial](https://clinicaltrials.gov/study/NCT00879970?tab=results) we kept **pioglitazone and rosiglitazone** separate. The study recorded fractures in 2 of 541 on placebo, 2 of 392 on pioglitazone and 3 of 399 on rosiglitazone over at most 162 days. This offers little precision. It does not resolve the [other fracture concerns](../other_trials/README.md).

## What did the models add?

None of the 33 lists gained a comparison in the extra trials. The drug with a first comparison was raloxifene, an established treatment for osteoporosis. None of the five retained lab proposals gained a trial comparison either. The model lists cannot be distinguished using these results.

We compared the same [33 saved lists](../../rounds/2026-12-15-products/picks.json), including both ParticleGAN 0.18.1 runs and the rules using measured data in their place. We did not fit to these outcomes. None of the lists gained a first comparison in the target patients. More trial coverage cannot show a model win when lists choose the same medicines or tests measure different things.

[All medicine IDs](medicines.csv) · [Every list](coverage.csv) · [Which lab tests remain?](../active_parent/README.md) · [Plan](PLAN.md)
