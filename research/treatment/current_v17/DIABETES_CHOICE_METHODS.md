# How we compared two types of diabetes medicine

22 December 2026 · [Main answer](DIABETES_CHOICE.md) · [Plan before the new predictions](https://github.com/difflabai/osteoporosis-perturb-gan/tree/f07111bcdf3247000746bb23e0fac19f7e893d14/research/treatment/current_v17/DIABETES_CHOICE_PLAN.md) · [Choices before we joined the counts](https://github.com/difflabai/osteoporosis-perturb-gan/tree/c55f2c1b46b95dc4dd6249cdcdcd0c67e29605c0/research/treatment/current_v17/diabetes_choice)

**Our question was empagliflozin versus sitagliptin.** We also checked all 15 pairings of five SGLT2 inhibitors and three DPP-4 inhibitors. This study uses existing data. Trial descriptions, earlier research and some event names were already known. Saving a ranking before combining these files does not turn it into a prospective clinical trial.

## What we could compare directly

From [40,836 registrations](../trial_events/REPLAY.md), we found [49 possible matches](diabetes_choice/screen.csv). We kept 11 randomized trials with masked groups, at least 300 participants overall and the same background treatment policy. They covered seven different drug pairs and 6,689 people in the groups reporting serious adverse events. We combined disjoint doses within a trial and counted any common comparison group once. Five trials overlapped our earlier 97. The other six added **no informative comparison of a serious hip fracture report**.

We compared the odds of a report with an SGLT2 drug versus a DPP-4 drug within each study, then combined the information using an [exact calculation](metabolic_math.py). Below one means fewer reports in the SGLT2 group. An informative trial had complete counts and could distinguish the two arms. A missing term provided no information. A zero or an unbounded estimate can arise from a single event on one side. A dash means no estimate.

| Serious report | With counts out of 11 | Informative | Odds ratio | 95% interval |
| --- | ---: | ---: | ---: | --- |
| Hip fracture | 1 | 1 | unbounded | 0.026 to unbounded |
| Femoral neck fracture | 1 | 1 | 1.003 | 0.013 to 79.008 |
| Fall | 0 | 0 | — | — |
| Diabetic ketoacidosis | 2 | 1 | 0.000 | 0.000 to 19.420 |
| Hypoglycaemia | 0 | 0 | — | — |
| Dehydration | 1 | 1 | 0.484 | 0.006 to 38.105 |
| Urinary tract infection | 2 | 2 | unbounded | 0.204 to unbounded |
| People with any serious report | 11 | 11 | 1.118 | 0.848 to 1.481 |
| Reported deaths | 3 | 2 | unbounded | 0.417 to unbounded |

The one informative hip comparison had a zero count in the sitagliptin group. The interval extends from an odds ratio of 0.026 to an unbounded upper end. A single additional event can change the interpretation. None of the six additional trials supplied this term, and no trial supplied comparable counts for the exact serious fall term.

**Harms.** In the selected groups, 154 of 4,117 versus 91 of 2,572 people had a serious event. Only three trials provided the separate death counts, 3 of 790 versus 0 of 795. The limited reporting, different durations and small numbers leave substantial uncertainty. Individual reports can overlap. We did not add them to estimate a total. The absence of a term here cannot rule out a known risk.

[Groups and denominators](diabetes_choice/groups_used.csv) · [Events](diabetes_choice/events.csv) · [Separate drug pairs](diabetes_choice/comparisons.csv) · [One trial left out](diabetes_choice/omissions.csv) · [Registry sources](diabetes_choice/sources.csv)

## Did the models add information?

[ParticleGAN 0.19.1 with Unified v17](FORMULATION_CHECK.md) estimated the tissue difference for bone breakdown. Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) received the resulting pattern, drug name and structure at a nominal 1 µM. We kept the first two positions, both directions of change and blank subtraction. All eight drugs plus the blank gave matching predictions on repeat. This is a predicted response. It does not measure exposure, tolerability or a clinical effect.

For each class we averaged its drug scores with equal weight. For the named pair we compared just the two drug scores. Those answers can differ. We counted a direction once per informative pair, even if it appeared in several studies.

| Method | Higher average | Named pick | Direction matched |
| --- | --- | --- | ---: |
| ParticleGAN v17 | DPP-4 | empagliflozin | 1 of 1 |
| ParticleGAN v21 | DPP-4 | sitagliptin | 1 of 1 |
| Measured tissue | DPP-4 | empagliflozin | 1 of 1 |
| Compressed tissue | SGLT2 | empagliflozin | 1 of 1 |
| Changed the question only | DPP-4 | empagliflozin | 1 of 1 |
| Changed the scoring only | DPP-4 | sitagliptin | 1 of 1 |
| Always SGLT2 | SGLT2 | empagliflozin | 0 of 1 |
| Always DPP-4 | DPP-4 | sitagliptin | 1 of 1 |

Empagliflozin ranked first and sitagliptin second. The earlier ParticleGAN setting reversed that choice. On the only pair with a hip fracture count, every tissue method chose the side without the event. A rule that always picked a DPP-4 inhibitor did just as well. Using the first prediction position alone switched the named choice to sitagliptin. Subtracting the reference response switched the class to SGLT2.

No approach met the [planned test](DIABETES_CHOICE_PLAN.md) for an advantage of v17. It would need at least three informative pairs and a higher correct count than every main baseline even after omitting each trial. The [three disease decisions](diabetes_choice/family.csv) also required matching evidence from two sources after accounting for all three primary questions within each source. None qualified.

[Predictions](diabetes_choice/scores.csv) · [Class and drug choices](diabetes_choice/choices.csv) · [Observed directions](diabetes_choice/directions.csv) · [Robustness](diabetes_choice/accuracy.csv)

## What the separate survey could add

We used [MEPS](../daily_function/REPLAY.md), a US household survey. We kept people with diabetes reporting purchases during their first interview from 2013 onward, with one studied medicine from either class, in years containing both comparison groups. We required age 65 or older and no recorded fracture in year one. The main outcome was a fracture recorded in year two. A purchase cannot establish continued use. We did not add these people to trial totals.

Nine starting years contributed both classes. Seven years had eligible users on both sides of the named pair, with 82 and 171 followed. The empagliflozin group fell below the prespecified 100 eligible. Repeating with limb fractures, women only or women with an existing osteoporosis record did not provide a supported estimate. A new condition record need not mean a new fracture.

The [survey analysis](diabetes_meps.py) uses the original design and weights, then balances the groups on recorded health, other medicines, demographics and year. We required at least 100 eligible and 80 measured per group, 10 with and 10 without the outcome per group, 12 clusters per side and 12 design degrees of freedom, effective counts of 45 or more and standardized differences at most 0.10. Secondary checks used the earlier limits of 40 measured, 10 with and 10 without the outcome, eight clusters and eight degrees of freedom, effective counts of 25 and balance within 0.15. Unsupported estimates are withheld. Treatment choice, kidney function, diabetes severity and unrecorded health changes can bias comparisons.

[Coverage](diabetes_choice/coverage.csv) · [Primary survey estimates](diabetes_choice/survey.csv) · [Secondary checks](diabetes_choice/checks.csv)

## Why the stair estimate is fragile

We stored the [original comparisons](https://github.com/difflabai/osteoporosis-perturb-gan/blob/e81dc2bf388fc0c76904c5284ea244a3c0a021fe/research/treatment/current_v17/diabetes_choice/checks.csv) and a [follow-up plan](https://github.com/difflabai/osteoporosis-perturb-gan/blob/a1b42c37149d1eaeae719e0ec24294ca70ab075d/research/treatment/current_v17/DIABETES_MOBILITY_PLAN.md) before the extra tests. This is a post hoc analysis. The [survey codebook](https://meps.ahrq.gov/data_stats/download_data/pufs/h202/h202cb.pdf#page=62) distinguishes climbing ten steps from walking three blocks or a mile. The [separate serious difficulty question](https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_codebook.jsp?PUFId=H225&varName=DFWLKC4) includes both walking and stairs.

| More reports of new difficulty per 100 | SGLT2 vs DPP-4 | Empagliflozin vs sitagliptin |
| --- | ---: | ---: |
| Counts | 15/86 vs 28/203 | 12/60 vs 14/125 |
| No weights | 3.6 | 8.8 |
| National survey weights alone | 7.2 | 15.0 |
| Health and demographic adjustment alone | 6.5 | 9.9 |
| Both adjustments, 95% interval | 11.3 (2.7 to 19.9) | 13.2 (4.7 to 21.6) |
| After capping large weights | 11.8 | 15.0 |
| Largest share of the second group’s weighted events | 43% | 54% |
| Years we could leave out, with estimates still supported | 8/9 | 2/7 |
| P after 16 checks | 0.157 | 0.053 |
| P after 42 checks | 0.430 | 0.140 |

The class estimate uses the same people as the named pair plus others. Dropping a starting year never changed the direction when enough people remained. Several omissions left too little evidence. The original class comparison included 28 reports in the second group, with only about four equally weighted reports’ worth of information after adjustment. Capping weights didn’t reverse the estimate. The many outcomes and uneven influence still make it unsafe to infer causation.

Among 61 and 162 people who also bought the same drug at the next interview, the estimated gap was **10.6 more per 100** (4.4 to 16.7). This was the only one of 38 extra tests below 0.05 after adjustment (0.044). Conditioning on a later purchase can select people who stayed on treatment for reasons related to their health. This subgroup overlaps the original and does not independently confirm it. Adjusting the original class comparison for baseline mobility or use of loop diuretics separately left intervals including zero. The survey cannot fully account for why people started these drugs.

Walking three blocks and a mile had estimated class differences of 7.6 and 6.0 more per 100, with intervals spanning zero. The standing comparison lacked support. Neither the class nor the exact pair cleared the [follow-up criteria](diabetes_choice/mobility_decision.csv). The [earlier result with two blood pressure medicines](BLOOD_PRESSURE.md) uses a different comparison in the same survey. It cannot validate this one.

[Original 42 tests](diabetes_choice/mobility_family.csv) · [All 38 follow-ups](diabetes_choice/mobility_detail.csv) · [Effect of weighting](diabetes_choice/mobility_weights.csv) · [Year checks](diabetes_choice/mobility_influence.csv)

## Reproduce the results

Use [the same Python environment](RELEASE.md) from this directory. Check saved outputs offline.

```sh
python -B diabetes_infer.py --saved
python -B diabetes_rank.py --check
python -B diabetes_events.py --check
python -B diabetes_eval.py --check
python -B diabetes_mobility.py --check
python -B -m unittest test_diabetes_choice test_diabetes_mobility
```

For a full check, use the [original trial pages](../trial_events/REPLAY.md) as `$LABELS`, [MEPS files](../daily_function/REPLAY.md) as `$MEPS`, and the same model and wheel as in [the tissue replay](FORMULATION_CHECK.md). Store the registry results outside the checkout. Only run the download command when refreshing an external cache. Changes in a source file require review.

```sh
python -B diabetes_arms.py "$LABELS" --check
python -B diabetes_infer.py "$GEMMA" --wheel "$WHEEL" --prepare --check
python -B diabetes_infer.py "$GEMMA" --wheel "$WHEEL" --check
python -B diabetes_rank.py --check
python -B diabetes_events.py --cache "$EVENTS" --download
python -B diabetes_events.py --cache "$EVENTS" --check
python -B diabetes_meps.py "$MEPS" --check
python -B diabetes_eval.py --peers "$PEER1/summary.json" "$PEER2/summary.json" --check
python -B diabetes_mobility.py "$MEPS" --peers "$PEER1" "$PEER2" --check
```

Set `$PEER1` and `$PEER2` to the corresponding diabetes_choice directories in [COPD](https://github.com/difflabai/copd-perturb-gan/tree/b685191f7a5847e0b533e477a1f2b139e3af2e46/research/treatment/current_v17/diabetes_choice) and [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/tree/76abaaf26d88a7e9d7c3d55b7d60e18865061c9f/research/treatment/current_v17/diabetes_choice). These links fix the versions used here.
