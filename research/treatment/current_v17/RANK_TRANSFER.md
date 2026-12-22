# Did the new search pick zoledronic acid?

**No. It ranked third for two places.** In a separate test of four drugs, ParticleGAN kept both starting picks. Odanacatib reduced fractures but increased strokes. Risedronate’s result was uncertain. We also checked a vitamin K1 trial. A single unreported first fracture could erase the smallest apparent benefit.

![Odanacatib and risedronate stayed first and second. Zoledronic acid, which reduced spine fractures, stayed third. Vitamin K1 stayed fourth and its result remains unclear.](../../../docs/rank-transfer.svg)

We used lung and Alzheimer’s trials to combine 16 scores from drug targets, tissue samples and Google’s CellGemma. With two places, the search kept **one favorable result with a serious warning and one miss**. Two of four drugs had fewer fractures in the selected trials, one fell short and one was unclear. Choosing the two largest trials found both favorable results. This is a different test from [comparing teriparatide with two alternatives](COMPARATORS.md).

[Counting the size of the benefit](PREFERENCES.md) moved zoledronic acid to first and dropped odanacatib. The change came from the starting rule.

## What is worth following up?

**Zoledronic acid** was third. Over two years [1.6% of men on treatment vs 4.9% on placebo](https://pubmed.ncbi.nlm.nih.gov/23113482/) had a new spine fracture visible on X-ray. That is about three fewer per 100. [Eleven in each group](https://clinicaltrials.gov/study/NCT00439647?tab=results) left because of adverse events. A [second trial in older women](https://clinicaltrials.gov/study/NCT02589600?tab=results) studied a different fracture outcome and didn’t show the same advantage. Use the men’s study to check whether a future search can find a known benefit.

**Vitamin K1** was fourth. Did fewer women have a fracture? We could narrow the answer. We would still need a reliable comparison of first fractures in a comparable group before prioritizing it.

| Question | What the counts show |
| --- | --- |
| How many fractures? | The [Canadian ECKO study](https://clinicaltrials.gov/study/NCT00150969?tab=results) reports **11 vs 21 events**. One woman can have several. We still lack a matching test for that total. |
| How many women? | [Nine of 217 vs 20 of 223](https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.0050196#pmed-0050196-g004) had a clinical fracture. The first-fracture result was uncertain at two years and favorable with follow-up extending to four. For fractures after minimal trauma it was **4 vs 10** women and inconclusive. |
| Did another trial agree? | A [UK trial](https://link.springer.com/article/10.1007/s11657-023-01288-w) reported four fractures with K1, six with placebo and two with another form, MK-4. Twelve fractures occurred in eleven people. Every possible split puts **one to three fewer women** with a recorded fracture on K1 than placebo among [35 per group](https://link.springer.com/article/10.1007/s11657-023-01288-w/tables/1). All three 95% intervals include no difference. |

**How easily could it change?** If four K1 and five placebo participants had recorded fractures, one missed first fracture on K1 could erase the difference. [Three women left the K1 group and five left placebo](https://link.springer.com/content/pdf/10.1007/s11657-023-01288-w.pdf#page=7). We checked [all three allocations](rank_transfer/k1_bounds.csv) and [72 scenarios for incomplete follow-up](rank_transfer/k1_followup.csv). The UK study tested 1 mg as an addition to bisphosphonate treatment in women with low vitamin K1. ECKO tested 5 mg in women with low bone mass. These amounts identify study arms. We kept them separate. The UK trial found no clear difference in adverse events. Neither trial was designed to settle fracture prevention.

## Why we would set our first pick aside

**Odanacatib** reduced fractures, but [136 of 8,043 vs 104 of 8,028](https://pubmed.ncbi.nlm.nih.gov/31676222/) had a stroke. Development stopped. **Risedronate** came second. The [two-year estimate in men](https://clinicaltrials.gov/study/NCT00619957?tab=results) was 4.9% vs 7.7%, with considerable uncertainty. A [smaller trial in men taking seizure medicines](https://clinicaltrials.gov/study/NCT00869622?tab=results) was favorable.

Only one favorable-versus-miss comparison here involved drugs in different families. Even shuffling the training labels found both fracture signals. Treat this as a check on our method. We found no new treatment.

---

The chart shows every new pick and every first-study signal. Start is the initial ranking. Search includes ParticleGAN’s proposals. A signal means one favorable comparison. A miss means it fell short of the statistical screen. None of these ranks is a treatment recommendation.

[How we tested the search](RANK_TRANSFER_METHODS.md) · [Every trial and warning](rank_transfer/trials.csv) · [New sources](rank_transfer/additional_sources.csv) · [All scores](rank_transfer/scores.csv)
