# Can the same predictors rank spine density changes across two countries?

**Seek an independent test of the six-variant comparator. Keep treatment decisions unchanged.** A model trained in one country ranked gains and losses during bisphosphonate therapy in the other, but its estimated loss fraction missed by roughly 15 percentage points each way. The primary model including clinical predictors missed its prespecified threshold. No model here estimates whether a different treatment would prevent a fracture.

[Figure and replication note](share.md) · [Two questions for the investigators](clarification.md) · [Study design](PROTOCOL.md) · [Single-marker comparison in Brazil](EXTERNAL.md) · [Reproduction](REPLAY.md)

![Ranking and the difference between predicted and observed spine density loss, by country.](countries.png)

## Who was compared?

[Marozik et al.](https://doi.org/10.1371/journal.pone.0221511) studied women with postmenopausal osteoporosis receiving alendronate, ibandronate, risedronate or zoledronate, along with calcium and vitamin D. The authors required at least 12 months of treatment and excluded low persistence. The data lack patient-specific agent, route and dose. The groups had different follow-up, with median 15 months in Belarus and 24 in Lithuania. These data cannot identify a superior drug, a tolerated dose or a treatment effect.

**The [July release](https://zenodo.org/records/3354118) matches the paper.** We reconstructed all 201 group labels from the two L1–L4 measurements. The 122 gains exceeded 3.1% and the 79 losses exceeded 3.1% in magnitude. There are no smaller changes. Applying the same threshold to annualized change would retain only 97 women. The [April file](https://zenodo.org/records/2637695) contains 208 rows from the same study. We used it for version counts only. [Releases](releases.csv) · [Group summaries](groups.csv) · [Coding comparison](coding.csv)

## What transferred?

We used separate fits in each direction. The study had already reported variants associated with group membership. We did not tune against the destination. Training and test roles reverse, so the two country results are dependent. These are 201 women in one retrospective study.

| Predictor | AUC in Belarus, n = 73 | AUC in Lithuania, n = 128 |
| --- | ---: | ---: |
| Clinical predictors | 0.406 | 0.396 |
| FDPS count alone | 0.664 | 0.741 |
| Six clinical predictors and six variants, primary | 0.689 | 0.769 |
| Same, measured RNA weights | 0.628 | 0.744 |
| Same, joint ParticleGAN weights | 0.631 | 0.747 |
| Same, separate ParticleGAN weights | 0.628 | 0.744 |
| Six variants alone, secondary | **0.777** | **0.803** |

AUC gives the fraction of loss–gain pairs placed in the correct order, counting a tie as half. With each fit fixed, 95% intervals for the six variants were 0.666–0.876 and 0.721–0.878. When we resampled women and refitted in each country, the 95% ranges widened to 0.634–0.868 and 0.675–0.875. The accompanying intervals for the improvement over FDPS alone covered zero in both directions. The largest FDPS estimate in the original article compares nine losses and one gain for G/G with 28 losses and 91 gains for T/T. Restricting the score to G/G gave only 0.528 and 0.576. Several variants contribute to the ranking. Excluding FDPS reduced the six-variant AUC to 0.710 and 0.682.

The primary model needed AUC ≥0.70 in both countries. It met the other prespecified criteria. The two models trained on osteoclast RNA with ParticleGAN 0.18.0 and the ALZ Unified v17 settings informed **feature weights**. We used the relative sizes of reconstructed maturation changes to modify regularization without specifying the sign of an allele. Both gave FDPS the largest weight. Neither improved discrimination or mean squared probability error. We have no matched CellGemma exposure or individual drug assignments in these records.

[All classification results](classification.csv) · [Paired differences](paired.csv) · [Decision](decision.csv) · [Molecular weights](weights.csv) · [Learning curves](learning.csv) · [Omissions](ablation.csv) · [Refitted intervals](refit_limits.csv) · [Sensitivity plan](STABILITY.md)

## Why a high ranking does not give individual probabilities

The six-variant model predicted 33.7% loss among the Belarus records, where 49.3% had loss. In Lithuania it predicted 48.0%, versus 33.6% observed. Each estimate was close to the source country's fraction. Excluding moderate changes can make the outcome easier to rank. Even a perfectly calibrated model on these two extremes would not tell us the loss rate in a consecutive cohort. [Sensitivity to the fraction selected](mixture.csv)

Baseline lumbar density also behaved differently. Its rank correlation with later percent change was +0.093 in Belarus and −0.273 in Lithuania. Dropping baseline density from the primary model changed AUC to 0.761 and 0.774. Baseline values are part of the change formula. Country, duration, scan technique and drug mix could contribute. Restricting training and testing to 12–24 months preserved the six-variant result, at 0.771 and 0.826. [Other associations](associations.csv)

## Where the signal weakened

* **Magnitude of spine change.** Adding the variants to clinical ridge reduced held-out squared error by 17% and 15%. The six-variant-only model reduced it by 24% and 20%. It missed the mean change by +2.0 and −1.7 percentage points. It also predicted final spine density poorly without the initial value. Including the variants alongside clinical measurements reduced final-density error in both countries. [Continuous outcomes](continuous.csv)
* **Femoral neck.** Of 201 women, 139 had a measurement at both visits. A six-variant regression reduced squared error by only 3.5% and 0.15% versus clinical ridge, with both intervals crossing zero. We then applied the spine classifier without refitting and saw AUC 0.716 and 0.735 for **any** neck loss. Even tiny changes count. Within pairs with the same direction of spine change the AUC fell to 0.588 and 0.659. Ten missing pairs in Belarus were all in the spine-loss group. In Lithuania, allowing any assignment of the 52 missing neck outcomes gives bounds of 0.386–0.845. Do not count this as independent validation. [Second measurement](second_site.csv) · [Post hoc strata and missingness](spine_strata.csv)
* **Other patients.** The [Brazilian comparison](EXTERNAL.md) tested one variant in a different population. Its genotype counts give an AUC close to chance for the additive rule. The full six-variant predictor requires a new cohort, including people with modest change. Neither this analysis nor the [blood RNA comparison](../bp_response/README.md) supports genotype-guided prescribing.
