# Could a diabetes medicine help prevent falls or hip fractures?

[See our later direct comparison of two kinds of diabetes medicine](DIABETES_CHOICE.md)

**We found a reason to look at low blood sugar. We couldn't confirm fewer injuries.** In a large diabetes trial, both our model and a simple rule picked **linagliptin** over **glimepiride**. Fewer people on linagliptin had reports of serious low blood sugar, falls or hip fractures. Only the low blood sugar difference was clear in our comparison. **We wouldn’t choose an osteoporosis treatment from this result.**

![Fewer serious low blood sugar reports with DPP-4 inhibitors than with sulfonylureas in both sets of diabetes trials. The direction for serious falls reversed, with 8 versus 2 in the follow-up trials.](../../../docs/metabolic.svg)

## Did the injury signal repeat?

We went back to the [CAROLINA trial](https://clinicaltrials.gov/study/NCT01243424?tab=results) and looked for other randomized comparisons of these drugs. We found two. We also checked the wider group of 13 other masked trials of a DPP-4 inhibitor such as linagliptin against a sulfonylurea such as glimepiride. These drugs can differ in how often blood sugar falls too low. The studies did not tell us who fell after an episode or how often the same person appears under different terms.

| People with a serious report | CAROLINA, linagliptin vs glimepiride | Other trials with counts | DPP-4 inhibitor vs sulfonylurea | Other trials, odds ratio (95% interval) |
| --- | --- | ---: | --- | --- |
| Low blood sugar | 3/3,023 vs 29/3,010 | 5 of 13 | 2/3,398 vs 9/2,522 | 0.21 (0.02–1.01) |
| Fall | 31/3,023 vs 44/3,010 | 4 of 13 | 8/3,337 vs 2/2,447 | 3.55 (0.70–34.61) |
| Hip fracture | 7/3,023 vs 16/3,010 | 1 of 13 | 1/64 vs 0/65 | Too few to estimate a finite ratio |

* **What looked promising.** Our CAROLINA hip fracture estimate was 0.43 (0.15–1.12). A separate term for fractures at the neck of the thigh bone had four reports on each side. A [published analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC7839453/) used wider fracture definitions, time to first event and an analysis population of 3,014 vs 3,000. It reported 174 vs 223 fractures in that analysis, hazard ratio 0.76 (0.63–0.93). This is an additional analysis of the same trial. We can’t use it as a second sample.
* **What we could check again.** Neither other trial of the same pair reported the exact hip term. [One](https://clinicaltrials.gov/study/NCT00622284?tab=results) had three serious falls vs two, and zero vs three serious low blood sugar reports. Across the wider group all four informative fall comparisons pointed the other way from CAROLINA. With only ten people affected in those reports, even the direction remains uncertain. The most encouraging follow-up, serious low blood sugar in five trials, had P 0.051 before and 0.31 after correction. None of the [six planned checks](fall_risk/checks.csv) passed.
* **Other evidence for low blood sugar.** Ten trials reported the corresponding non-serious term, 189/4,957 vs 999/4,072. The severity categories have different reporting thresholds and cannot be summed. We excluded a row for [NCT00701090](https://clinicaltrials.gov/study/NCT00701090?tab=results) where the denominators added up to 1,037 despite an enrollment of 1,035. In the separate open [GRADE trial](https://pubmed.ncbi.nlm.nih.gov/36129996/) we found 9/1,268 vs 28/1,254 under “Severe Hypoglycemia” for sitagliptin vs glimepiride. It uses different words and a different design. [All counts](fall_risk/counts.csv) · [Assigned groups](fall_risk/groups.csv)
* **An independent check on daily life.** In US household survey data from 2012–23, only 28 older adults with diabetes were eligible on linagliptin. Even comparing classes, 204 versus 711, we found too few subsequent fractures to report. For new difficulty climbing stairs the adjusted difference was −0.6 percentage points (−7.3 to +6.1) in the eligible subset. [Survey checks](fall_risk/survey.csv)

## Did the model help us choose?

For the 13 other trials we kept the [original scores](https://github.com/difflabai/osteoporosis-perturb-gan/blob/a822c23ca817e5695dd62f91df76a41147caa9ed/research/treatment/current_v17/fall_risk/choices.csv). ParticleGAN and CellGemma chose the DPP-4 inhibitor 11 times. They chose glimepiride over saxagliptin and over omarigliptin. A simple rule always chose the DPP-4 inhibitor, based on the [known risk with glimepiride](https://www.dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=2794f86b-d521-414b-8154-5dd1e2519653&type=display).

| Choice | Serious low blood sugar, preferred vs other | Non-serious, preferred vs other |
| --- | --- | --- |
| Simple rule | 2 vs 9 | 189 vs 999 |
| Measured tissue and CellGemma | 2 vs 9 | 278 vs 910 |
| ParticleGAN and CellGemma | 3 vs 8 | 278 vs 910 |

The simpler rule had fewer reports on the preferred side in this sample. The methods largely picked the same arms. They do not represent separate sets of patients. The model was ranking a bone-related response, with no training on low blood sugar. [Follow-up plan](FALL_RISK_PLAN.md) · [All methods and denominators](fall_risk/methods.csv) · [Each deletion](fall_risk/omit.csv)

Across **placebo trials**, the hip fracture estimates for DPP-4 drugs, SGLT drugs and GLP-1 drugs were 0.69 (0.34–1.34), 1.02 (0.74–1.41) and 1.24 (0.86–1.78). These are separate populations. The estimates cannot rank the three classes against each other. A hip fracture report does not establish a low-trauma fracture.

**What could change the decision?** The question is relevant for people who need diabetes treatment and have high fracture risk. We would need comparable follow-up, verified falls, low-trauma fractures, ability to walk, treatment persistence and actual drug exposure. CAROLINA compared oral linagliptin 5 mg with glimepiride 1–4 mg. The diabetes drug [linagliptin](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=dfe327e8-f6ab-41e5-bdef-d520118cd83a) has warnings including pancreatitis and serious skin reactions. The studies here cannot establish an effect on bone strength or tell an individual to change medicine.

## What did ParticleGAN add?

We ranked 15 drugs by how much their targets changed in tissue. Scores tied at the cutoff in all three diseases. For nine small molecules we could also ask Google’s [CellGemma](SECOND_GENE_PLAN.md) about the drug itself. We compared predicted gene changes with the changes we wanted to reverse. The main model used tissue profiles from [ParticleGAN 0.19.1](RELEASE.md), trained with the same two-group setup across the three projects. The comparison used the original measurements in the same calculation. Both read the first two positions in the model response. We kept both directions of change.

| First three of nine | First | Second | Third |
| --- | --- | --- | --- |
| ParticleGAN and CellGemma | Sitagliptin | Empagliflozin | Sotagliflozin |
| Measured tissue and CellGemma | Empagliflozin | Dapagliflozin | Sitagliptin |

Across all 15 drugs none met our initial screening rule, five fell short and ten had too little evidence. All three model picks were unresolved. The [first choices](https://github.com/difflabai/osteoporosis-perturb-gan/blob/11fdad124712d564647a3508d85b98874c3cbbf5/research/treatment/current_v17/metabolic/orders.csv) and [additional choices](https://github.com/difflabai/osteoporosis-perturb-gan/blob/0c5dd4fb3746d10cfa4c1a54687a22d49f083df5/research/treatment/current_v17/additional/choices.csv) were public before we collected the corresponding counts for this analysis. We already knew study labels and some published results. Prior model training could include public reports.

We then asked which of two drugs to prefer in 13 randomized comparisons. On **serious hip fracture reports**, only three trials were informative. ParticleGAN picked the side with fewer reports in two and more in one. The odds ratio for the preferred side was 0.47 (0.17–1.15). The measured comparison agreed on 12 of 13 choices and had the same result. **No clear win on any of the 13.** We kept ties and missing results in the budget and required at least two more clear wins than every other rule. No method qualified. [Choices](additional/choices_checked.csv) · [All 29 methods](additional/adjusted.csv) · [Drop a study or pair](additional/remove.csv)

## Where do the numbers come from?

We used the same 97 [randomized trial registrations](../trial_events/REPLAY.md) across the three diseases. Each project asked a different question. We started with 26 large placebo trials and followed up with 71 other trials, including trials with multiple doses and active comparisons. None matched the earlier project comparison. We selected studies using the intervention names, group descriptions and event labels in 40,836 registry records. This is a selected sample. We cannot infer how often these diagnoses occur across all trials.

* **The event matters.** Count a person once per term, using that term’s denominator in each group. Only 25 of the 71 additional trials supplied complete counts for the exact term. A missing term is unknown. Two zeros tell us nothing about direction. Similar labels, doses sharing a control and different time windows cannot be added as independent results.
* **Compare inside each trial.** A result below one favors the drug for that coded report. The 95% intervals come from [exact conditional odds](metabolic_math.py) assuming a shared odds ratio. Trial sizes, treatment allocation, safety populations and follow-up differ. Comparing pooled percentages can give a different answer. The figures don’t establish what happened to people who stopped treatment.
* **Keep the two searches separate.** The [initial screen](METABOLIC_PLAN.md) required lower rates in two or more trials and an upper 95% limit below one. A pooled estimate at or above one fell short. An inconclusive lower estimate or no information stayed unresolved. We also required a result stable to study removal and correction for 45 drug questions. We checked nine class questions separately. Neither test family gave a priority. The [follow-up](ADDITIONAL_PLAN.md) adjusted for two planned lung questions and 46 exploratory questions separately. We also adjusted across the 87 model comparisons. None passed. All use Holm correction. Combined estimates are descriptive.
* **Keep chemical identity separate from access.** We used the same checked small-molecule parent at 1 µM in each prompt. We repeated 40 prompts in the first search and 24 in the second across four tissue inputs. The comparison can use molecules beyond a single country’s drug list. It cannot show the concentration reached in a person or establish that a product is on sale. Peptides stayed in the target analysis.

[First trial arms](metabolic/protocols.csv) · [First counts](metabolic/counts.csv) · [Initial decisions](metabolic/decisions.csv) · [Other trial arms](additional/protocols.csv) · [Other counts](additional/fractions.csv) · [All estimates](additional/associations.csv) · [One study left out](additional/omissions.csv) · [Serious events and deaths](additional/exposure.csv)

## Check the analysis

From this directory, use the [current environment](RELEASE.md). The saved predictions, inputs and aggregate tables support these checks without downloading the model or collecting new outcomes.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B metabolic_panel.py --check
python -B metabolic_infer.py --check
python -B metabolic_rank.py --check
python -B metabolic_events.py --check
python -B metabolic_eval.py --check
python -B additional_panel.py --check
python -B additional_infer.py --check
python -B additional_rank.py --check
python -B additional_events.py --check
python -B additional_eval.py --check
python -B additional_pairs.py --check
python -B additional_family.py --check
python -B fall_risk_eval.py --check
python -B -m unittest test_metabolic test_metabolic_eval test_additional test_fall_risk
```

To repeat inference, pass the pinned local CellGemma snapshot as a positional argument and `--wheel "$W"` to both inference scripts. The [original](metabolic/predictions.json) and [follow-up](additional/predictions.json) receipts identify the environment.

To recheck the registry extraction, set `LABELS` to the [label archive](../trial_events/REPLAY.md) and `AD` to a separate cache. Use the exact archived versions. For the survey, set `MEPS` to the [survey cache](../follow_up_groups/PLAN.md). The commands below stop on changed data. Omit `--fetch` for a populated cache.

```sh
python -B metabolic_panel.py "$LABELS" --check
python -B additional_panel.py "$LABELS" --check
python -B metabolic_events.py "$AD/events" --fetch --check
python -B additional_events.py "$AD/followup" --fetch --check
python -B fall_risk_panel.py "$LABELS" --check
python -B fall_risk_events.py "$AD/fall" --fetch --check
python -B fall_risk_survey.py "$MEPS" --check
```
