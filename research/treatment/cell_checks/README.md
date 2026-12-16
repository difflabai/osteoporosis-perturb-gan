# Did the bone cell results change which drug to pursue?

**No.** Two medicines cleared both the bone formation marker and cell activity checks. Decitabine was tested at nearly four times the estimated free peak in blood. We still lack the concentration for azacitidine.

![Azacitidine and decitabine met both targets. Gemcitabine’s marker was 356% but cell activity was 75%. Valproic acid had low activity and no marker result.](../../../docs/cell-tests.svg)

[Look up the medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#cell-results) · [All cell readings](cells.csv) · [Blood and gene comparisons](comparison.csv)

## Why does the drug level matter?

We matched 19 compounds in [a study of bone-forming cells](https://doi.org/10.1038/s41598-018-34511-7). Four were in our original product search. We traced **five** of the 19 to concentrations printed in [two supplementary tables](https://pmc-oa-opendata.s3.amazonaws.com/PMC6215020.1/41598_2018_34511_MOESM1_ESM.pdf#page=7). Those tables cover selected examples. We left all other concentrations blank.

| Listed medicine | What the comparison changed |
|---|---|
| Azacitidine | The marker reached 141% of control and cell activity stayed above 80%. Without a drug level we can’t compare that result with the [conflicting growth tests](../growth_panels/README.md). |
| Decitabine | The study used 2.5 µM for 24 hours. Our free blood estimate was 0.644 µM at peak. We have no evidence here for the same effect at the lower exposure. |
| Gemcitabine | The experiment used 0.07 µM, within the blood estimate. The strongest marker reading came with day 14 activity of only 75%. A different growth panel also raised a warning near that level. |
| Valproic acid | The formation reading was missing. Initial cell activity was 55% of control. |

We measured the bars in the study’s figures and repeated the comparison allowing for uncertainty in reading them. All four decisions held. The marker was alkaline phosphatase per unit of DNA. Activity was a metabolic test, which cannot by itself establish whether the cells stayed healthy.

**What could move this forward?** A result showing less bone breakdown while preserving mineral formation at a tolerable exposure. Neither cell marker establishes fewer fractures. [Why exposure duration matters](../coverage/README.md) · [Safety and exposure evidence](../repurpose/README.md)

## What else did we learn?

Across both product lists, **nine of 329 medicines** had a match. Two of the 168 missing comparisons, ruxolitinib and vismodegib, had low formation markers in a different study. Ruxolitinib was tested above our estimate and vismodegib above even our upper bound. We cannot infer harm at clinical exposures.

The [other study](https://doi.org/10.1186/s13287-018-1068-x) reported a formation marker after ten days. It lacked a matching independent cell activity check. We kept its 16 matches separate. Nine were at or below 70% of control. Among the 19 in the first study, 11 met both targets. Only five had a recorded concentration and we lacked a free blood estimate for three of those five.

Among all 35 matches we could compare 17 with a gene measurement near the same level. Only entinostat met the joint cell target and also had a nearby gene result. Its gene readings missed and the growth panel raised a warning.

## Did we have enough data to compare models?

**Four ranked medicines in two chemical families cannot tell us which list of ten is better.** We kept their individual results instead. The original ParticleGAN searches picked azacitidine, which still has conflicting growth results. [All four](eligible.csv) · [Original gene rankings](../repurpose/README.md)

[How we tested this](REPLAY.md) · [Decisions by medicine](lookup.csv) · [Main results](../../../README.md)
