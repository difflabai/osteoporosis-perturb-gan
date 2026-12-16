# What did the wider search tell us about osteoporosis?

**Three more medicines with missing lab data had usable bone measurements in people. None showed that it prevents fractures in osteoporosis.** We also found a serious fracture warning in a trial designed to prevent another stroke and a spine table that could reverse the conclusion about two diabetes drugs.

We read the titles of the measurements in 40,812 randomized trials with published results across all conditions. We checked the groups to see whether an existing medicine was the only treatment assigned differently. We counted comparisons in **any** population, including relevant side effects. The lab results stay unchanged. No new comparison here is a reason to start or stop a medicine.

| Medicines | Earlier search | First comparison here | Either search |
| --- | ---: | ---: | ---: |
| 168 with missing lab data | 3 | +3 | 6 |
| All 329 | 4 | +7 | 11 |

[Find a medicine and see who was studied](https://difflabai.github.io/osteoporosis-perturb-gan/trials.html) · [Earlier results](../direct_trials/README.md) · [Plan](PLAN.md) · [Audit and replay](REPLAY.md)

## What changes the next decision?

**Treat serious fractures as a reason for caution with pioglitazone.** In the IRIS study of insulin-resistant people without diabetes after a stroke or transient ischemic attack, 99 of 1,939 on pioglitazone and 62 of 1,937 on placebo had a fracture requiring surgery or hospital care over two to five years. That is about 51 versus 32 people per 1,000, a crude difference of 19 per 1,000. The trial also found fewer repeat strokes or heart attacks combined, 175 versus 228. A secondary analysis found no clear benefit on a thinking test. These observations concern the same randomized population. [Results and definitions](https://clinicaltrials.gov/study/NCT00091949?tab=results) · [Main study](https://pubmed.ncbi.nlm.nih.gov/26886418/) · [Fracture analysis](https://pubmed.ncbi.nlm.nih.gov/27935736/) · [Cognition](https://pubmed.ncbi.nlm.nih.gov/28939682/)

**Check the original report for rosiglitazone.** The registry’s spine table and the sponsor report attach the larger loss to opposite groups. We excluded all 15 spine rows. The hip results agree. At 80 weeks, adding rosiglitazone to metformin was associated with 1.5 percentage points more total hip density loss than metformin alone in the diabetes substudy (95% interval 0.7–2.3). [Source check](SOURCE_CHECKS.md)

**Hold the exercise program constant when comparing metformin.** Among older adults with obesity and frailty who had the same diet and exercise program, adding metformin gave no clear advantage at six months. With 38 people per group, the estimated hip density difference was +0.001 g/cm² (95% interval −0.008 to +0.010) and spine +0.004 (−0.016 to +0.024). An estimate of bone strength also showed no clear separation. Serious events affected 4 versus 6 people, including 0 versus 2 reported deaths. These counts cannot resolve uncommon harms. [Registry](https://clinicaltrials.gov/study/NCT04221750?tab=results) · [Report](https://pubmed.ncbi.nlm.nih.gov/42532077/)

## What filled the three comparison gaps?

| Medicine | Who was studied | What we learned |
| --- | --- | --- |
| [Bortezomib](https://clinicaltrials.gov/study/NCT01286077?tab=results) | People with myeloma after a transplant | Spine values were similar in 38 treated and 39 untreated people. Other sites varied. We left the unusual unit as posted. The [paper](https://pubmed.ncbi.nlm.nih.gov/28382618/) reports more nerve problems. Already noted in our [earlier review](../clinical_overlap/README.md). Set aside. |
| [Glycopyrronium](https://clinicaltrials.gov/study/NCT02536508?tab=results) | People continuing a COPD inhaler trial | With the other ingredients held constant, spine density changed by −0.093% versus −0.120% at one year (128 vs 57 people). This was a selected [safety extension](https://pubmed.ncbi.nlm.nih.gov/31358008/). |
| [Paricalcitol](https://clinicaltrials.gov/study/NCT00587158?tab=results) | Kidney transplant recipients | No clear difference in hip or spine density after a year. The [trial](https://pubmed.ncbi.nlm.nih.gov/23601186/) focused on parathyroid function. |

## Why look beyond the safety table?

For letrozole the [seven-year fracture measure](https://clinicaltrials.gov/study/NCT00382070?tab=results) was 5.4% versus 4.8%. Its generic serious fracture term covered just 2/1,951 versus 0/1,938. In [another trial](https://clinicaltrials.gov/study/NCT00754845?tab=results), no serious term matched, even though the [paper](https://pubmed.ncbi.nlm.nih.gov/27264120/) describes more fractures. Missing terms never count as zero. See the note and the at-risk population for each term.

## Did this help compare predictions?

No additional outcome comparison reached either full-length ParticleGAN top ten, either cell-based CellGemma top ten or the 23 planned lab follow-ups. The additional evidence helps check harms. It does not distinguish these lists.

These are the [previously saved lists](../../rounds/2026-12-15-products/picks.json). We did not retrain the models on patient data. Neither the comparisons nor the safety terms count toward a lab pass. [All 33 lists](coverage.csv) · [Medicine and trial IDs](medicines.csv)

## What did we miss?

Of the 5 earlier comparisons, the simpler name search found 5, adding aliases found 5 and checking treatment groups found 5. Requiring a posted title on our list left 4. We retained all earlier comparisons. Search terms can miss code names, measures embedded in text and studies with different designs. Public trial data can be incomplete. [Known comparisons](known.csv)

* The new title review covered [112 links](review.csv) between 35 medicines and 73 trials with 229 matching titles. We could isolate one ingredient for 12 links in 12 trials, covering 8 medicines. 3 medicines had at least one primary measure. 4 of the 8 still lack lab data. Some medicines had different studies in the earlier search.
* For serious events we reviewed [101 links](event_review.csv) for 52 medicines in 91 large masked trials. In 60 trials, covering 34 medicines, we could identify the right groups. Only 35 trials covering 25 medicines had a relevant term with explicit counts in both groups. [All groups including absent terms](event_pairs.csv)

The same people can appear under several outcomes, arms or terms. We never added them across rows. Selection was frozen before the new downloads. The reviews and checks for errors came afterwards. This exploratory work may contain errors and misses. [ClinicalTrials.gov terms](https://clinicaltrials.gov/terms-conditions) · [Source checks and limitations](REPLAY.md)
