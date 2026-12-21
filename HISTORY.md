# Study archive

Historical results through 20 December 2026. [Start with the current decision](README.md) · [Compare all rounds](RESEARCH.md)

**No. The growth tests disagreed.** **Azacitidine** looked promising once. Two other tests found much less cell growth at the same drug level. We’d set it aside. We found no evidence here that it prevents fractures.

[Compare all three diseases](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 5 osteoporosis plans for missing tests](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits&disease=osteo)

![Osteoporosis. Of 329 medicines, 1 depends on the study, 160 fell short and 168 had too little data.](docs/decision.svg)

**We missed a drug that prevented fractures.** ParticleGAN and the measured tissue model both put zoledronic acid last of four. It reduced new spine fractures in a trial in men. Both lists picked odanacatib, which raised stroke risk. Vitamin K1 still needs a clear repeat. [See what the trial results changed](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/EVERYDAY.md)

![The two lists both chose odanacatib and vitamin K1. Neither picked zoledronic acid, which reduced fractures.](docs/everyday.svg)

**All six rankings put bortezomib first among 26 drugs with missing data.** All three existing readings at the lower amount fell short, and growth screens raised warnings. We’d set this test aside. [See the result](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=extension&q=bortezomib)

**We recovered 41 more drug comparisons. Pralatrexate was still the only repeat.** Across 161 drugs it alone passed the gene check at two amounts. The growth tests raised warnings. [See why we’d set it aside](research/treatment/current_v17/PLATES.md)

**We spotted a warning in 16 of our first 20 picks.** Using RNA, we picked compounds that lowered a bone cell activity reading. ParticleGAN caught seven. We’d check cell health before trusting an apparent improvement in a bone marker. [Compare the results on 1,139 compounds](research/treatment/current_v17/OSTEOBLASTS.md)

**A dose choice changed the answer in one bone trial.** ParticleGAN and CellGemma picked odanacatib. The first dose missed the bone density test and three higher doses passed. A larger trial found more strokes. We would keep it off the shortlist. [Compare density with fracture results](research/treatment/current_v17/TRIALS.md)

**Predicting bone formation was harder.** In a separate comparison of 37 compounds, none of the first ten showed a low formation marker. The two low readings ranked 30th and 32nd. [See where the signals ranked](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/CONTEXT.md)

**What would change the answer?** Compare bone breakdown and formation in the same samples and check for cell injury before prioritizing a drug for fracture research.

[Look up all 329 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Open the illustrated report](https://difflabai.github.io/osteoporosis-perturb-gan/)

[Full report](RESEARCH.md) · [Treatment decisions](research/treatment/README.md) · [Study guide](STUDY_GUIDE.md)

<details>
<summary>Lab results, clinical studies and earlier model comparisons</summary>

**We found repeat signals, then checked cell growth.** In a separate test at a single lab concentration per compound, all ten of ParticleGAN’s first choices repeated. Nine raised growth warnings. Using direct averages also found ten repeat signals. [Check each drug](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/PLATES.md)

![Of 161 drugs, only pralatrexate passed the gene check at two levels. None passed growth too.](docs/repeat-levels.svg)

**The first reading found 16 repeat signals in 20 picks. ParticleGAN found 15.** Thirteen of those 15 came with low growth in another test. Faster screening would still leave us with that problem. [See where the 733 compounds fell short](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/RETEST.md)

![Bone repeat RNA hits in 20 choices. First reading 16, ParticleGAN 15 and fresh mixtures 14.](docs/retest-picks.svg)

**We recovered 73 results that passed the first bone screen and all three follow-ups.** Only three of ParticleGAN’s 20 picks passed the follow-ups. Two registered drug forms passed the full sequence, but exposure or harm makes both poor leads. [Check the two medicines](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/RECHECK.md)

![Of 20 ParticleGAN picks, 19 changed the target reading and three cleared the controls. The starting rule also got three.](docs/matched-retests.svg)

**We doubled the number of bone results that passed all three follow-ups, from three to six in 20.** The starting rule picked the same six. A simpler rule that focused on the weakest test got nine. Just three of the model’s six passed the first screen too. [Compare the three checks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/COMPONENT.md)

![In 20 picks the old model got three complete passes, the new model six and the weakest test rule nine.](docs/test-components.svg)

**The scan date predicted low bone density about as well as the blood model.** Both got about 86% of pairs right in the original study. ParticleGAN fell to 53% in another group. We need samples processed together before this score can guide a drug search. [Check which samples can be fairly compared](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/BLOOD.md)

![The blood model ordered 86% of pairs correctly in the first study and 53% in another. Half would be expected by chance.](docs/blood-test.svg)

**Five drugs passed the blood RNA check twice. All five missed in the third person.** No drug cleared the full test among 121. The results can’t tell us which drug prevents fractures. [Compare the 121 drugs](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/BLOOD_DRUGS.md)

![Matching drugs in pairs on 107 shared drugs. Chance 50%, ParticleGAN and CellGemma 48.8%, another lab 63.3%, the other two donors 70.0%.](docs/blood-drugs.svg)

**The bone panel helped tell drugs apart in blood.** In a test on 128 drugs, ParticleGAN’s search matched the right drug over a rival 55.8% of the time. A simpler rule got 57%. The two labs disagreed on which drugs moved the blood pattern away from low bone density. [Compare the labs](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/SPIN.md)

![On 128 drugs the search scored 55.8% and the best simpler rule 57%. On 14 drugs, using blood measurements from another study scored 70.3%. A guess scores 50%.](docs/spin.svg)

**Low bone cell activity often came with a second warning.** Of 17 compounds that triggered a warning in bone cells, 13 also lowered energy in neurons. In 20 picks, ParticleGAN caught five bone warnings. A simple cell count caught seven. [See which results overlap](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/THREE.md)

![In 20 picks ParticleGAN caught five bone warnings, all seen in another tissue. Cell counts at 3.33 µM found seven, including two seen only in bone cells.](docs/three-checks.svg)

**The new model caught four of 13 low readings in its first 20 picks.** A simple model caught five. Our earlier ParticleGAN search caught seven. We’d keep the earlier rule for comparison. [Compare 20 picks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/PAIRED.md)

![In 20 checks the paired model caught four low readings, the starting model five and direct training four.](docs/paired-models.svg)

**The first reading caught six of ten warnings by day 14. ParticleGAN caught three.** Eight warnings appeared only later. Keep the later check, even when a marker of bone formation looks good. [See which compounds changed by day 14](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/FIRST.md)

![In 20 checks, the first reading found six later warnings, ParticleGAN three and the model without the first reading one.](docs/first-reading.svg)

**We found no clear hip fracture advantage for dabigatran.** We checked four blood thinners against warfarin in 71,442 people. None showed a clear difference in serious hip fracture reports. Our lab screen used the precursor of dabigatran. [Check the drug forms and trial counts](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/ANTICOAGULANTS.md)

![All four intervals for serious hip fracture reports include no difference from warfarin.](docs/hip-reports.svg)

**Earlier medicine list. Only pralatrexate repeated the gene signal among 122 medicines.** We checked 1,260 combinations of medicine and amounts. All three that passed were pralatrexate, and all three raised growth warnings. [Compare two medicines](https://difflabai.github.io/copd-perturb-gan/comparisons/#compare?study=osteo&first=CHEMBL1201746&second=CHEMBL112) · [33 more at one amount](https://difflabai.github.io/copd-perturb-gan/comparisons/#gemma)

**Can we recognize a drop in bone cell activity?** ParticleGAN found one warning in 20 when it trained on a different test and seven when we matched the test. A simpler RNA model got 16. All three need a check in a fresh lab. [See the evidence](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/OSTEOBLASTS.md)

![With chemical families held out, all inputs regression found 11 warnings, the lab average eight, ParticleGAN and the best starting rule seven, RNA regression 16.](docs/osteoblasts.svg)

**Removing one gene reversed the small-panel bone score.** Even 18,593 genes gave an uncertain result in 30 women. Separate checks of bone breakdown and formation picked up changes that the broad score missed. [See what changed](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/TREATED.md)

**Could the models pick a treatment from clinical results?** Only two small molecules qualified. Neither first comparison passed. Denosumab reduced vertebral fractures in two trials. It’s an antibody, outside the scan for small molecules. [See all tests](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/TRIALS.md)

![Neither small molecule had a positive result on the selected comparison. Each CellGemma rule scored 0 in 1 and the three target rules scored 0 in 2.](docs/more-trials.svg)

**ParticleGAN caught seven of 13 low bone cell readings.** Small random changes to the starting rules caught seven too. These 20 checks used the original split of 79 compounds. [Compare the two searches](research/treatment/current_v17/CONTROLLERS.md)

**How well can the search learn a known answer?** We made a score from its 16 inputs using alternating positive and negative weights. The generated rules got 89.3% of the artificial pairs right. The starting rule got 90.9%. [See the model checks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/CONTROLLERS.md)

![In 20 checks, the first ParticleGAN search caught 7 warnings, the full reading with retention 7, the best starting rule 6 and reverse average 4.](docs/controller-check.svg)

**ParticleGAN caught about five of 13 warnings in 20 checks.** We regrouped the same 79 compounds 12 ways. Keeping the original cell profile in CellGemma caught six. We still need to measure how many cells survived. [See which inputs helped](research/treatment/current_v17/REPEATS.md)

**Which of two drugs showed low cell activity?** With CellGemma we got the order right 67% of the time, up from 46% without it. Generating a new bone cell profile did not clearly help. A simple average of the best starting rules got 69%.

![Correct order with the initial cell profile 70%, all profiles 67%, without a generated profile 63%, replacing the profiles with drug text 49%, without CellGemma 46%.](docs/warning-repeats.svg)

**On the first split, ParticleGAN caught seven of 13 warnings for low cell activity in 20 checks.** The best starting rule caught six and regression caught three. Four of the seven also showed a high marker of bone formation. We’d check both readings together. [See the seven warnings](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/WARNINGS.md)

**We checked 550 compounds against a separate bone study.** Five were on the study’s shortlist. All 18 rankings missed them in their first ten choices. That leaves too few examples to tell which method works better. [What the bone screen could tell us](research/treatment/formation_library/README.md)

**The earlier bone comparison.** A focused check picked it up in the same 30 samples. We need to measure both bone breakdown and bone formation. [See what the broad score missed](research/treatment/tissue_check/README.md)

**We checked 183 more compounds. None repeated the gene change at both amounts.** The lab agreed on the order just 52% of the time. Two ParticleGAN runs picked the stronger response 51% and 48% of the time. Guessing averages 50%. [Compare the tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#batches) · [Which compounds counted?](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/OUTSIDE.md)

**In the earlier test, we found better matches for 2,633 pairs of medicines.** Restoring missing tests gave a typical pair 18 comparable drug families, up from six. ParticleGAN picked the stronger gene response 54% and 53% of the time. Simple regression got 55%. [Compare the models](https://difflabai.github.io/copd-perturb-gan/comparisons/#matching) · [Compare any pair](https://difflabai.github.io/copd-perturb-gan/comparisons/#compare?study=osteo) · [Which missing results matter?](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#osteo)

**The earlier training set had too few positive examples.** Only two compounds passed the repeat gene test in the first stage of training. Both had growth warnings. [What we could learn](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/MATCHING.md) · [Earlier search](https://difflabai.github.io/copd-perturb-gan/comparisons/#proposals)

**We fixed how the model learns from two groups.** It now learns much of the change as bone cells mature. A simple average still predicted new donors better. We need to measure bone breakdown and formation directly. [Check ParticleGAN 0.19.0](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/LABELS.md) · [What changed with the release defaults?](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/DEFAULTS.md)

**Could more gene results settle the earlier ParticleGAN comparison?** No. Both runs picked nine of the same ten drugs as a simple average. A hit for any shared drug helps both lists equally. Each run could add at most one hit. We required two. We can settle all 28 differences between ten-drug lists with eight tests if we keep earlier misses, or 13 if we recheck single misses. [Four shared tests from the two earlier searches](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=both&disease=osteo) · [Check the possible outcomes](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#osteo)

Earlier comparison across cells · [Check the two results](research/treatment/matched_cells/README.md)

Earlier comparison of bone formation warnings · [Check the second study](research/treatment/wider_tests/README.md)

Earlier five-pick comparison · [Check missed warnings](research/treatment/drug_readouts/README.md)

**We found fracture reports for 18 more medicines.** None came from a trial that listed osteoporosis or low bone mass. Two knee pain trials recorded one hip fracture each, on opposite sides. That’s too little to tell whether capsaicin protects bones. [See the hip fracture counts](research/treatment/trial_events/README.md)

**Colchicine and pralatrexate passed the gene test. Neither held up.** One was tested above our blood estimate. For the other, one growth reading had counted twice and other tests raised warnings. [Why we set both aside](research/treatment/matched_cells/README.md)

**Fracture records were similar with atenolol and related drugs.** We could compare 3,373 older adults. Only 108 women had a prior record of osteoporosis, too few to answer the question for them. [Compare the fracture counts](research/treatment/follow_up_groups/README.md)

**Atenolol showed no clear hip benefit at two years.** Our screen found no repeat signal at two concentrations. In a separate trial of 420 women, hip density was higher than with placebo at six months. The difference was no longer clear at two years. Whether it prevents fractures remains unknown. [Compare our screen with the hip trial](research/treatment/missing_reports/README.md)

**Two trials compared drugs in women with low bone density.** One measured hip scores and the other a marker of bone breakdown. Neither showed whether the drugs prevent fractures. [What did the hip scans show?](research/treatment/active_comparisons/README.md)

**We could compare 591 more drug pairs.** Among the clearest new pairs, only pralatrexate reached the gene target on a repeat test. Other tests found poor cell growth. We’d set it aside. [Why the lead fell short](research/treatment/blood_bands/README.md)

**We can compare some drugs across labs.** Keeping the quarter of pairs with the biggest differences raised agreement from 59% to 74%. None of those 1,188 pairs also met both our blood and growth checks. [Where the shortcut worked](research/treatment/close_calls/README.md) · [Before filtering](research/treatment/plate_references/README.md)

**Tirbanibulin missed at both lower levels.** It had looked promising in two labs at a high level. Three readings from lower levels all missed. We have just one reading at the lowest level. [See how close it came](research/treatment/other_routes/README.md)

**We found fracture reports for two ParticleGAN picks.** The trials recorded too few fractures to tell if brexpiprazole or nilotinib protects bones. Both drugs still lack the lab results we need. [Check the two drug choices](research/treatment/shared_placebo/README.md)

**We can put 52 readings on hold.** For 30 medicines, a repeated miss at one level means that measuring the other level can’t make that pair pass. [Which missing tests could wait?](research/treatment/split_studies/README.md)

**We found two lab levels for two more medicines in other cells.** Carbamazepine and indomethacin both missed. Azacitidine still has a growth warning. [What did four more studies add?](research/treatment/new_screens/README.md)

**We recovered 100 of 143 missing gene tests.** Nine drugs met our target. Only linezolid and probenecid also fit the blood estimates. Both missed at every lower level tested. [What the second lab found](research/treatment/reframe/README.md)

**Of 39 drugs with uncertain blood levels, 29 had two lab levels we could compare in at least one scenario.** None passed both checks. Ten still need another level. [What would close the gaps?](research/treatment/free_drug/README.md)

**Another lab helped us predict six gene changes instead of three in ten picks.** All six needed more drug than our blood estimates support. [Did the extra lab help?](research/treatment/borrow_cells/README.md)

**Images filled a gap for four medicines.** We could compare cell counts with gene changes at two levels. None of the 13 first gene readings reached our target. [What did the images add?](research/treatment/image_counts/README.md)

**Did rosiglitazone prevent fractures?** We found no clear protection. We recovered fracture counts for 2,947 people in two Alzheimer’s trials. The share with fractures was higher on the larger dose in both studies, though the differences were uncertain. [Compare both trials](research/treatment/matched_trials/README.md)

**Three more drugs fell short in a limited check.** We matched old lab tests to blood levels in individual studies. The strongest new comparison was for acalabrutinib. [See the study check](research/treatment/reported_peaks/README.md)

**Two of the 160 misses need a second look.** We checked the chemicals that reached blood instead. Both fell short too. [Check the drug forms](research/treatment/active_forms/README.md)

**Mitoxantrone looked promising until we checked cell health.** As the bone signal fell, so did a measure of cell energy. We can’t tell if the drug helped bone cells. [See the other lab tests](research/treatment/original_screens/README.md)

**38 of the 168 medicines missing data had a result in a different lab test.** 38 had no clear result in our earlier cell search. Those results can help us decide what to measure next. [Look up the medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#screenknown)

**We recovered 17 growth tests from the original experiment.** 6 raised a warning at two neighboring drug levels. For bortezomib the warning came near the promising gene reading. We’d keep it off the shortlist. [See what changed](research/treatment/cell_functions/README.md)

**Melatonin’s benefit at the hip is still uncertain.** The first trial found less bone loss at one hip site. We found a second trial with usable hip scans from only 18 of 27 people. The results went in opposite directions in the two exercise groups. [See the trial results](research/treatment/paired_trials/README.md)

<details>
<summary>Which measurements could we reuse?</summary>

**What did the early test miss?** 5 of 132 medicines showed a warning at two drug levels that the early test missed. [See the change over time](research/treatment/tracked_times/README.md)

**Did the signal hold up?** 2 of 168 medicines appeared to switch on the vitamin D receptor. Both lost nearly all the cell energy signal. [Check the second reading](research/treatment/cell_readouts/README.md)

**Only pralatrexate repeated among 152 drugs at levels within our blood estimates.** All three signals came from the same two plates. The higher selected level raised a growth warning. [Did drug-free samples do the same?](research/treatment/solvent_repeats/README.md)

**All five repeats raised growth concerns.** Ranking by the first reading caught all five repeat signals in ten picks. The full gene pattern caught four. [Which tests should we repeat?](research/treatment/repeat_pattern/README.md) [Earlier comparison](research/treatment/repeat_value/README.md)

**Neither of the two best documented plans held up.** Mebendazole fits only some groups. A recorded test changes which levels to use for triclabendazole. Lower levels let us reuse one lab’s data for omeprazole. [Which tests still fit?](research/treatment/active_parent/README.md)

</details>

**115 of 168 incomplete comparisons need a new drug level.** For 13 more, we found two levels but need repeat tests. Every reading at those levels fell short. [Count the missing tests](research/treatment/equal_repeats/README.md)

<details>
<summary>What if the blood estimate changes?</summary>

**For 148 of the 168 incomplete results, a better blood estimate alone can’t help.** Every pair we could select missed the gene target or raised a growth warning. [See what’s missing](research/treatment/what_changes/README.md)

</details>

**Five of six later blood measurements let us check vismodegib. It fell short every time we could check.** Three groups were tested twice in one study. [Check the levels](research/treatment/human_observations/README.md)

**Did knowing the proteins a drug acts on help?** We found the same two signals with a simple average. The alpelisib test was above our blood estimate. For azacitidine, the answer still depends on which blood study we use. [See the protein check](research/treatment/target_check/README.md)

**Could we skip a lower drug level?** A shortcut kept both repeat signals. Changing the cutoff cut the saving from 88 tests to one. [See the repeat check](research/treatment/lower_dose/README.md)

**Can we use a six-hour test to fill a gap?** All three early signals fell short at 24 hours. The early test missed the one later signal. [Compare the same drug levels](research/treatment/other_times/README.md)

**Only one of three donors met the gene target on azacitidine.** A wider test flagged pitavastatin in all three. The lab level was about 1,000 times one blood estimate. We checked fracture reports and still can’t tell if it helps. [Check the fracture reports](research/treatment/donor_check/FRACTURES.md)

**Could more data show that ParticleGAN chose better medicines?** Using measured cells instead of generated ones gave exactly the same ten picks in both runs. Across all 186 medicines, measurements from other cells predicted the gene changes better. [Compare all rankings](research/treatment/what_changes/MODELS.md)

<details>
<summary>Earlier plans for missing readings</summary>

**Only two medicines had a promising first reading in range.** Bortezomib slowed cell growth in other tests. Secnidazole’s result didn’t hold up. Our earlier plan found 12 medicines where we could reuse growth data and measure gene activity at two new levels. [Which measurements could help?](research/treatment/missing_levels/README.md)

</details>

**We could follow three pairs of medicines through a second year.** No group showed a clear advantage for fracture records. Ten more pairs had enough people but too few events to compare. [Follow-up results](https://difflabai.github.io/osteoporosis-perturb-gan/follow.html) · [Exam comparisons](https://difflabai.github.io/osteoporosis-perturb-gan/exams.html) · [Methods and limits](research/treatment/daily_function/README.md)

<details>
<summary>Which results depend on the blood study?</summary>

**Three earlier results need a second look.** Other blood studies put amoxapine, ibutilide and risperidone below the levels needed for two readings. Their earlier results don’t tell us what happens at lower levels. [Which tests can we compare?](research/treatment/source_check/README.md) · [Earlier blood studies](research/treatment/parent_levels/README.md)

</details>

**Why we’d set azacitidine aside**

Across 31 cancer cell lines matched by name, the original growth check gave **99%** of the untreated signal. The first run and a separate study each gave **31%** at the same drug level. Slowing growth can also change gene activity. [See the comparison](research/treatment/growth_panels/README.md)

![At the same azacitidine level, median signals were 99% of control in the PRISM repeat, 31% in the first run and 31% in the NCI screen.](docs/search.svg)

The higher level could have lasted at most about 35 minutes on average in [one blood study](research/treatment/coverage/README.md). The lab checked gene activity after 24 hours. Azacitidine can [lower blood cell counts](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3495a71a-cc04-4776-851f-f185956f32af).

[Look up a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [View the report](https://difflabai.github.io/osteoporosis-perturb-gan/) · [Data and methods](research/treatment/repurpose/README.md)

<details>
<summary>What were the two checks?</summary>

1. **Gene activity.** Did the drug counter the changes in gene activity seen as cells that break down bone mature? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

In the first search, 70 of 71 medicines fell short on gene activity. One passed that check but slowed cell growth too much. We checked medicines listed in the US or Canada. We needed two lab readings and an estimate of the highest level of free drug in the blood. If either was missing, we couldn’t judge the drug. Levels in bone may differ.

[See the separate lab comparison](research/treatment/repurpose/README.md#exposure-and-harm)

</details>

<details>
<summary>Did ParticleGAN improve the search?</summary>

**ParticleGAN had no clear advantage.** Each run picked one medicine with a repeat gene change, azacitidine. A model using another cell type found five in ten. Four of the five had growth warnings.

At two levels within the blood estimates, only pralatrexate repeated the change at both. Near the higher level, growth was just 21% of the control signal.

We gave 33 methods the same 158 medicines. Each picked ten. We compared the first lab plate with the remaining plates together. Only two of the other model’s five signals held up on every plate. The difference between models is uncertain. In a separate check, we compared the same samples with all three patterns. The two bone matches without growth warnings both faded at a lower level.

![In ten picks each, both ParticleGAN runs and chemical similarity found one repeat. CellGemma drug features found three, and one other cell type found five, four with growth warnings.](docs/methods.svg)

[Compare all three patterns](research/treatment/specificity/README.md) · [Check all 33 methods](research/treatment/shared_tests/README.md) · [Earlier single-reading chart](research/treatment/shared_tests/original.svg)

**Google’s CellGemma picked all four repeat signals in ten choices at the lower test levels.** Three had low growth and one lacked a growth result. Two ParticleGAN runs found two and three. None gave us a treatment lead. [Did the order repeat?](research/treatment/plate_order/README.md)

![Lab repeats agreed on the order 68% of the time at the high level and 59% at lower levels. Regression matched the high-level order 58% of the time. ParticleGAN matched 53% and 55%.](docs/order.svg)

**Can we predict what’s missing?** We hid 1,271 lower readings for 183 medicines. In ten picks, ParticleGAN found three positive readings. A simpler method found four. A second study had no bone cells. [See the comparison](research/treatment/levels/README.md)

**An average hid a growth warning for capivasertib.** The lab reported 84% of its control signal across its panel at the higher amount. The cell line we used gave 62%. We’d keep the warning. Six of 26 planned bone experiments have readings at both amounts in these labs. [Check the two amounts](https://difflabai.github.io/copd-perturb-gan/growth-check/#find?disease=osteo&drug=CHEMBL2325741)

**Can other cells fill the gap?** We checked 138 medicines. Other cells missed both drugs that cleared the gene target twice. None supplied the missing lower reading for bortezomib. [Check the evidence](research/treatment/paired_cells/README.md)

We set aside the ranitidine readings because we couldn’t verify the drug form. [Check drug identities](research/treatment/available_peaks/README.md)

**We still have trial comparisons for 7 of 168 medicines missing lab data.** Four women had fractures in a small pioglitazone trial. That result is too uncertain to suggest protection. A larger trial in another population found more fractures with the drug. [Find a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/trials.html#find) · [What the trials tell us](research/treatment/hidden_measures/README.md)

**Can a lower reading fill the gap?** For 41 medicines, the higher reading already missed the gene target. Adding only a lower reading cannot make that pair pass. [See which tests matter](research/treatment/exposure_gaps/README.md#which-level-first)

**Could a better estimate change the result?** Acalabrutinib is the only one of 82 additional comparisons that could meet the gene target at two levels. We still need matching growth data. [What binding could explain](research/treatment/media_limits/README.md)

**We can plan gene tests for 3 more medicines.** We’d put 3 earlier plans on hold after conflicting growth tests. [Which tests are still worth doing?](research/treatment/growth_panels/README.md) · [Blood levels](research/treatment/exposure_gaps/README.md)

**Did the original results hold up if we required two usable plates?** 121 of 160 medicines still fell short. We could recheck 115 at the original levels and 6 at other measured levels. The remaining 39 need more data. [Check the repeats](research/treatment/exposure_gaps/README.md#repeat-measurements)

**Did the individual plates agree?** At their originally chosen levels, 114 medicines missed the gene target on repeated plates, 45 lacked repeats, one showed a repeatable gene change with a growth warning and one had mixed readings. This time we recalculated the gene change on each plate. [Compare the readings](research/treatment/individual_wells/README.md)

**Can we use the rejected measurements?** We checked 78 samples the lab had flagged. Including them would let us compare three more medicines. None would meet the gene target twice. [Check the evidence](research/treatment/flagged_samples/README.md)

**The strongest bone marker came with low cell activity.** Gemcitabine raised the marker to 356% of control. Cell activity fell to 75%. We also found that the promising decitabine test used nearly four times the blood estimate. [What did other cell tests show?](research/treatment/cell_checks/README.md)

**We’d set linifanib and rabusertib aside.** None of six plates met the gene target for linifanib. One of five did for rabusertib. [What changed beyond the product lists](research/treatment/wider_plates/README.md)

[How we combined the models](research/treatment/repurpose/README.md#what-particlegan-did) · [All model results](research/treatment/repurpose/performance.csv)

</details>

</details>
