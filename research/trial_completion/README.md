# Does monthly risedronate help more women finish two years of follow-up?

In the trial of a single 150 mg monthly dose, 137/650 women left before two years, compared with 144/642 on 5 mg daily. The difference was −1.35 per 100 women (95% CI −5.85 to +3.15). Monthly dosing may suit a patient’s preferences, but these trials leave its effect on persistence uncertain.

## What happened in the trials

The source trial gave 75 mg on two consecutive days each month. The independent trial gave 150 mg on one day each month. Both compared monthly oral risedronate with 5 mg daily, enrolled women with postmenopausal osteoporosis, and used double-blind study procedures. All-cause exits use disposition totals. Adverse-event exits use the safety tables in both studies. The source disposition table lists one more adverse-event exit in each arm (80 and 86) than the safety table (79 and 85). The all-cause totals are the same under either definition. [Two-day schedule, Tables 2 and 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3528955/) · [Single-day schedule, Figure 1 and Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3536944/)

In the single-day trial 94/650 versus 104/642 women left in year one. Among women who finished year one, 43/556 versus 40/538 left in year two, including 26 versus 25 for adverse events. This second comparison is conditional on remaining in follow-up. The published analysis omits two randomized people who never received a dose. Counting both as noncompleters and trying all three allocations gives a two-year difference from −1.59 to −1.11 per 100, with every interval spanning zero. [Trial flow, Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3536944/) · [Denominator sensitivity](disposition_effects.csv)

The single-day and daily groups gained 4.2% and 3.9% in lumbar-spine bone density at two years. Nonvertebral fractures occurred in 28/650 versus 25/642 women, a difference of +0.41 per 100 (95% CI −1.81 to +2.64). Serious adverse events occurred in 77 versus 51 women. An exploratory average of the two independent monthly-versus-daily trials gave +3.79 women with serious adverse events per 100 (95% CI +1.32 to +6.27). The cause of this imbalance is unresolved. These data leave both the effect on persistence and the fracture-prevention difference uncertain. [Single-day trial, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3536944/) · [Previous fracture and safety analysis](../regimen_delivery/README.md)

The table counts people. Differences are monthly minus daily per 100 participants with pointwise Newcombe 95% intervals. Each person who left early has one primary exit reason.

| Trial | Outcome | Monthly | Daily | Difference per 100 (95% CI) |
|---|---|---:|---:|---:|
| Two consecutive days monthly | Left study early | 142/616 | 146/613 | −0.77 (−5.50 to +3.97) |
| Two consecutive days monthly | Adverse-event exit | 79/616 | 85/613 | −1.04 (−4.86 to +2.77) |
| Two consecutive days monthly | Other exit | 63/616 | 61/613 | +0.28 (−3.12 to +3.67) |
| One day monthly | Left study early | 137/650 | 144/642 | −1.35 (−5.85 to +3.15) |
| One day monthly | Adverse-event exit | 80/650 | 84/642 | −0.78 (−4.43 to +2.87) |
| One day monthly | Other exit | 57/650 | 60/642 | −0.58 (−3.74 to +2.58) |

## Can the model predict a difference in completion?

We fitted the same conditional generator to two representations of the published source counts. One training row describes one outcome. In the second representation a row holds the fractions who completed the study, exited for an adverse event or exited for another reason in a group of 16. Circular windows through four permutations give each source participant the same weight. These overlapping windows add no new participants. Each generated row is projected onto the set of three nonnegative probabilities summing to one. The soft readout averages those probabilities. The hard readout counts which category is largest on each draw. [Protocol fixed before fitting](PROTOCOL.md) · [Source counts](source.csv)

All forecasts used only the source trial. The two empirical comparators estimate a probability for each class from the observed participants, either within each arm or pooling the arms. Each uses a half-count per class. The primary comparison required lower external error in the between-arm difference in all-cause exit and a paired 95% interval entirely below zero for the change in three-category log loss against all three specified comparators. We gave the two arms equal weight in the loss. The intervals condition on the frozen forecasts and the participants in each external trial. Trial selection and previously reported observations make this a retrospective test. [Frozen probabilities](forecasts.csv) · [All paired intervals](comparisons.csv)

The external study here is One day monthly. The observed difference was −1.35 exits per 100. Lower error and log loss indicate better forecasts.

| Source-only prediction | Predicted difference per 100 | External difference error, points | External log loss |
|---|---:|---:|---:|
| Group of 16, soft | −0.0002 | 1.3528 | 0.67151 |
| Individual, hard | +0.0000 | 1.3530 | 0.67299 |
| Individual, soft | +0.0002 | 1.3531 | 0.67258 |
| Observed source arms | −0.7640 | 0.5890 | 0.67246 |
| Pooled source | +0.0000 | 1.3530 | 0.67244 |

The grouped model missed the prespecified comparison. Its change in log loss relative to observed source-arm frequencies was -0.00095 (paired 95% CI -0.00324 to +0.00133). Averaged across source arms, classes and the two seeds, the absolute source probability error was 1.06 percentage points for grouped soft predictions and 0.99 for individual hard classifications. Primary and alternative transport settings gave the same forecasts in this experiment. [Source diagnostics](source_diagnostics.csv) · [External scores](scores.csv)

## Why the earlier binary model gave equal event counts

In the earlier treatment-delivery analysis, changing the arm label moved continuous scores but never changed the binary event classification in 32,768 matched pairs. Here we compared the midpoint’s distance from zero with half the shift induced by changing the label. Even the smallest excess of distance over half-shift across all pairs was 0.603 on the model score scale. A linear soft readout clipped to [0, 1] predicted a +0.14 per 100 difference for nonvertebral fracture, against a source difference of +0.62 and a replication difference of +0.41. The older hard readout predicted zero. [Earlier analysis](../regimen_delivery/README.md) · [Distances to threshold](prior_margins.csv) · [All binary readouts](prior_scores.csv)

## Reproduce

Eight source fits use ParticleGAN 0.16.2 and the ALZ Unified v17 formulation. Each fit runs 3,000 updates, with matched draws from two arms and 4,096 draws per arm. The seeds are 22 and 251. Receipts contain source and input hashes, model versions, learning curves at three training durations, and draw diagnostics. [Shared study environment](../clinical_response_replication/README.md) · [Formulation](../patient_outcomes/formulation.json) · [Fitted weights and receipts](fits)

```sh
python research/verify_formulation.py --check-pypi
python research/trial_completion/test_model.py
python research/trial_completion/analyze.py freeze
python research/trial_completion/analyze.py score
python research/trial_completion/prior_readout.py
python research/trial_completion/disposition.py
```

Refit the grouped primary model at seed 22 with `python research/trial_completion/model.py group16 primary 22`.
