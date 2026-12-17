# Did capsaicin prevent hip fractures?

**We found fracture reports for 18 more medicines.** None came from a trial that listed osteoporosis or low bone mass. Two knee pain trials recorded one hip fracture each, on opposite sides. That’s too little to tell whether capsaicin protects bones.

![Serious hip fractures in two knee pain trials. Trial 1, 0 of 189 on capsaicin and 1 of 136 on placebo. Trial 2, 1 of 184 and 0 of 140. Too few to infer protection.](../../../docs/trial-events.svg)

[Find a medicine](lookup.csv) · [All group counts](results.csv) · [Check the method](REPLAY.md)

## How many people had a serious hip fracture?

| Trial | Capsaicin | Placebo | Difference in percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| [First knee pain trial · 1 year](https://clinicaltrials.gov/study/NCT03429049?tab=results) | 0 of 189 | 1 of 136 | −0.74 (−4.05 to +1.35) |
| [Second knee pain trial · 1 year](https://clinicaltrials.gov/study/NCT03660943?tab=results) | 1 of 184 | 0 of 140 | +0.54 (−2.16 to +3.01) |

A negative difference means a smaller share of people reported the event on the drug. An interval that includes zero leaves room for no difference. We chose the examples after seeing the reports. These intervals describe individual comparisons among many, so a striking result could be a chance finding.

## Why we would keep looking

The [first trial](https://clinicaltrials.gov/study/NCT03429049?tab=results) tested an injection into the knee. The [second](https://clinicaltrials.gov/study/NCT03660943?tab=results) studied repeat dosing. The active comparison is specific to those studies. It does not establish anything about dietary capsaicin or a different formulation. We counted only the hip fracture term here. The first trial also lists a hip socket fracture under another term. We do not know whether the same person can appear under multiple labels.

Both trials studied knee pain. They did not tell us whether the people affected had osteoporosis, what caused the fracture or whether people kept their mobility. A comparison that identifies fractures after minor falls would be more useful. [Two other trials used dedicated fracture forms](../matched_trials/README.md).

## What did we gain for osteoporosis?

**We could compare overall serious events for 79 of 168 medicines with incomplete lab results.** That includes 74 without an earlier direct clinical measure in this project. 87 have neither a direct measure in that search nor an overall serious event comparison in this one.

| Among the 168 | Medicines |
|---|---:|
| At least one comparison for any serious event | 79 |
| With an observation period reported | 69 |
| With a clear window of at least 24 weeks and 100 people per group | 5 |
| With a fracture of the hip, spine, wrist, radius or upper arm | 25 |
| With that report and a related condition in the registry | 0 |

Of the 25, 24 had a serious event report and 5 had another event report. Some had both. Applying the same event dictionary to the [earlier pairs](../other_trials/event_pairs.csv) gives 11 medicines. This search adds 18. We retain 4 earlier medicines that this search missed. **29 medicines have a relevant event comparison across the two searches.** The two searches used different study designs and reporting rules.

None of the trials here listed osteoporosis, low bone mass or another of our bone conditions. If a trial did not report a fracture, we cannot assume no one had one. Unlisted events remain unknown. These data cannot establish that the drug caused an event or prevented one.

## Did it help with the [planned lab tests](../active_parent/README.md)?

Colchicine and rabeprazole have overall serious event totals. Neither had a selected fracture report in this search. CellGemma and ChemBERTa picked colchicine. Neither list tells us if it prevents fractures. We still lack a qualifying placebo comparison for dabrafenib here.

We kept the original drug lists and lab results unchanged. A placebo comparison of reported events cannot replace a gene measurement or establish a new clinical use. [Coverage by list](coverage.csv) · [All accepted studies](cohort.csv) · [The original question](https://difflabai.github.io/osteoporosis-perturb-gan/#trial-events)
