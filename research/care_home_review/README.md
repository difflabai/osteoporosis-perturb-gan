# Which care-home residents should receive a fracture-prevention review first?

When one in four residents could be reviewed, the original Fracture Risk Scale (FRS) reached about **50 of 124** future hip fractures in British Columbia and **38 of 92** in Manitoba. ParticleGAN, trained in Ontario, reached about **47 and 36**. The original score helped order the first reviews. About six in ten people who subsequently fractured a hip were outside that first group. Reaching 80% with this ordering would take about **68% of residents in BC and 63–64% in Manitoba**. These are expectations from selecting randomly within the last equally ranked group. [Geographic cohort](https://doi.org/10.1186/s12877-018-1010-1) · [Review yields](queues.csv) · [Workload and calibration](results.csv)

**One treatment decision has direct trial evidence.** For predominantly ambulant residents in Australian facilities with low average calcium and protein intake and adequate vitamin D, providing more milk, yoghurt and cheese through the usual menu reduced recorded fractures (121 vs 203, hazard ratio 0.67, 95% CI 0.48–0.93). The hip-fracture comparison was post hoc (42 vs 93, HR 0.54, 0.35–0.83). The facility-level intervention did not require a high individual risk score. This supports considering a menu review in homes with similar nutritional gaps even when individual assessment capacity is limited. [Residential care trial](https://doi.org/10.1136/bmj.n2364)

A high FRS alone supplies no evidence that an individual would benefit from annual IV zoledronic acid. In ZEST II, 310 women aged ≥65 with osteoporosis or elevated fracture risk in long-term care were randomized to annual zoledronic acid or saline with calcium and vitamin D in both arms. At three years, the posted rate of all nontraumatic fractures was 1.061 vs 1.016 **fractures per person-year** (incidence rate ratio 1.05, 95% CI 0.90–1.22). Serious hip fracture was recorded in 6/154 vs 4/156 women, and 13 vs 19 died. The registry lists 101 vs 102 as completing the study. In the earlier ZEST trial, a single infusion improved hip bone density. Neither trial establishes a fracture-prevention treatment rule by FRS level. [ZEST II results](https://clinicaltrials.gov/study/NCT02589600?tab=results) · [Earlier density trial](https://doi.org/10.1001/jamainternmed.2015.0747) · [Extracted randomized results](randomized.csv)

![Review workload and fraction of future hip fractures reached in BC and Manitoba. Original and refitted ParticleGAN are compared with the original fracture scale, revised Ontario rates and an unprioritized queue.](review.png)

## Comparing the first 25% with the first 50%

| How the queue was ordered | BC, 782 reviews | MB, 573 reviews | BC, 1,564 reviews | MB, 1,146 reviews |
| --- | ---: | ---: | ---: | ---: |
| Original FRS, highest levels first | 49.6–49.9 | 37.6–37.8 | 74.4–75.2 | 60.3–60.9 |
| Frozen Ontario ParticleGAN | 46.8–47.2 | 35.9–36.3 | 74.4–75.2 | 60.3–60.9 |
| Separate models for fracture and no fracture | 45.9–46.2 | 36.5–36.7 | 74.4–75.2 | 60.3–60.9 |
| Revised Ontario empirical rates, exploratory | 49.6–49.9 | 37.6–37.8 | 84.9–85.5 | 62.5–62.8 |
| ParticleGAN refit to revised Ontario data, exploratory | 45.4–45.7 | 36.3–36.5 | 72.1–72.4 | 57.1–57.4 |
| Uniform queue, expected | 31.0 | 23.0 | 62.0 | 46.0 |

Each entry is an expected number of residents with a subsequent hospital-recorded hip fracture, including those with an emergency department visit. Ranges reflect every integer stratum size consistent with the printed counts, rounded rates and provincial total. They measure tabulation uncertainty. Sampling variation and the outcome of an actual random tie-break can be larger. Residents without usable scores enter after scored residents in the main scenario. Giving them the first review slots instead, then ranking by FRS, reached 47.9–48.1 and 34.0–34.1 at quarter capacity. A review by itself was never randomized here. The outcomes count future cases reached, not fractures prevented. [Original comparisons](queues.csv) · [Refit comparisons](retabulated_queues.csv)

When capacity expands, there is a specific ordering to test. In the later Ontario tabulation, level 3 had a slightly higher one-year hip-fracture rate than level 4. Reviewing level 3 first after the highest levels brought the expected yield at half capacity to about 85 in BC and 63 in Manitoba, compared with 75 and 61 using the published level order. The added quarter of reviews therefore reached about 35–36 more cases in BC and 25 in Manitoba under the revised empirical rule, versus about 25 and 23 under the original rule. In BC, level 3 exceeded level 4 by 1.90–2.00 percentage points, but the 95% interval extended from −0.15 to +3.84 points. In Manitoba, the difference was 0.47–0.59 points (interval −2.28 to +2.90). These Newcombe intervals treat strata as independent and cannot adjust for facility clustering. The revised rule warrants testing on a new set of admissions. [Middle-level comparison](middle_levels.csv) · [Revised Ontario training rates](retabulated.csv)

## What inference added

The 2017 Ontario derivation cohort contained 22,386 residents. Tables 2 and 4 give the eight level sizes and rounded outcome percentages, allowing reconstruction of approximately 730 one-year hip fractures. Only levels 4 and 5 have more than one plausible numerator (120–122 and 182–184, respectively). These ranges preserve the empirical level ordering. The 7,462-person internal holdout had 229 hip fractures, uniquely determined by its tables. The original scale reached an expected 115.9 of these when 1,865 slots were available, compared with 112.3 for ParticleGAN. [Original study](https://doi.org/10.1136/bmjopen-2017-016477) · [Training counts](development.csv) · [Internal holdout](internal.csv)

We ran 16 three-thousand-update ParticleGAN fits on the current 0.16.2 wheel with the identical [ALZ Unified v17 formulation](https://github.com/difflabai/alz-perturb-gan/blob/fad42b675273ac1c09b0562e0bcb55ae7ff4eaf4/research/replication_priorities/inputs/formulation.json). The first 12 fits used the 2017 derivation rows only. The primary model learned the distribution of FRS levels in people with and without a subsequent hip fracture, balanced the classes during training and restored their Ontario prevalence for inference. The separate models fit each outcome class independently. Each fit saved draws at 750, 1,500 and 3,000 updates, the trained generator, critic and prior, and its input digest. Two seeds and both canonical settings are available. These fits learn from tabulated resident counts. They cannot distinguish two people at the same level. [Frozen protocol and amendments](PROTOCOL.md) · [Weights and draws](weights/) · [Frozen forecasts](forecasts.csv)

At quarter capacity, neither final primary seed beat the original FRS in either external province. In BC the expected capture was 29.6–30.3 with seed 22 and 45.4–45.7 with seed 251. The 1,500-update ensemble matched the original ordering’s yield in BC, and fell behind it at 3,000. The final ensemble placed level 6 first and level 7 fourth. At a predicted-risk threshold of 5% it selected only levels 6 and 8, capturing 7/124 hip fractures in BC and 3/92 in Manitoba. Original Ontario level rates at the same threshold captured 27 and 20. The frozen model underestimated absolute outcomes in both provinces, predicting about 101 vs 124 in BC and 72 vs 92 in Manitoba, with the source prevalence assigned to missing scores for calibration. The original FRS and a logistic model with a single slope and intercept both had lower Brier error. [Seed, checkpoint and baseline comparisons](results.csv)

**The Ontario tables changed across publications.** The geographic paper repeated the 29,848-person Ontario cohort and reported the same overall 959 hip fractures as the original paper. Removing 447 records with data-entry errors cannot by itself explain the change in score distribution. For example, the first table counted 5,065 residents at level 4. The later table implies 6,854–7,011 at that level. Individual records are unavailable to reconcile this difference. After seeing the geographic comparison we ran four further fits on the later Ontario table, using 29,401 scored people and 946 hip fractures. Their integer level sizes were chosen closest to the midpoints of the feasible ranges subject to the known total. No BC or Manitoba records were used for fitting. All outcome comparisons involving the refit are exploratory. Both Ontario cohorts were excluded from its evaluation. [Ontario retabulation](retabulated.csv) · [Refit inference](retabulated_forecasts.csv) · [Refit calibration](retabulated_results.csv)

## What the provincial data can establish

The publication followed adults admitted to care homes during 2006–2010. It excluded people with end-stage disease, expected short stays and no follow-up reassessment, among other criteria. Outcomes cover the year after admission. About 10% of the combined study population died before year end. The authors included them in the denominator and did not model death as a competing event. Record-level dates, within-facility clustering, treatment assignments and non-hospital fractures cannot be recovered here. Transfer to present-day care homes needs a new check.

The geographic test comprised 3,129 admissions in BC and 2,293 in Manitoba. The report excluded 169 and 87 from the score breakdown for data-entry errors. Seven and one hip fractures respectively remain in those groups by subtraction from the complete totals. For each scored level, both its hip and any-clinical-fracture percentages constrain its denominator. Exact sum constraints preserve every admission. With FRS, a quarter-capacity queue reached about 60/154 and 43/100 future cases of any recorded clinical fracture. Hospital records cover hip, spine, humerus, forearm and pelvis fractures. [External inputs and bounds](validation.csv) · [Source tables](https://doi.org/10.1186/s12877-018-1010-1)

## Reproduce

From this directory, use the [repository training environment](../../requirements.txt) with pandas, lxml, SciPy and Matplotlib. The XML and registry readers download and verify the source files by SHA-256. Default commands compare regenerated tables and model arrays to the committed versions.

```bash
mkdir -p /tmp/fracture-review
python source.py /tmp/fracture-review development
python source.py /tmp/fracture-review internal
python validate.py /tmp/fracture-review
python validate.py /tmp/fracture-review --training
python trials.py /tmp/fracture-review
for mode in conditional hip other retabulated; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python fit.py "$mode" "$setting" "$seed" || exit 1
    done
  done
done
python forecast.py
python forecast.py --retabulated
python score.py
python score.py --retabulated
python middle_levels.py
python verify.py /tmp/fracture-review
python figure.py /tmp/fracture-review/review.png
```
