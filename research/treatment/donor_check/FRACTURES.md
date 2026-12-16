# Is pitavastatin worth a closer look for fracture prevention?

**Yes, for a better comparison of existing records.** We found an unusually consistent change in blood cells. The lab concentration was about 1,000 times one estimate of free drug in blood. The randomized records we found can’t tell us whether pitavastatin prevents fractures. This gives no reason to start or switch a medicine.

**What would change the answer?** Count people who had a first fracture after a minor fall in the largest randomized study. Separate hip and spine fractures from dislocations, serious accidents and repeat reports. Then compare pitavastatin with other statins using independent data from people with similar reasons to be treated. These are two different questions.

[Our donor comparison](README.md) · [Chemical records](identity.csv) · [Blood calculations](pitavastatin.csv) · [31 trials and the bone study](registry.csv) · [Counts by arm](terms.csv) · [Uncertainty](serious.csv) · [Plan](PITAVASTATIN.md)

## Why it came up

1. We looked beyond the original list at all 141 test compounds in [OP3](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE279945). Of 121 with enough cells from three people, five cleared our bone gene target in all three people. In each person, pitavastatin ranked first in its row and column of test wells. It passed with both our measured pattern and the ParticleGAN pattern. These are two ways to read the same experiment.
2. Atorvastatin, the other statin on those plates, cleared the target in one of three. But pitavastatin also passed in two of three T-cell samples. The share of myeloid cells fell below 80% of the comparison share in two donors. Requiring 50 cells left only two donors. Both passed. The drug sat in the same well position in every plate. We cannot rule out a position effect, a change in which cells remained, or a general stress response. [Measurements](other_cells.csv) · [All 141 compounds](layout.csv)
3. The lab used 1 µM. A [pharmacology review, page 6](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2017/208379Orig1s000ClinPharmR.pdf#page=6) reports a mean peak of 82 ng/mL for the calcium formulation and 99.5–99.6% binding. Dividing by 421.468 gives 0.195 µM total. The unbound estimate is 0.00078–0.00097 µM. Using a [higher unbound fraction of 0.6% in a separate study](https://www.accessdata.fda.gov/drugsatfda_docs/label/2022/022363s020lbl.pdf#page=10) still gives a gap of about 857 times. These are illustrative estimates of a blood peak. We don’t know free exposure inside the cells, in bone or in the lab medium.
4. We checked the chemistry. The OP3 record names the calcium salt but gives the [parent structure](https://pubchemlite.lcsb.uni.lu/e/compound/5282452). The separate LINCS calcium record yields two matching parents after removing calcium and neutralizing. The original six THP1 readings instead used BRD-K75958547. Its recorded key agrees, but the structure text omits double-bond geometry. We retained this disagreement. Even if those readings were accepted, the lowest at 0.0095 µM exceeds all three free estimates. No readings entered our original 329 results.

We selected this lead **after** looking at the wider plate. An [earlier mouse and cell study](https://www.sciencedirect.com/science/article/pii/S0753332221004790) also examined bone resorption. Neither experiment measured fractures in people.

## How much do the human results tell us?

A [Taiwan insurance cohort, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC13769957/#table2-1759720X261493035) compared 9,940 pitavastatin users with 39,760 matched users of other statins. The headline combines diagnoses of osteoporosis and fractures. The adjusted hazard ratio was 0.72 (95% interval 0.63–0.82). For hip fractures alone there were 28 vs 174, with a ratio of 0.64 (0.43–0.96). Prescribers and patients chose treatments. Differences in health, diagnosis, risk of falls and other care can remain after matching.

We then [fixed our registry search](PITAVASTATIN.md) before counting reported events. We checked 31 records returned by the intervention query. None reported fractures as a named outcome measure. Ten were direct parallel randomized comparisons with another statin. Three of those ten listed a serious fracture term. The remaining seven supply no usable fracture count. **An absent term is unknown.** The [dedicated bone study](https://clinicaltrials.gov/study/NCT06359353) enrolled 70 in a single group and had no posted results in our snapshot.

| Study | Serious event label | Pitavastatin | Comparator |
| --- | --- | ---: | ---: |
| [Older adults](https://clinicaltrials.gov/study/NCT00257686?tab=results) | Femoral neck fracture | 1 / 641 | 0 / 301 on pravastatin |
| [Diabetes](https://clinicaltrials.gov/study/NCT00309751?tab=results) | Humerus fracture | 0 / 275 | 1 / 137 on atorvastatin |
| [HIV](https://clinicaltrials.gov/study/NCT01301066?tab=results) | Multiple fractures | 1 / 126 | 0 / 126 on pravastatin |

These studies had 12-week primary outcomes. Their adverse event tables lack a separate duration. We combined dose arms within a study for a drug-level description. The [diabetes extension](https://clinicaltrials.gov/study/NCT00344370?tab=results) listed a rib fracture in 1/143 vs 0/71. Its participants came from the earlier study. We kept it separate. No pooled risk estimate.

### What about the trial with 7,769 people?

[REPRIEVE](https://clinicaltrials.gov/study/NCT02344290?tab=results) compared pitavastatin with placebo in adults living with HIV. Median follow-up was 5.6 years. Its tables group several injuries together and can count a person in more than one group. These were serious adverse event categories. They cannot identify a first fragility fracture.

| Published categories included | People on pitavastatin, of 3,888 | People on placebo, of 3,881 | Possible difference per 1,000 |
| --- | ---: | ---: | ---: |
| Limb fractures and dislocations | 43 | 50 | −1.8 |
| Limb, pelvis or spine, including dislocations | 43–48 | 50–54 | −2.9 to −0.5 |
| All eight terms mentioning fracture, including complications | 43–63 | 50–64 | −5.4 to +3.3 |

Negative means fewer people with **a listed event** on pitavastatin. For each arm the largest count gives the minimum number of people. The sum gives the maximum if nobody appears twice. Pair the low count in one arm with the high in the other. These bounds address overlap only. They do not identify the number of actual fractures.

Sampling adds more uncertainty. For the middle row, combining the outer ends of two approximate 95% intervals gives **−7.9 to +4.5** per 1,000. For the broadest row it gives **−10.8 to +8.8**. We used Newcombe differences of Wilson limits without continuity correction. This is a sensitivity calculation under equal ascertainment, without time-to-event adjustment or simultaneous coverage guarantees. The [walking and grip substudy](https://clinicaltrials.gov/study/NCT03070223?tab=results) likewise showed no clear difference in annual change in walking speed or grip (interaction p values 0.61 and 0.80). These people are part of the same trial.

The [other cognitive trial](https://clinicaltrials.gov/study/NCT00548145?tab=results) also turned up in our search. It stopped early, had no masking and reported a 12-month score for 17 vs 16 people. Higher scores are worse. Group means rose 1.61 vs 1.09 points. This small, incomplete comparison with another lipid medicine gives no clear cognitive benefit. [Separate outcomes](other_outcomes.csv)

## The missing comparison

The [ACTG proposal process](https://actgnetwork.org/submit-a-proposal-2/) is one route to check whether event terms and dates exist. A de-identified arm-level table could resolve much of the overlap. It would need unique people, first events, time at risk, fracture site, trauma mechanism and deaths by randomized group. Ask for broad and adjudicated definitions separately. If no mechanism or detailed diagnosis was recorded, label it unknown. The public counts alone can’t resolve this question. We have not requested access or contacted investigators.
