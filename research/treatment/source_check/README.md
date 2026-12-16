# Would a different blood study change the osteoporosis results?

**Three bone results depend on a higher blood estimate.** For amoxapine, ibutilide and risperidone, the blood levels were too low to cover two readings. These three fell short in the original test. We can’t say how they would do at lower levels.

For amiloride and enalapril, the answer depended on the group. Six medicines kept two readings in every group we checked. Azacitidine still looked promising only in some injection studies. The individual samples didn’t confirm it. **No new medicine passed.** The [original count](../parent_levels/current.csv) describes one set of assumptions. A failed test at those levels does not rule out effects at other levels.

[Check a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Study results](summary.csv) · [All blood measurements we checked](checked.csv) · [Where two readings become possible](coverage.csv) · [Reproduce](REPLAY.md)

## Why a different study matters

Enalapril needed a peak of at least 0.123 µM for two readings. Our free estimates ranged from 0.052 to 0.056 µM in the [repeat](https://pmc.ncbi.nlm.nih.gov/articles/PMC5642591/#T2) and [single](https://pdf.hres.ca/dpd_pm/00037732.PDF#page=22) 5 mg studies. For two groups in a [20 mg study](https://pdf.hres.ca/dpd_pm/00037732.PDF#page=23) we estimated 0.234 and 0.245 µM. Only the latter study covered two readings. Both comparisons fell short.

The [oral azacitidine groups](https://pmc.ncbi.nlm.nih.gov/articles/PMC4546409/#pone.0135520.t002) all missed. In the two [intravenous studies](../bounds/clinical.csv) the original gene result appeared across one estimate and part of the other. Every individual sample average missed at least one level. [Other growth panels disagreed](../growth_panels/README.md).

We checked **41 group summaries** for the 11 medicines with the biggest source concerns. The same people may appear more than once.

| Two lab readings under the estimated peak | Medicines |
|---|---|
| No pair in the groups checked (3) | amoxapine, ibutilide and risperidone |
| Depends on the study or protein binding (2) | amiloride and enalapril |
| A pair across all the groups checked (6) | acyclovir, azacitidine, cladribine, levetiracetam, lidocaine and pomalidomide |

The [catalogue](../parent_levels/README.md) had eligible records for 127 of the 161 medicines we could originally assess. We read the sources where even the highest listed total was too low for two readings or where our lower free estimate was at least four times that total. A source can describe a different study, route or formulation. A discrepancy alone does not establish an error. We found no verified transcription error in the original decisions.

A separate [two-source comparison](../plasma_review/agreement.csv) covered 39 of the 161. Using the second estimate removed the pair for 4. These checks overlap.

## Would we still have two readings at a lower peak?

We kept the lab tests fixed. We lowered the estimated peak of unbound drug in blood for each medicine. These are hypothetical changes, not measurements or proposed doses.

| Blood estimate | Medicines with a pair | With at least two plates at each level |
|---|---:|---:|
| Earlier lower estimate | 161 | 122 |
| Half as high | 146 | 112 |
| One tenth as high | 98 | 73 |

The last column asks whether such a pair **exists**. The original rule picks the highest reading within the limit, then the highest at or below half that level. We checked every point where that choice could change, using the direct and ParticleGAN scores separately. Plates repeat the lab work. They do not add donors.

Pralatrexate alone changed from a miss to a possible pass below the original estimate. Two gene changes repeated at 0.37 and 1.11 µM. They shared one growth reading at 0.625 µM. Two other tests near the upper level found just [52% and 21% of control](../individual_wells/README.md). Both gene levels missed a second bone reference. We would set it aside. Albendazole and gemcitabine also had growth warnings at lower levels.

## What would close the 168 gaps?

| Where to start | Medicines |
|---|---:|
| Just one level in the main gene data. Find a second measurement. | 16 |
| Two levels exist. We lack a positive lower estimate of free drug in blood. | 37 |
| The lowest pair is above the current lower estimate. Look for lower tests or verify the blood estimate. | 114 |
| Resolve the identity of the tested material first. | 1 |

Of those 114, only **18** would gain a pair by doubling the lower estimate. No choice of peak could make a medicine in this group pass both checks using the existing readings and the same selection rule.

For 11 of the 16 with one level, [individual samples](../individual_wells/README.md) supply a second level somewhere. Only 3 of those pairs fit the lower estimate. Across all 168 gaps, the samples let us check 13 pairs within that limit. All missed the gene target. These are alternative summaries of the original data.

[Which missing tests could change the answer?](../missing_levels/README.md) · [Where the models helped](../plate_order/README.md)
