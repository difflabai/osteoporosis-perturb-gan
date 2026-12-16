# What can trials tell us about the gaps in our osteoporosis search?

**Earlier lab counts.** [See the updated blood measurements and lab decisions](../exposure_gaps/README.md).

**Melatonin is worth a second look as a research question.** Over one year, women with low bone mass lost less bone at the narrow part of the hip on melatonin than on placebo. The study cannot tell us whether melatonin prevents fractures. It did not test treatment of established osteoporosis.

## Check the hip result before calling it a lead

| What was compared | What happened | Why the distinction matters |
| --- | --- | --- |
| [81 postmenopausal women with low bone mass](https://clinicaltrials.gov/study/NCT01690000?tab=results) | Of those measured, 39 on melatonin averaged −0.05% change in bone density over 12 months and 37 on placebo averaged −1.45%. The difference was 1.40 percentage points. | The [paper](https://pubmed.ncbi.nlm.nih.gov/26036434/) identifies the femoral neck. This is a difference in loss at one site. |
| [A smaller study around menopause](https://clinicaltrials.gov/study/NCT01152580?tab=results) | Thirteen on melatonin and five on placebo contributed measurements. The [paper](https://doi.org/10.1111/j.1600-079X.2011.00956.x) reported no clear difference in heel density or the two blood markers after six months. | A heel ultrasound at a different age and time cannot confirm or refute the hip scan. |

**One uncertainty needs resolving.** The larger study’s registry entry pools two treatment groups, does not name the bone site in its result row and labels 3.07 and 2.81 as standard errors. Those numbers as written do not support the reported two-sided test at p < 0.05. We kept the source labels. Treating them as standard deviations would be a guess. We would verify the analysis and look for a separate study measuring the same hip site and fractures before prioritizing a treatment claim.

In the larger study, five of 40 on melatonin and seven of 41 on placebo had a serious event. A [report on the same women](https://pubmed.ncbi.nlm.nih.gov/26424587/) found no clear improvement in falls. It is one study. [Event counts](harms.csv)

## Which other comparisons matter?

* [Fluticasone propionate](https://clinicaltrials.gov/study/NCT00355342?tab=results) was added to salmeterol in people with COPD. This lung trial also measured bone density. The registry reports a difference of 0.8 in the slopes of percent change in spine density (95% interval 0.06 to 1.49). At three years just 57 of 92 and 51 of 94 people had a spine result. This does not establish fracture prevention or a new use for an inhaler.
* [Acetaminophen](https://clinicaltrials.gov/study/NCT00489424?tab=results) was tested for symptoms in the first three days after an infusion. It cannot answer a fracture question. The [rosiglitazone study](https://clinicaltrials.gov/study/NCT00609362?tab=results) excluded osteoporosis.
* Both groups took [letrozole](https://clinicaltrials.gov/study/NCT00050011?tab=results) in [two studies](https://clinicaltrials.gov/study/NCT00332709?tab=results), and [emtricitabine](https://clinicaltrials.gov/study/NCT02815566?tab=results) in another. We also set aside an oral nitrate compared with a placebo ointment and two different raloxifene regimens or active comparators. Raloxifene has [separate fracture evidence](../clinical_overlap/README.md). A missing comparison here is a limit of this search.

None of the 23 [planned lab follow-ups](../common_levels/measurements.csv) appeared in this trial search. We still put [bortezomib](../clinical_overlap/README.md) aside because of its uncertain benefit and nerve problems in a separate trial in people with myeloma.

## How many can we compare?

**3 of the 171 medicines with incomplete lab data** have at least one trial here with comparable groups. For **2** of those medicines, the earlier search had no such trial record. A trial may measure a different condition, a side effect or a marker. These counts describe available comparisons, regardless of what happened. They do not change the lab results.

| What we checked | Number |
| --- | ---: |
| Records returned by the condition search | 202 |
| Earlier medicine–trial links plus new links | 3 + 8 |
| Distinct trials after matching | 11 |
| Medicines mentioned, including combinations | 8 |
| Comparisons with a measured result for both groups | 5, including 2 additions to a common treatment |
| Distinct trials with such a comparison | 5 |
| Distinct medicines with such a comparison, across the whole list | 4 of 329 |

**Can these trials tell us which model picked better drugs?** Too few picks have comparable evidence. Of 91 different medicines in any of the original top tens, 0 had a comparison. ParticleGAN’s original ten had 0, its repeat had 0, the CellGemma drug representation had 0 and chemical fingerprints had 0. These models predicted a change in gene activity. A trial of a different outcome cannot validate that prediction. [All 33 lists](coverage.csv)

[Find a medicine and its studies](GUIDE.md) · [All comparisons and exclusions](comparisons.csv) · [How to reproduce the search](REPLAY.md) · [Earlier patient evidence](../clinical_overlap/README.md)

Data from [ClinicalTrials.gov](https://clinicaltrials.gov/), processed 15 December 2026. We selected and summarized records. See [data changes and limitations](REPLAY.md) and follow trial links for updates. This research does not guide individual treatment.
