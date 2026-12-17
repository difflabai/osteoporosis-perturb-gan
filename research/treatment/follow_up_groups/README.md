# Did atenolol users have fewer fracture records?

**Fracture records were similar with atenolol and related drugs.** We could compare 3,373 older adults. Only 108 women had a prior record of osteoporosis, too few to answer the question for them.

![Fractures on record. 18 of 868 on atenolol and 58 of 2505 on other medicines.](../../../docs/follow-up-groups.svg)

## What happened after a year?

We grouped three related medicines for comparison with atenolol. Among adults aged 65 or older with high blood pressure and no fracture record in year one, 929 people took atenolol and 2,739 took one of the alternatives. Of these, 868 and 2,505 had all five interviews.

| Question | Atenolol | Other beta blockers | Adjusted difference per 100 (95% interval) |
|---|---:|---:|---:|
| Any non-head fracture on record in year two | 18 / 868 | 58 / 2,505 | −0.09 (−1.45 to +1.27) |
| Arm or leg fracture on record | 13 / 868 | 46 / 2,505 | +0.04 (−1.22 to +1.29) |
| New difficulty with ten stairs by interview three | 81 / 662 | 274 / 1,801 | −1.18 (−4.31 to +1.96) |

A fracture in the second year could have happened earlier or followed a major injury. The survey cannot identify a fracture caused by fragile bones. The mobility question only includes people who initially reported no stair difficulty and had follow-up information.

**Metoprolol made up most of the comparison.** It accounted for 2,370 of 2,505 with follow-up. Comparing atenolol to metoprolol alone gave a difference of −0.21 per 100 (−1.58 to +1.15). Leaving it out left too few fracture events for a comparison. Neither bisoprolol nor nebivolol alone supported a reliable estimate.

There was no clear difference among women or people with a second purchase. The direction changed when requiring earlier use or repeat purchases. After restricting to women with an osteoporosis record, only 34 on atenolol and 74 on other drugs remained. All groups may have different indications even when they share a record of high blood pressure.

**Decision.** No clear reason here to prioritize atenolol for preventing fractures. We still need the [two-year hip result](https://clinicaltrials.gov/study/NCT04905277) and a comparison focused on fragile bones. The [wrist finding](../missing_reports/README.md) measures density at one site. It does not answer either question.

## How to read the differences

A positive number means more people on the first medicine had the problem. The charts show the people counted in the survey. Adjusted percentages give more weight to people whose histories look similar across treatment groups. The intervals account for the survey design. The intervals are for individual comparisons. We also checked how often a difference this large might appear across all 4 main comparisons. Only 2 had enough people, events and overlap to estimate a difference. None of the combined groups met all our criteria. A missing result tells us we do not have enough information.

We used public [MEPS survey records](https://meps.ahrq.gov/mepsweb/data_stats/download_data/pufs/h257/h257doc.shtml) from 16 panels starting in 2008 through 2023. People were already taking medicines when the study started. [Prescription purchases](https://meps.ahrq.gov/mepsweb/data_stats/download_data/pufs/h248a/h248adoc.shtml) can miss nonprescription use or have masked names. We cannot tell exactly how much medicine anyone took, why they took it, how long they continued or which side effects they had. Differences in prior health, care, timing and loss to follow-up can change the estimate. These comparisons do not justify changing treatment, replace a missing lab result or test whether ParticleGAN predicts benefit.

## Audit the comparison

* [Selection and decision rules](https://github.com/difflabai/osteoporosis-perturb-gan/blob/1d2ea8f582e6bb812ca3e11aa74e757c85813a3d/research/treatment/follow_up_groups/PLAN.md) · [Group counts committed before outcomes](https://github.com/difflabai/osteoporosis-perturb-gan/blob/ff30dcdc7337e4f46147d81d7ea57c4a7879b8b2/research/treatment/follow_up_groups/groups.csv) · [All main comparisons](results.csv) · [Planned checks](checks.csv)
* [Weight sensitivity](weighting.csv) · [Leave-one-out ranges](sensitivity.csv). We added these checks after seeing the results. They include balancing after equal starting weights and limiting weights to the 95th percentile within each group. We refit after removing whole survey panels or sampling clusters. We report only ranges and skip removals with fewer than ten events or nonevents on either side or poor overlap. These checks are descriptive.
* [Replay and source checks](REPLAY.md) · [Adjusted comparison code](effects.py) · [Study population](baseline.py) · [Outcome fields](followup.py)
