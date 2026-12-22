# Does linagliptin prevent more broken hips than glimepiride?

**Our strongest reason to study linagliptin is fewer serious reports of low blood sugar. The hip fracture results conflict.** We used ParticleGAN and Google’s CellGemma to choose between diabetes medicines. We then checked the choice against trial records. This retrospective analysis cannot guide an individual treatment change.

Our model chose **linagliptin**. In [CAROLINA](https://clinicaltrials.gov/study/NCT01243424?tab=results) we found 7 versus 16 people with a serious hip fracture report plus 4 versus 4 with a broken femoral neck. The same person could appear in both lists.

| Trial | People on linagliptin with a report | People on glimepiride with a report |
| --- | ---: | ---: |
| CAROLINA | 7–11 of 3,023 | 16–20 of 3,010 |
| [Smaller trial](https://clinicaltrials.gov/study/NCT00622284?tab=results) | 1 of 776 | 0 of 775 |

Even in CAROLINA, the range of 95% odds intervals (0.12–1.57) allows for fewer or more broken hips. The [same trial’s later analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC7839453/) reported fewer fractures overall (hazard ratio 0.76, 95% interval 0.63–0.93) and fewer falls among people 75 or older (2.30 versus 4.12 per 100 person-years). Those exploratory results use broader outcomes and the same people.

**What would we study?** Serious low blood sugar reports were **3 versus 29** and serious fall reports were **31 versus 44** in CAROLINA. In the smaller trial the corresponding counts were **0 versus 3** for low blood sugar and **3 versus 2** for falls. The [earlier analysis](METABOLIC.md) explains why we would compare these diabetes treatments in older people at risk of falls. Track low blood sugar, falls, independently confirmed hip fractures and walking after injury together. The counts do not show that preventing low blood sugar prevented a fracture.

**Can those reports stand in for all broken hips?** In TECOS the serious hip code covered 11 people. Including related codes covered at most 19. The [dedicated fracture analysis](https://pubmed.ncbi.nlm.nih.gov/27607571/) reported 34 hip fractures. Definitions, observation periods and counting units can differ. We cannot recover a full fracture comparison by adding reports.

## What did our broader search recover?

We kept the [original 11 trials](DIABETES_CHOICE.md), then added 19 that compared diabetes medicines directly. We checked all 30 for serious reports under the original name and under related names.

| Search | First 11 with counts | Added 19 with counts | Total | Trials with a lower rate on one drug | Pairs we could score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original name | 1 of 11 | 2 of 19 | 3 of 30 | 3 | 3 |
| Broader definition | 2 of 11 | 6 of 19 | 8 of 30 | 8 | 6 |

Of 12,704 participants in the eight trials with counts, 31 to 39 had a serious report under the broader definition. We included fractures at the femoral neck and around the trochanter. We excluded an unspecified fracture of the thigh bone, a broken pelvis or a fall alone. We left missing counts blank. Two terms can refer to one person. In each arm we took the largest listed count as the minimum and the sum, capped at group size, as the maximum. The range covers only the reports we found. People whose event was never listed could change the result.

**No direct trial ruled out equal odds.** To score a pair, one medicine had to have a lower reported proportion under every possible overlap in at least one trial, with no other trial giving the opposite result. We kept a pair with conflicting results out of the score. We counted a pair once even if several trials tested it.

![Of 18 drug pairs, six had a lower rate of serious hip fracture reports on one drug. Changing one case could change all six results, one pair at a time.](../../../docs/matched-reports.svg)

## Did ParticleGAN help us choose?

**We found no reliable advantage.** Using the broader definition, our model picked the drug with a lower reported rate in 5 of 8 trials and 4 of 6 pairs. The model matched 2 of 2 pairs in the original trials and 2 of 4 in the added trials. After we dropped one pair at a time, the results ranged from 3 of 5 to 4 of 5. Drug order was a convention, with no clinical meaning. A rule that always takes one side can look good in a very small test.

| How we chose | Pairs that matched the lower reported rate |
| --- | ---: |
| ParticleGAN 0.19.1 Unified v17 + CellGemma | 4 of 6 |
| Measured tissue + CellGemma | 2 of 6 |
| Compressed tissue + CellGemma | 2 of 6 |
| Unified v21 profile + CellGemma | 3 of 6 |
| Always the first drug listed | 0 of 6 |
| Always the second drug listed | 6 of 6 |

**How easy was it to change a result?** After seeing the counts, we tried adding or removing a single affected person in one trial arm, keeping its size fixed. We tried each possible arm in turn. The same drug kept the lead in 1 of 8 trials and 0 of 6 pairs. The one trial was CAROLINA. Six people’s records would have to change in one group to erase the lower hip report rate in that trial under the closest overlap scenario. Its smaller companion disagrees, so the pair stays unresolved. In [another pair](https://clinicaltrials.gov/study/NCT02532855?tab=results) the model earned a hit for one report out of 307 versus one out of 306. That difference came entirely from the denominators. This tests sensitivity to one record. It cannot correct incomplete reporting.

## Can a common placebo connect more trials?

We compared each drug with its own placebo for the original hip fracture term. These trials enrolled people with type 2 diabetes and established cardiovascular disease. They followed people for about three years on average or at the median, with different safety reporting windows.

| Trial and medicine | Active | Placebo | Odds ratio (95% interval) |
| --- | ---: | ---: | ---: |
| [TECOS](https://pubmed.ncbi.nlm.nih.gov/26052984/) · sitagliptin | 5 of 7,266 | 6 of 7,274 | 0.83 (0.20–3.28) |
| [EMPA-REG](https://pubmed.ncbi.nlm.nih.gov/26378978/) · empagliflozin | 8 of 4,687 | 2 of 2,333 | 1.99 (0.40–19.27) |
| [VERTIS CV](https://pubmed.ncbi.nlm.nih.gov/32966714/) · ertugliflozin | 7 of 5,493 | 4 of 2,745 | 0.87 (0.22–4.08) |

We estimated how each of the last two drugs compared with sitagliptin **through placebo**. A ratio below one favors the other drug. The estimates and 95% intervals were 2.21 (0.26–31.04) for empagliflozin and 1.01 (0.14–8.04) for ertugliflozin. Neither tells us which drug better protects the hip.

These [indirect comparisons](https://training.cochrane.org/handbook/current/chapter-11) share TECOS. Removing either study in a comparison removes that estimate. Risk, other treatments and opportunities to observe an event can differ across trials. The registry windows extend up to 68 months in TECOS, five years in EMPA-REG and about six years in VERTIS CV. None of the six tests across the three projects passed the joint adjustment.

<details>
<summary>How we predicted, counted and checked the results</summary>

We published [the rules](https://github.com/difflabai/osteoporosis-perturb-gan/blob/5ba094af0cca059b4252b7064605dd6f2f02b249/research/treatment/current_v17/MATCHED_REPORTS_PLAN.md) and [the scores](https://github.com/difflabai/osteoporosis-perturb-gan/blob/3e5a6e7ca911a6aaa754d776b7d1d011a7bd40c2/research/treatment/current_v17/matched_reports/scores.csv) before merging the additional counts into this comparison. Earlier trial results were already known. We kept all eight earlier scores, added five medicines with comparable 1 µM inputs and ran each new CellGemma question twice. This is a modeled input concentration. It says nothing about a clinical dose. We used the same [balanced ranking and measured controls](FORMULATION_CHECK.md) as before. A repeated prediction adds no patient.

For the primary analysis, we calculated exact conditional 95% odds intervals at both extreme overlaps. We used a fixed-margin conditional comparison of the two active versus placebo odds ratios and adjusted the six two-sided tests together by Holm’s method. We required the model to beat the controls, keep its advantage with each pair left out and identify at least two independent, clear results for a pair with relevant patient evidence. None did. We added the [one-case check](https://github.com/difflabai/osteoporosis-perturb-gan/blob/f96b74c85715cb15b4eacfc68baaa23e28d03d22/research/treatment/current_v17/matched_reports_stress.py) after [saving the main results](https://github.com/difflabai/osteoporosis-perturb-gan/blob/1a30308d83b181838cd7e729eb739495fbcde1a1/research/treatment/current_v17/matched_reports/evaluation.json).

* [Trials, arm IDs, dates, blinding and reporting windows](matched_reports/protocols.csv) · [Terms and denominators](matched_reports/terms.csv) · [Other serious events and deaths](matched_reports/controls.csv)
* [Scores](matched_reports/scores.csv) · [Every trial](matched_reports/trial_errors.csv) · [Every pair](matched_reports/pairs.csv) · [Coverage](matched_reports/recovery.csv) · [Controls and chance](matched_reports/accuracy.csv) · [Remove a pair](matched_reports/omissions.csv)
* [Change one report](matched_reports/stress_trials.csv) · [Effect on drug pairs](matched_reports/stress_pairs.csv) · [Model after changes](matched_reports/stress_summary.csv)
* [Within each placebo trial](matched_reports/within.csv) · [Indirect estimates and adjusted tests](matched_reports/bridge.csv)

Use the [project environment](RELEASE.md) in this directory to check the saved model outputs and counts, then repeat the analysis.

```sh
export PYTHONPATH=..:../trial_effects
python matched_reports_infer.py --check
python matched_reports_counts.py --check
python matched_reports_eval.py --check
python matched_reports_stress.py --check
python -m unittest test_matched_reports test_matched_reports_stress
```

For a new inference check, pass the model snapshot and the release wheel to [the inference script](matched_reports_infer.py). Use `--prepare --check` for the prompts, then `--check` for inference. For raw extraction use [the counts script](matched_reports_counts.py) with `--archive` and `--active` pointing to the [earlier archives](METABOLIC.md) and [direct trial snapshot](DIABETES_CHOICE.md). Check hashes before interpreting an updated registry.

</details>
