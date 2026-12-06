# Did intermittent vitamin D prevent a first fracture across community trials?

The UK four-monthly vitamin D trial reported fewer first fractures. The larger Australian D-Health trial found little absolute difference over five years with monthly supplementation. Its crude 95% interval included both a small benefit and a small harm.

Trivedi and colleagues randomized 2,686 UK community-dwelling people aged 65–85, mostly men, to 100,000 IU oral vitamin D₃ every four months or placebo for five years. They ascertained incident fractures by questionnaire or death certification. The age-adjusted relative risk for a first fracture at any site was 0.78 (95% CI 0.61 to 0.99). In D-Health, 21,315 Australians aged 60–84 were randomized to 60,000 IU monthly or placebo. Of these, 20,326 had linked data for the fracture analysis. The mean age was 69.3 years, 45.7% were women and median follow-up was 5.1 years. For all fractures the hazard ratio was 0.94 (95% CI 0.84 to 1.06). For hip fractures it was 1.11 (0.86 to 1.45). Schedules, ascertainment and populations differed. [UK trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC150177/) · [D-Health fracture analysis](https://pubmed.ncbi.nlm.nih.gov/37011645/)

Two other randomized comparisons put the decision in context. In VITAL, 2,000 IU daily gave 769/12,927 versus 782/12,944 people with an incident fracture over a median 5.3 years (HR 0.98, 95% CI 0.89 to 1.08). In Australian women aged 70 or older at high fracture risk, 500,000 IU once yearly increased the rate of falls (incidence rate ratio 1.15, 95% CI 1.02 to 1.30) and fractures (1.26, 1.00 to 1.59). The earlier UK result therefore gives limited support for routine intermittent supplementation as fracture prevention in an unselected community population. Treating documented deficiency or selecting an osteoporosis drug requires evidence in people with those indications. [VITAL](https://doi.org/10.1056/NEJMoa2202106) · [Annual-dose trial](https://pubmed.ncbi.nlm.nih.gov/20460620/)

## Randomized outcomes

The event was at least one documented fracture. The table counts participants and reports pointwise Newcombe 95% intervals for absolute differences.

| Trial | Active | Placebo | Active minus placebo, percentage points (95% CI) |
| --- | ---: | ---: | ---: |
| Trivedi | 119/1,345 | 149/1,341 | −2.3 (−4.5 to +0.0) |
| D-Health | 568/10,154 | 603/10,172 | −0.3 (−1.0 to +0.3) |

## Does enrichment improve the external forecast?

We trained on the first trial, froze each estimate, and scored it against the second. The ordinary and enriched fits share the ALZ Unified v17 architecture, optimizer settings, 3,000 updates and two seeds on ParticleGAN 0.16.2. The enriched fit gives every observed event eight times its usual training weight. We divide the generated odds by eight to correct for that change. The saved learning curves measure error against each fit’s own training distribution. Corrected clinical risks are evaluated separately. The models see aggregate arm counts, with no individual predictors. The source and target populations can differ in ways the counts cannot capture. [Protocol](PROTOCOL.md) · [Shared formulation](../patient_outcomes/formulation.json)

| Source-only forecast | Predicted active event rate | Predicted placebo event rate | Absolute effect error (percentage points) | Mean log loss |
| --- | ---: | ---: | ---: | ---: |
| Observed arm rates | 8.85% | 11.11% | 1.93 | 0.23208 |
| Smoothed arm rates | 8.88% | 11.14% | 1.93 | 0.23222 |
| Common source risk | 9.98% | 9.98% | 0.33 | 0.23184 |
| Separate models, ordinary | 6.23% | 13.42% | 6.85 | 0.23531 |
| Separate models, enriched | 8.88% | 11.33% | 2.11 | 0.23272 |
| Joint model, ordinary | 8.17% | 8.17% | 0.33 | 0.22462 |
| Joint model, enriched | 10.30% | 10.30% | 0.33 | 0.23340 |

The primary enriched model missed the prespecified requirement for an advantage. Compared with observed arm rates, its absolute treatment-effect error changed by +0.2 percentage points and its mean log loss changed by +0.00064 (conditional 95% CI +0.00059 to +0.00069). Against the ordinary separate models its error changed by −4.7 points and its loss by -0.00259 (95% CI -0.00356 to -0.00163). Lower values favor enrichment. One target trial informs this comparison. [All fits and benchmarks](scores.csv) · [Paired loss intervals](comparisons.csv)

Source-arm reconstruction was as follows (active 8.85% observed, 6.23% estimated under ordinary sampling and 8.88% after correcting the enriched estimates / control 11.11% observed, 13.42% estimated under ordinary sampling and 11.33% after correcting the enriched estimates). The [source fit table](source_fit.csv) records positive draws before correction and the actual participant denominator in each arm.

When given the external placebo count, the enriched source odds ratio predicted a treated event rate of 4.59%. The empirical odds ratio predicted 4.67%, and assuming no treatment effect gave 5.93%. The observed treated risk was 5.59%. These forecasts use extra comparator information unavailable to the source-only methods. [Comparator-anchored scores and risk difference and ratio benchmarks](anchored_scores.csv)

## Sensitivity to missing records and supplement schedule

D-Health randomized 10,662 people to vitamin D and 10,653 to placebo. Fracture outcomes were missing from the linked analysis for 508 and 481, respectively. Without assumptions about these participants, the all-randomized risk difference could range from −4.8 to +4.4 percentage points. These are identification bounds. The confidence interval in the randomized outcomes table describes sampling among participants with linked data. [Parent trial assignments](https://doi.org/10.1016/S2213-8587(21)00345-4) · [Missing-data bounds](additional_effects.csv)

As an exploratory test of a different dosing schedule, VITAL recorded an active-minus-placebo difference of −0.1 (−0.7 to +0.5) percentage points. The source-only observed-arm and enriched forecasts missed that difference by 2.17 and 2.35 points. The daily trial provides a second external population with a fracture outcome. The protocol records that its published result was known when the secondary analysis was added. [VITAL trial](https://doi.org/10.1056/NEJMoa2202106) · [All frozen rules in VITAL](daily_scores.csv)

## Reproduce

Use the [shared study environment](../clinical_response_replication/README.md) from the repository root. The prepare step reconstructs weighted training rows from the original counts. Freeze needs only the source trial and its saved models. Anchor needs the target comparator. Score requires the target active arm.

```sh
python research/verify_formulation.py --check-pypi
python research/event_enrichment/train.py prepare
python research/event_enrichment/evaluate.py freeze
python research/event_enrichment/evaluate.py anchor
python research/event_enrichment/evaluate.py score
python research/event_enrichment/sensitivity.py
```

To retrain the active-arm enriched primary seed-22 fit, run `python research/event_enrichment/train.py fit enriched active primary 22` after preparing the inputs.
