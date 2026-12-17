# Did tirbanibulin hold up at lower levels?

**Tirbanibulin missed at both lower levels.** It had looked promising in two labs at a high level. Three readings from lower levels all missed. We have just one reading at the lowest level.

![Tirbanibulin missed in both readings at the higher level and the one available reading at the lower level.](../../../docs/other-routes.svg)

Each circle is one drug level on a lab plate. Neither plate at the higher of these two levels met the target. We still need a repeat at the lower level.

## Why look at tirbanibulin?

The [two high-level studies](../reframe/README.md) agreed. It could also [change which model wins](https://difflabai.github.io/copd-perturb-gan/searches/#differences). The estimate for the skin ointment left us no levels we could use. We looked at [two groups taking an oral form in a cancer study](https://pubmed.ncbi.nlm.nih.gov/35579731/). Both groups point to the same lab readings. These groups experienced toxicity that limited dosing. We cannot assume those levels are safe or sustainable in bone.

The [published profiles](pairs.csv) covered just one level at those peaks. The individual lab records supplied a second. The combined score at the higher level came very close. The two individual plates were both below the target, and the score at the lower level was far below it. The ParticleGAN pattern also missed at both levels.

| Lab level in µM | Measured pattern | ParticleGAN pattern | Plates |
|---|---:|---:|---:|
| 0.04115 | 0.12397 | 0.12447 | 2 |
| 0.00950 | 0.00108 | 0.00145 | 1 |
| Needed to clear the target | above 0.12400¹ | above 0.12558¹ | |

¹ Rounded for display. [Full thresholds](../individual_wells/cutoffs.csv). Growth looked acceptable at those two levels. An alternative with more unbound drug produced no pair that passed. The separate cancer formulation and missing repeat leave the original comparison open.

## How far does this get us?

* **Melatonin.** Four group peaks from [two visits](https://pubmed.ncbi.nlm.nih.gov/26184078/) with the same volunteers, [another infusion](https://pmc.ncbi.nlm.nih.gov/articles/PMC4759723/) and [a feeding tube group](https://pmc.ncbi.nlm.nih.gov/articles/PMC9787748/#jpi12830-tbl-0003) let us compare two levels. The five individual readings in the selected pairs all missed.
* **Isosorbide mononitrate and telmisartan.** One study supplied an end-of-infusion mean. In the other, protein binding gives only an upper limit. Both separate calculations missed. Neither is a confirmed match to a free peak.

Among 50 alternative records for 18 medicines, even allowing all measured drug to be available left only eight with two levels in the original data, or ten using individual wells. All 24 possible pairs in the first and 46 in the second missed the gene target with both patterns. The sets overlap. The study used leukemia cells. For an osteoporosis lead we would need evidence of better bone strength or fewer fractures with acceptable harms.

## What we can learn from an incomplete comparison

A drug might look too weak because the recorded form never reached either lab level. We checked human studies that gave the same compound another way. We kept the earlier screen unchanged. A brief peak in blood cannot tell us what a tissue sees for 24 hours. A gene match might also reflect cell damage.

[Study rules](PLAN.md) · [Every drug](medicines.csv) · [Catalogue records](screen.csv) · [Readings on individual plates](plates.csv) · [Sources and reproduction](REPLAY.md) · [Group estimates](groups.csv) · [Selected pairs](pairs.csv) · [Fixed levels](exact.csv) · [All possible pairs](options.csv)
