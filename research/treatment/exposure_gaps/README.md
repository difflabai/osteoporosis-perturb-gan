# Could blood studies close the gaps in our osteoporosis search?

**We could check three more medicines. All three fell short.** Of 329 medicines, 160 fell short, 168 still lack data and one, azacitidine, depends on which study we use. These comparisons cannot tell us whether a drug prevents broken bones.

| What we could now check | Gene result | Usable plates at each level |
|---|---|---|
| [Doxapram](https://pubmed.ncbi.nlm.nih.gov/3360049/) | Fell short | 2 and 2 |
| [Avanafil](https://pmc.ncbi.nlm.nih.gov/articles/PMC9291160/) | Fell short | 1 and 1 |
| [Nalbuphine](https://pubmed.ncbi.nlm.nih.gov/3691617/) | Fell short | 1 and 1 |

Only doxapram had repeats at both levels. It still fell short when we halved or doubled the estimates. For the other two, halving the lower estimate leaves just one reading. We would need more samples and better exposure data to draw a firmer conclusion.

ParticleGAN picked **brexpiprazole** in its first ten. Even allowing the highest [reported peak](https://clinicaltrials.gov/study/NCT06036108?tab=results) and 1.5% free drug, we reach only 0.013 µM, below our first reading at 0.041 µM. This remains an unanswered prediction. A more relevant experiment would measure bone breakdown and bone formation together in cells from several people and check for damage at the same exposure.

[Look up all 329 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#blood-data) · [What changed for each medicine](updates.csv) · [Blood measurements and sources](thresholds.csv) · [Patient studies](../direct_trials/README.md)

## What did we learn?

We applied human measurements to **13** previously open comparisons. Three could be assessed, 6 had every lab reading above the blood estimates, and 4 still lacked a clear pair. A lab test above the blood estimate stays open. We still have no usable estimate or upper limit for **30** medicines. [All earlier blood gaps](inventory.csv) · [All current results](current.csv)

None of the six new comparisons across the three projects came from the original top tens. The frozen ParticleGAN 0.18.1 scores agreed with all six gene shortfalls. Both methods used the same drug measurements. We learned which tests can be compared. The results do not tell us which method is better.

## Repeat measurements

**121 of the 160 shortfalls held up** when we required usable samples from at least two plates at each level. We could check 115 at the original levels and 6 at other levels. 39 still need repeats. We count azacitidine separately because the blood studies disagree. Repeated plates cannot tell us how many people would benefit. [Repeat counts](quality.csv) · [How we checked](../quality/REPLAY.md)

## Which level first?

Checking the lower level first would have saved **153 second measurements in 160 comparisons**. All of these fell short, so that saving may overstate what to expect in a new search. For **41** open comparisons the higher reading already missed the gene target. Testing just its lower partner cannot change that pair. [Individual pairs](pairs.csv) · [Missing partners](partial.csv) · [Original model comparisons](../first_result/README.md)

## Shared measurements

For **23 medicines** in this project, we already have growth data at levels where new gene readings could settle a comparison. 8 were in the top ten for at least one ranking. [See the tests in order](stages.csv) · [All levels and growth results](measurements.csv) · [How much uncertainty is left between methods](bounds.csv)

Across all three projects, **65 medicines** give us **99** possible comparisons. Two need one gene reading each. The other 97 need two. A choice of five levels covers all 97, using two per comparison. Choosing from two levels alone covers 93. We still need 196 cell-specific readings before repeats. Only 19 of the 97 had a second original blood reference. Using all the recorded estimates together leaves 96 of 97 with a plan. [Every combination](grid.csv)

![Two levels cover 93 of 97 comparisons. Five cover 97, with 82 reaching at least a quarter of the estimated peak.](coverage.svg)

[What we counted](PLAN.md) · [Sources, exclusions and reproduction](REPLAY.md) · [Earlier comparison](../common_levels/README.md)

These are research questions. Blood measurements in different populations and formulations cannot establish sustained tissue exposure, safety or treatment benefit.
