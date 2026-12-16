# Did either group have denser bones?

[**Follow-up** · Three pairs had enough fracture records to compare. No clear winner emerged.](../daily_function/README.md)

**None of the differences held up under all our checks.** For 12 medicines that lacked a lab verdict we could now compare people’s hip scans. We hadn’t found a second cell test or a trial comparison for any of those 12 in our earlier searches.

The first question concerned two medicines for stomach acid. Among 288 people taking esomeprazole and 707 taking omeprazole, average hip density differed by −0.011 g/cm² (95% interval −0.032 to +0.009). Leaving out 2013–14 because of a [source discrepancy](REPLAY.md) gave −0.010 g/cm². All 14 comparisons still had enough information without that cycle.

People taking losartan had lower average hip density than people taking valsartan (−0.032 g/cm²). This fell short after allowing for 18 comparisons (adjusted p = 0.16). The [earlier losartan analysis](../bone_exposure/README.md) shares participants and used different comparators. It also gave us no reason to prioritize losartan. We can’t tell whether the drug made a difference or whether anyone avoided a fracture.

[See the differences and intervals](https://difflabai.github.io/osteoporosis-perturb-gan/exams.html) · [All results](results.csv) · [Plan](PLAN.md) · [Data checks and replay](REPLAY.md)

## How many questions could we answer?

US adults aged 50 or older, 2005–10, 2013–14 and 2017–18. Many had no reported osteoporosis diagnosis. We compared people who reported using one of two medicines for at least six months. We gave more weight to people with similar measured health and backgrounds.

| What we had | Count |
| --- | ---: |
| Pairs of medicines chosen before comparing exam results | 18 |
| At least 50 current users in each group | 16 |
| Enough comparable exams | 14 |
| Unresolved medicines included in those comparisons | 12 of 168 |
| Of those, no comparison in our earlier trial search | 12 |
| Of those, also no separate cell test | 12 |
| On the list for two new gene measurements and in a usable comparison | 3 |

The first ParticleGAN top ten in the product screen had no medicine in a usable comparison. The repeat run had 1. [Coverage for every ranking](coverage.csv) tells us which predictions could be studied in these exams. These groups share people. They cannot score a model trained to predict changes in gene activity.

**What’s missing?** We have one exam per person. We lack a before-and-after comparison, complete prescription reasons and dose, and a reliable measure of who stopped a drug because of harm. Look for repeat hip scans and fractures after people start treatment. The scans here show density at a single visit. These observations give no reason to change medication.

[Look up a medicine](medicines.csv) · [Count users](pairs.csv) · [See the groups we left out](details.csv) · [Check the survey sources](sources.csv)
