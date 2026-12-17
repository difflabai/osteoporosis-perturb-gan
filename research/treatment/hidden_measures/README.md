# What did the extra trials tell us about fractures?

**We still have trial comparisons for 7 of 168 medicines missing lab data.** The extra results came from trials of two medicines we could already compare. One small trial shows why we need to count people and look at the uncertainty before calling a treatment promising.

One of 78 women taking pioglitazone had a confirmed fracture, compared with 3 of 78 on placebo. Four fractures tell us little about protection. [See the trial](https://clinicaltrials.gov/study/NCT00708175?tab=results).

![Pioglitazone vs placebo. People with a fracture per 100. The 95% confidence interval includes no difference.](../../../docs/recovered.svg)

In a larger, longer study of people who had a stroke or brief interruption in blood flow to the brain, fractures were more common with pioglitazone. The five-year estimates were 13.6% versus 8.8%.

[Find a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/trials.html#find) · [Check the intervals](intervals.csv) · [Download the comparisons](studies.csv)

## Did the drug prevent fractures?

**Four women had a fracture in the small trial.** A difference of two women can easily arise by chance. The [trial table](https://clinicaltrials.gov/study/NCT00708175?tab=results) covers postmenopausal women with impaired glucose regulation for up to 18 months. Only 60 of 78 and 57 of 78 completed. We used the posted denominators for confirmed fractures. Three women taking pioglitazone and one taking placebo had a serious adverse event. An adverse event can have other causes.

The age fields do not rule out a mixed group, even though the trial describes postmenopausal women. We keep the fracture result separate under the earlier rule. We already had a comparison for pioglitazone. **It would add zero to the number of medicines even if included.**

The [larger IRIS study](https://pubmed.ncbi.nlm.nih.gov/27935736/) followed people after stroke or a transient ischemic attack. The hazard ratio for fractures was 1.53 with a 95% confidence interval of 1.24 to 1.89. We keep the populations and follow-up times separate. The small study gives us no reason to disregard the fracture risk.

## Did we learn anything about bone density?

In the [letrozole prevention study](https://clinicaltrials.gov/study/NCT00090857?tab=results), the middle change in lower spine density at 12 months was **−0.036 g/cm² with letrozole and −0.021 with placebo**. There were just 29 and 13 measurements. The difference between medians was −0.015 g/cm². We kept all four sites and selected the first listed one. We cannot infer fracture protection from these scans.

Both medicines were already on the comparison list. Event records for seven medicines and other measurements such as changes in markers of bone turnover are kept separately. For the direct question of preventing new fractures, see the [earlier raloxifene comparison and its safety tradeoff](../paired_trials/README.md).

## Can we tell which search worked better?

**No.** Looking inside tables added observations. Both full ParticleGAN searches gained as many comparisons as the same searches using measured cell data in place of generated data. A count measures how much we can check, even when a result goes against the drug.

| Medicines with a comparison in people, any condition | [Earlier](../paired_trials/README.md) | After checking tables | Including narrower results |
|---|---:|---:|---:|
| All 329 | 12 | 12 | 12 |
| 168 missing lab data | 7 | 7 | 7 |
| ParticleGAN · first ten | 0 | 0 | 0 |
| Measured version · first ten | 0 | 0 | 0 |
| ParticleGAN · repeat ten | 0 | 0 | 0 |
| Measured version · repeat ten | 0 | 0 | 0 |

We checked 46 treatment comparisons across 45 outcomes in 20 trials. We retained 2 medicine and trial combinations from 2 trials, including separate results for narrower questions. One study contributed a medicine comparison missing from the earlier trial list. **No medicine got its first comparison in the disease we are targeting.** Reusing a trial adds no new participants.

The main count requires a separate result for a relevant test. The last column also allows narrower results such as single questionnaire items and groups that might include children. Neither count includes safety reports alone. Neither tells us how many medicines helped. These results leave the original lab decisions unchanged.

[Check all 33 lists](coverage.csv) · [All medicines](medicines.csv) · [How to reproduce this](REPLAY.md) · [Back to the treatment question](../../../README.md)
