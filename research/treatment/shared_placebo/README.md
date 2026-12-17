# Did either dose of brexpiprazole prevent fractures?

**We found fracture reports for two ParticleGAN picks.** The trials recorded too few fractures to tell if brexpiprazole or nilotinib protects bones. Both drugs still lack the lab results we need.

![People with reported hip fracture in the first trial, 1 of 116 on placebo, 0 of 73 at 2 mg and 1 of 153 at 3 mg. Femoral neck fracture in the second, 0 of 149 on placebo, 1 of 112 at 1 mg and 1 of 149 at 2 mg.](../../../docs/shared-placebo.svg)

[Find all 329 medicines](medicines.csv) · [Compare the doses](results.csv) · [Check our work](REPLAY.md)

## How many people were affected?

In the first trial, one person at the higher dose and one on placebo had a reported hip fracture. In the second trial, one person at each dose had a fracture at the top of the thigh bone. Neither trial selected people for osteoporosis.

| Trial and outcome | Placebo | Lower dose | Higher dose |
|---|---:|---:|---:|
| [First trial · hip](https://clinicaltrials.gov/study/NCT03548584?tab=results) | 1 of 116 | 0 of 73 at 2 mg | 1 of 153 at 3 mg |
| [Second trial · femoral neck](https://clinicaltrials.gov/study/NCT03620981?tab=results) | 0 of 149 | 1 of 112 at 1 mg | 1 of 149 at 2 mg |

These were studies of agitation in Alzheimer’s dementia. The [first](https://pubmed.ncbi.nlm.nih.gov/37930669/) treated people for 12 weeks. The safety window extended to week 16. The [second](https://pubmed.ncbi.nlm.nih.gov/39369280/) treated people for 10 weeks and monitored adverse events for up to 35 days after the last dose. The label does not establish the cause of either fracture type. The second study also recorded a femur fracture and a pelvic fracture under other labels. We cannot add the counts across different reports.

In a [Parkinson’s trial of nilotinib](https://clinicaltrials.gov/study/NCT02954978?tab=results), one of 25 people in each of three groups had a hip fracture. The number of people with any serious event warrants [a separate look](https://github.com/difflabai/alz-perturb-gan/tree/main/research/treatment/shared_placebo).

## What changes when we compare the amounts directly?

| Higher dose minus lower dose | Difference in percentage points | 95% interval | Allowing for all three comparisons |
|---|---:|---:|---:|
| 3 mg vs 2 mg | +0.7 | −4.4 to +3.6 | −6.6 to +4.8 |
| 2 mg vs 1 mg | −0.2 | −4.3 to +2.9 | −5.8 to +4.1 |

The last column covers both doses against placebo and the higher dose against the lower one for the same outcome. An interval spanning zero leaves room for a difference in either direction. Each study has one placebo group. We used it once for the group count and left it out of the direct comparison of the two amounts.

Neither drug moves up our list. The next useful evidence would count fractures after minor falls and show how well people could keep moving.

## Which gaps could we fill?

Of 168 medicines missing lab results, **27 had at least two drug amounts we could compare** for serious events in 51 trials. Dabigatran etexilate gained an overall serious event comparison.

| Medicines with incomplete lab results | Earlier searches | Added here | Total |
|---|---:|---:|---:|
| Overall serious events vs placebo | 79 | 1 | 80 |
| Selected events related to the disease | 29 | 4 | 33 |

Armodafinil, cariprazine, lurasidone and nilotinib each gained a selected fracture report in this comparison. A report alone cannot show whether a medicine works. The second row includes the [older event pairs and two-group search](../trial_events/README.md). A medicine can appear in both rows.

ParticleGAN picked both brexpiprazole and nilotinib. Brexpiprazole’s [lowest gene test](../exposure_gaps/README.md) was above the estimated free drug level in blood. Nilotinib had only one test in range. Telmisartan was a third ParticleGAN pick with a dose comparison. Rabeprazole was the only one of the five [lab plans](../active_parent/README.md) in this comparison.

These are group assignments from published research. They tell us neither how much active medicine reached the tissue nor what anyone should take. No lab result, prediction or missing value changed. [Study groups](arms.csv) · [Coverage](coverage.csv) · [Project report](https://difflabai.github.io/osteoporosis-perturb-gan/#shared-placebo)
