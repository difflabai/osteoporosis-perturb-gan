# Osteoporosis · Which existing medicines might prevent fractures and keep people mobile?

Our machine learning models simulate gene activity in cells that break down bone.

**161 of 329 medicines** had two lab readings within estimated blood levels. We counted medicines that shifted gene activity toward an earlier stage of normal development. [How it works](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#explained)

| Concentration | Closer on average |
|:--|--:|
| Higher | 21 of 161 |
| Lower | 18 of 161 |
| Both | 6 of 161 |

With gemcitabine and pralatrexate, the gap narrowed at both concentrations in all six runs. Both raised a cell growth warning. [See gemcitabine’s runs](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL888&runs=1#explore)

We averaged six simulations using drug responses from leukemia cells. We didn’t measure bone loss or fractures.

## Results by medicine

We chose the first three medicines using only the higher concentration. The remaining rows include every other medicine whose average gap narrowed at both concentrations.

The percentages show the average change in the gap between simulated gene patterns. A plus sign means closer and a minus sign means farther apart.

| Medicine | Higher | Lower | Runs closer at both | Cell growth |
|:--|--:|--:|--:|:--|
| 1. [Hydroxyurea](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL467&runs=1#explore) | +0.4153% | −0.2402% | 0 of 6 | No warning |
| 2. [Gemcitabine](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL888&runs=1#explore) | +0.3563% | +0.4062% | 6 of 6 | Warning |
| 3. [Penicillin V](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL615&runs=1#explore) | +0.3446% | +0.0130% | 2 of 6 | Incomplete |
| 4. [Pralatrexate](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL1201746&runs=1#explore) | +0.2925% | +0.2532% | 6 of 6 | Warning |
| 7. [Duvelisib](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL3039502&runs=1#explore) | +0.1732% | +0.4195% | 4 of 6 | Incomplete |
| 11. [Labetalol](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL429&runs=1#explore) | +0.1160% | +0.0167% | 3 of 6 | Incomplete |
| 13. [Thioridazine](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html?drug=CHEMBL479&runs=1#explore) | +0.1123% | +0.0410% | 4 of 6 | Incomplete |

The six runs used overlapping training samples. The cell growth check cannot establish safety.

Lab measurements told us which genes rose or fell. We kept both concentrations fixed and varied how far the model moved in that direction. At 5% of the distance between the two observed group averages, 11 of 161 medicines moved closer at both levels. At the planned 10% shift, the count was 6. At 20%, it was 0.

[Original ranking](https://github.com/difflabai/osteoporosis-perturb-gan/blob/0a281b6d0cdc3a37627e580dc05450fa66762d66/research/treatment/simulation/levels/high/ranks.csv) · [Compare all medicines](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#explore) · [View the model checks](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#checks)

## Drug search

### Zoledronic acid helped in all three trials we matched.

**About 3 to 6 fewer people in 100 had a new spine fracture on X-ray** over two years compared with placebo. Our first ranking of four drugs missed zoledronic acid. Giving more weight to the size of the benefit put it first.

**We matched results in men, women and a mostly female group in Japan.** One trial found more serious heart rhythm problems. A simple estimate beat ParticleGAN. [Check the scans, harms and forecasts](research/treatment/current_v17/MATCHED_EVIDENCE.md)

![Over two years, about 3.3 fewer men per 100, 5.5 fewer women per 100 and 5.8 fewer people per 100 in Japan had a new spine fracture on X-ray with zoledronic acid. All three intervals favor treatment.](docs/same-question.svg)

### Could we predict the drop in spine fractures?

**We came close for teriparatide and denosumab.** Drug targets took us from 12 to all 14 comparisons. Hip density alone did just as well for these two and won overall after we removed one discontinued drug and trained again. [See the fracture rates and the failed retest](research/treatment/current_v17/TARGET_FORECAST.md)

![Lower spine fracture odds. Teriparatide forecast 70.9%, revised 69.7%, observed 71%. Denosumab forecast 71.5%, revised 70.3%, observed 69%.](docs/target-forecast.svg)

### Did a blood pressure medicine help prevent fractures?

**We couldn’t confirm fewer fractures.** Comparing people on the same other blood pressure medicines gave us nine usable comparisons, up from six. We saw higher hip density with hydrochlorothiazide and with valsartan than with amlodipine. Our model had picked amlodipine both times. People taking valsartan also reported less new trouble with stairs. We couldn’t confirm a difference in walking. [See the scans, fractures and mobility results](research/treatment/current_v17/BLOOD_PRESSURE.md)

![We could compare nine pairs for fractures and ten for hip density. Two density differences passed the checks. No fracture comparison did.](docs/blood-pressure.svg)

### We found more hip fractures under other names.

**We still can’t say which drug prevents more broken hips.** Looking for fractures at the neck of the thigh bone helped us compare eight trials, up from three. The largest comparison favored linagliptin over glimepiride. A smaller one went the other way. [Check the 30 trials](research/treatment/current_v17/MATCHED_REPORTS.md)

![Of 18 drug pairs, six had a lower rate of serious hip fracture reports on one drug. Changing one case could change all six results, one pair at a time.](docs/matched-reports.svg)

### We missed the better drug in both fracture trials.

Our model picked **risedronate** in one trial and **alendronate** in another. In both, fewer people on **teriparatide** had a new spine fracture on scans. We found no new use for a drug. [A separate trial of two blood pressure drugs](research/treatment/current_v17/PRESSURE.md) recorded too few hip fractures to tell which was better.

**ParticleGAN** learned from cells that break down bone. We repeated the test with cells that build bone. **Both picks changed to teriparatide.** A simple average made the same switch. We already knew the trial results, so we can’t count these as new wins. [Compare the two trials](research/treatment/current_v17/COMPARATORS.md)

![ParticleGAN chose the drug with more new spine fractures in both trials. The rates were 12.0% with risedronate versus 5.4% with teriparatide and 7.7% with alendronate versus 1.7% with teriparatide.](docs/comparators.svg)

### Did adverse events lead more people to leave?

**Possibly with teriparatide.** More people left after an adverse event in both trials, but chance could explain either gap. We also checked two other fracture trials. With abaloparatide, about **four more people in 100** left for this reason than on placebo. [Compare benefits and reasons for leaving](research/treatment/current_v17/COMPLETION.md).

![Adverse-event exits per 100. For teriparatide we estimate 1.2 more than risedronate and 5.6 more than alendronate. Against placebo, abaloparatide had 4.35 more and romosozumab had virtually no difference.](docs/completion.svg)

### Did the new search pick zoledronic acid?

**No. It ranked third for two places.** In a separate test of four drugs, ParticleGAN kept both starting picks. Odanacatib reduced fractures but increased strokes. Risedronate’s result was uncertain. We also checked a vitamin K1 trial. A single unreported first fracture could erase the smallest apparent benefit. [Compare all four and check the vitamin K1 counts](research/treatment/current_v17/RANK_TRANSFER.md). [Counting the size of the benefit](research/treatment/current_v17/PREFERENCES.md) moved zoledronic acid to first and dropped odanacatib. The change came from the starting rule.

![Odanacatib and risedronate stayed first and second. Zoledronic acid, which reduced spine fractures, stayed third. Vitamin K1 stayed fourth and its result remains unclear.](docs/rank-transfer.svg)

### Did the weekly tablet prevent more fractures?

**We couldn’t tell.** We checked fracture counts behind the scan results. More women gained spine density on weekly risedronate after breakfast than on the daily tablet before breakfast. The gap was uncertain. **Two women in each group** had a new spine fracture at one year. ParticleGAN got the direction right on nine density comparisons, but a simple curve came closer on size. [Check the schedules and fractures](research/treatment/current_v17/RESPONDERS.md).

![For weekly versus daily risedronate, 87.4% versus 81.5% gained spine density at the one-year endpoint. New spine fractures affected two women in each group. The two-year counts were two versus five.](docs/response.svg)

### Did hip density predict fewer spine fractures?

**Yes, in one more trial.** We kept denosumab out of training. Given the hip result and the placebo fracture rate, ParticleGAN predicted **1.62%** with denosumab. Similar trials suggested **1.59%**. [X-rays showed 1.47%](research/treatment/current_v17/OUTSIDE.md) in men on hormone therapy for prostate cancer. Both estimates came close. This is an established use. **Could the cell model help?** We tested nine medicines by leaving out each drug class in turn. Combining ParticleGAN and CellGemma underestimated the benefit of zoledronic acid. [Hip density alone was more accurate](research/treatment/current_v17/MOLECULE_FORECAST.md).

![By year three, 3.86% on placebo had a new spine fracture. With denosumab, ParticleGAN predicted 1.62%, similar trials predicted 1.59% and X-rays showed 1.47%.](docs/outside.svg)

### Did the inhaler we flagged lead to more fractures?

**We couldn’t show an increase.** In a large COPD trial, **2.1%** of people in each group had a fracture over one year. ParticleGAN and CellGemma flagged budesonide. [Rewriting the same number](research/treatment/current_v17/INHALER_PLASMA.md) moved the flag to another inhaler. [Why the hip scans still matter](research/treatment/current_v17/INHALER_BONE.md)

![Budesonide was flagged in 39 of 343 ways of writing the same three drugs. In ETHOS, 46 of 2,144 people with budesonide and 44 of 2,125 without it had a fracture.](docs/inhaler-bone.svg)

### Can diabetes medicines prevent broken hips?

The direct trial of **empagliflozin** and sitagliptin gave no hip fracture count. A difference on stairs depended heavily on a few survey reports. [See the 11 trials and the stair check](research/treatment/current_v17/DIABETES_CHOICE.md) · [Check the earlier low blood sugar comparison](research/treatment/current_v17/METABOLIC.md)

![Only one trial listed hip fractures. One person on canagliflozin and none on sitagliptin had one. There was no hip fracture count for empagliflozin versus sitagliptin.](docs/diabetes-choice.svg)

### Can the model recognize a real drug response?

Only sometimes. In 30 women, a score using six genes picked up the expected difference between denosumab and placebo in **93% of comparisons**. A simple score got **92%**. The six genes gave no clear answer in a separate study of estradiol. [See both tests](research/treatment/current_v17/FORMATION.md)

**Zoledronic acid went from third to first** when we read more of CellGemma’s answer. It reduced spine fractures in a trial in men. Removing genes that the model said both rose and fell knocked it out of the top two. [Compare all four drugs](research/treatment/current_v17/FULL_DECODER.md) Another pick, **odanacatib**, raised stroke risk. [Earlier choices](research/treatment/current_v17/SECOND_GENE.md) · [Safety](research/treatment/current_v17/EVERYDAY.md)

### No reliable lab lead. The growth tests disagreed.

Of **329 medicines**, 160 fell short and 168 lacked enough data. **Azacitidine** looked promising in one test, but cells grew poorly in two others. We’d set it aside.

![Osteoporosis. Of 329 medicines, 1 depends on the study, 160 fell short and 168 had too little data.](docs/decision.svg)

We also found enough repeat tests for 161 drugs, up from 120. Only pralatrexate changed gene activity consistently at both levels. Growth tests raised concerns. [Which bone tests repeated?](research/treatment/current_v17/PLATES.md) [Earlier bortezomib check](research/treatment/clinical_overlap/README.md)

1. **Gene activity.** Did the drug counter the changes in gene activity seen as cells that break down bone mature? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

We checked medicines listed in the US or Canada. We needed two reliable lab readings within the estimated blood range. The lower level had to be at most half the higher one. These lab tests can’t establish a benefit to patients. Drug levels in blood can differ from those in bone. [How we compared medicines](research/treatment/exposure_gaps/PLAN.md)


[Find missing tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=all&disease=osteo) · [Compare all three diseases](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 5 osteoporosis plans for missing tests](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits&disease=osteo)

## Next experiment

### Why we’d set azacitidine aside

ParticleGAN picked it twice. The drug changed gene activity in leukemia cells, but slowing cell growth can also change gene activity. We compared **31 cancer cell lines** by name across three tests.

**At the same drug level, two tests gave just 31% of the untreated signal.** The test we originally used gave 99%. In another study, the type of leukemia cell we used for the gene test gave 66% at a nearby level.

The original result also depended on a brief peak in one blood study. The higher level could have lasted **at most about 35 minutes** on average. The gene test ran for **24 hours**, with one reading at each level. Azacitidine can [lower blood cell counts](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3495a71a-cc04-4776-851f-f185956f32af).

![At the same azacitidine level, median signals were 99% of control in the PRISM repeat, 31% in the first run and 31% in the NCI screen.](docs/search.svg)

[Compare the growth tests](research/treatment/growth_panels/README.md) · [Blood studies](research/treatment/coverage/README.md) · [Original gene chart](docs/gene-levels.svg)

## Model test

### Did training with ParticleGAN help?

**ParticleGAN 0.19.1 reproduced all 22 current fits.** For donors left out of training, the default model had 7.1% more error than a simple average when predicting the difference between bone cell groups. [What we fixed](research/treatment/current_v17/LABELS.md) · [See the errors and repeat the training](research/treatment/current_v17/RELEASE.md#run-the-current-training-comparison) The tissue profiles from ParticleGAN 0.19.0 matched exactly. [All 20 compound picks also stayed the same](research/treatment/current_v17/RIDGE.md). A simpler rule found 9 passes against our 6.

**The type of cell changed both picks.** ParticleGAN and a simple average agreed in both cell types. We couldn’t test CellGemma on these two pairs because its small molecule list left out teriparatide. [Which drugs could we compare?](research/treatment/current_v17/COMPARATORS.md)

**ParticleGAN had no clear advantage.** Each run picked one medicine with a repeat gene change, azacitidine. A model using another cell type found five in ten. Four of the five had growth warnings. At two levels within the blood estimates, only pralatrexate repeated the change at both. Near the higher level, growth was just 21% of the control signal. We gave 33 methods the same 158 medicines. Each picked ten. We compared the first lab plate with the remaining plates together. Only two of the other model’s five signals held up on every plate. The difference between models is uncertain. In a separate check, we compared the same samples with all three patterns. The two bone matches without growth warnings both faded at a lower level.

![In ten picks each, both ParticleGAN runs and chemical similarity found one repeat. CellGemma drug features found three, and one other cell type found five, four with growth warnings.](docs/methods.svg)

[How we gained 85 comparisons](#paired-levels) · [What the bone screen could tell us](#formation-library) · [Check the second study](#wider-tests) · [Check missed warnings](#drug-readouts) · [Check the bone test](#tissue-check) · [What the second lab found](#second-lab) · [Compare both trials](#matched-trials) · [See the trial results](#more-trials) · [What we found inside the tables](#recovered-trials) · [Compare other cells](#matched-cells) · [Follow people over time](#follow-up-groups) · [Check missing trial reports](#missing-reports) · [Compare two treatments](#active-comparisons) · [Compare within blood estimates](#blood-bands) · [Check large differences](#close-calls) · [Compare separate tests](#plate-references) · [Check lower levels](#other-routes) · [Compare different amounts](#shared-placebo) · [Compare safety reports](#trial-events) · [Which tests can wait?](#split-studies) · [Four more studies](#new-screens) · [Compare drug-free samples](#solvent-repeats) · [Which signals repeat?](#repeat-pattern) · [What blood data could settle](#free-drug) · [Compare the extra lab](#borrow-cells) · [Compare all three patterns](#three-patterns) · [Check all 33 methods](research/treatment/shared_tests/README.md) · [Earlier single-reading chart](research/treatment/shared_tests/original.svg) · [Check the study peaks](#study-peaks) · [Check the drug forms](#active-forms) · [Results from cell images](#image-counts) · [Mitoxantrone in bone cells](#other-screens) · [Why we’d set bortezomib aside](#growth-records) · [Count the missing tests](#repeat-cost) · [Which ones need a repeat?](#repeat-value) · [Did the signal hold up?](#second-reading) · [What did the early test miss?](#later-check) · [Can we skip the lower test?](#lower-dose) · [Did protein data help?](#proteins) · [Did people reach the lab levels?](#exposure) · [Which levels still fit?](#blood-fit) · [What if the blood estimate changes?](#missing-tests)

## What did the models add?

**Google’s CellGemma picked all four repeat signals in ten choices at the lower test levels.** Three had low growth and one lacked a growth result. Two ParticleGAN runs found two and three. None gave us a treatment lead. [Did the order repeat?](research/treatment/plate_order/README.md)

**How reliable were the earlier rankings?** We put two medicines side by side at the same level and asked which moved gene activity further in the desired direction. The first row shows how often the lab repeated the order. The others show how often each model matched the lab.

![Lab repeats agreed on the order 68% of the time at the high level and 59% at lower levels. Regression matched the high-level order 58% of the time. ParticleGAN matched 53% and 55%.](docs/order.svg)

**The model learned something about the drugs, but couldn’t pick a winner.** Training on more blood measurements improved drug matching from 52% to 60%. Chemical structure alone reached 63%. None of 121 drugs passed all the checks in three donors. This test can’t tell us which drug would prevent a fracture. [What we learned from the repeats](research/treatment/current_v17/CALIBRATION.md)

![None of 121 drugs passed in all three donors. The model matched 60% of drug pairs, chemistry 63% and lab repeats 84%.](docs/calibration.svg)

**The reverse search could never have found the three warnings.** It could rank 31 of 79 drugs. All three that lowered the bone formation marker fell outside that list. Two have measured RNA we can still use. [Which drugs dropped out?](research/treatment/current_v17/INVERSE.md)

![DrugReflector matched 31 of 79 drugs. None of the three warnings were in reach. Every rule scored zero on the matched set.](docs/inverse.svg)

**Comparing drug RNA with bone formation moved AGK2 from 34th to first.** It showed a warning in a lab test for slower bone formation. Measured cells found the same warning. Changing which cells we fed CellGemma left our five picks unchanged and missed both warnings. [What made the difference?](research/treatment/current_v17/FORMATION_BRIDGE.md)

![Direct matching moved AGK2 from 34th to first of 37. The main test missed both warnings.](docs/bridge.svg)

**Adding the cell model made fracture forecasts worse for 8 of 9 drugs.** Once we had the change in hip density, using CellGemma and ParticleGAN to model bone formation and breakdown raised average error by 10%. [Which forecasts changed?](research/treatment/current_v17/HIP_FORECAST.md)

![Adding the model increased average error from 0.173 to 0.191. Only alendronate improved, by less than 0.001.](docs/hip-forecast.svg)

**We could finally score all three bone warnings. We still missed them.** A new way to compare RNA expanded the search from 31 drugs to all 79. The first warning ranked 24th. Matching against bone formation directly had put AGK2 first among the 37 with RNA. [Which comparisons did we recover?](research/treatment/current_v17/EXPANDED.md)

![The first low bone signal ranked 24th of 79. Scriptaid ranked 64th and AGK2 ranked 78th.](docs/expanded.svg)

**ParticleGAN went from six to eight complete lab passes in 20.** A simpler model got nine. A vote on one pick per group cut our count to five. The only extra medicine to pass was cortisone acetate, which carries a fracture warning. [See the new choices](research/treatment/current_v17/SIGNED.md)

![Allowing negative weights raised bone lab passes from six to eight. Voting reduced this to five. The forest had nine in 20.](docs/signed.svg)

**Our original scoring rule could never pick cortisone acetate.** It was the only one of seven familiar compounds to pass the later checks. At least five competitors would always rank higher. Its fracture warning still rules it out as a lead here. [What our search could reach](research/treatment/current_v17/ATTAINABLE.md)

![Of 100 lab passes, 36 could reach the top five in their group. The starting rules reached 22. The extra ParticleGAN proposals added none.](docs/attainable.svg)

**All five picks failed the comparison test.** ParticleGAN missed the only complete pass in 12 candidates. All 12 changed the bone signal, but only one left both the comparison signal and cell health checks clear. [See where the five fell short](research/treatment/current_v17/PRIOR_USE.md)

![None of the five choices passed. Equal weights found the only pass, cortisone acetate, which carries a fracture warning.](docs/prior-use.svg)

**Training on the two control tests found fewer lab passes.** Our new ParticleGAN search found three full passes in 20 picks. A simple rule found nine. Among 12 compounds with prior human use or development records, the only pass rose from eighth to fourth. It was cortisone acetate, which carries a fracture warning. [What changed in the comparison](research/treatment/current_v17/CONTROL_FILTER.md)

![Among 20 picks, our new control-based model found three complete passes and a simple rule found nine. Requiring the first screen narrowed the difference to five versus six. The familiar set overlaps the larger one.](docs/control-filter.svg)

**A bone scan can’t answer the fracture question.** Our model picked amlodipine over hydrochlorothiazide for people who also needed blood pressure treatment. A trial recorded serious hip fractures in 22 and 20 people, respectively. The difference was too small to call. [See how the trial and two US surveys compare](research/treatment/current_v17/PRESSURE.md)

![Serious hip fractures in a trial of blood pressure medicines. Twenty of 5,757 people on hydrochlorothiazide and 22 of 5,740 on amlodipine. No clear winner.](docs/pressure.svg)

**Same drug, different pick.** Rewriting the chemical structures moved vitamin K1 from first to fourth and put zoledronic acid on our two-drug list. Standardizing the text removed the variation. It didn’t improve the original choices. [See which drugs moved](research/treatment/current_v17/NOTATION.md) · [Our rounding check](research/treatment/current_v17/PRECISION.md)

![Vitamin K1 ranked first, fourth and second across three ways of writing the same molecules. Zoledronic acid took its place in one of the two-drug lists.](docs/notation.svg)

**We recovered both fracture choices using hip density.** A rounding error had left ParticleGAN predicting two near ties. After we fixed it, the model favored teriparatide over both alternatives, as did a simple calculation. About six fewer people per 100 with follow-up scans had a new spine fracture in each study. [See the results and missing scans](research/treatment/current_v17/LINKED.md)

![Teriparatide versus risedronate and alendronate. ParticleGAN moved from two near ties to predicting lower odds of a spine fracture in both trials. A simple estimate agreed. Some people missed scans.](docs/linked.svg)

**We then tested seven other drugs against placebo.** All seven estimates pointed to fewer new spine fractures, as ParticleGAN predicted. It underestimated the difference for abaloparatide. A simple comparison using real trials was slightly more accurate overall. [Compare forecasts with scans](research/treatment/current_v17/OTHER_TRIALS.md)

![The model predicted lower odds of a new spine fracture in three trials with direct hip density measurements. Each trial showed a larger difference than predicted.](docs/other-trials.svg)

**All six rankings put bortezomib first among 26 drugs with missing data.** All three existing readings at the lower amount fell short, and growth screens raised warnings. We’d set this test aside. [See the result](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=extension&q=bortezomib)

**We recovered 41 more drug comparisons. Pralatrexate was still the only repeat.** Across 161 drugs it alone passed the gene check at two amounts. The growth tests raised warnings. [See why we’d set it aside](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/PLATES.md)

**We found repeat signals, then checked cell growth.** In a separate test at a single lab concentration per compound, all ten of ParticleGAN’s first choices repeated. Nine raised growth warnings. Using direct averages also found ten repeat signals. [Check each drug](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/PLATES.md)

**We spotted a warning in 16 of our first 20 picks.** Using RNA, we picked compounds that lowered a bone cell activity reading. ParticleGAN caught seven. We’d check cell health before trusting an apparent improvement in a bone marker. [Compare the results on 1,139 compounds](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/OSTEOBLASTS.md)

**A dose choice changed the answer in one bone trial.** ParticleGAN and CellGemma picked odanacatib. The first dose missed the bone density test and three higher doses passed. A larger trial found more strokes. We would keep it off the shortlist. [Compare density with fracture results](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/TRIALS.md)

**Predicting bone formation was harder.** In a separate comparison of 37 compounds, none of the first ten showed a low formation marker. The two low readings ranked 30th and 32nd. [See where the signals ranked](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/CONTEXT.md)

![Of 161 drugs, only pralatrexate passed the gene check at two levels. None passed growth too.](docs/repeat-levels.svg)

**The first reading found 16 repeat signals in 20 picks. ParticleGAN found 15.** Thirteen of those 15 came with low growth in another test. Faster screening would still leave us with that problem. [See where the 733 compounds fell short](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/RETEST.md)

![Bone repeat RNA hits in 20 choices. First reading 16, ParticleGAN 15 and fresh mixtures 14.](docs/retest-picks.svg)

**We recovered 73 results that passed the first bone screen and all three follow-ups.** Only three of ParticleGAN’s 20 picks passed the follow-ups. Two registered drug forms passed the full sequence, but exposure or harm makes both poor leads. [Check the two medicines](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/RECHECK.md)

![Of 20 ParticleGAN picks, 19 changed the target reading and three cleared the controls. The starting rule also got three.](docs/matched-retests.svg)

**We doubled the number of bone results that passed all three follow-ups, from three to six in 20.** The starting rule picked the same six. A simpler rule that focused on the weakest test got nine. Just three of the model’s six passed the first screen too. [Compare the three checks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/COMPONENT.md)

![In 20 picks the old model got three complete passes, the new model six and the weakest test rule nine.](docs/test-components.svg)

**Four rounds still gave six complete bone test results in 20.** ParticleGAN kept the same 20 compounds. A simpler rule that ranked each compound by its least promising test found nine passes. No medicine on our lists made the 20. [See which checks failed](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/ITERATION.md) [What limited the search?](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/CHOICE.md)

![Six of 20 passed after either one or four rounds. Ranking by the weakest predicted test gave nine passes.](docs/iteration.svg)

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

**Removing one gene reversed the small-panel bone score.** Even 18,593 genes gave an uncertain result in 30 women. Separate checks of bone breakdown and formation picked up changes that the broad score missed. [See what changed](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/TREATED.md) · [See what the broad score missed](#tissue-check)

**Could the models pick a treatment from clinical results?** Only two small molecules qualified. Neither first comparison passed. Denosumab reduced vertebral fractures in two trials. It’s an antibody, outside the scan for small molecules. [See all tests](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/TRIALS.md)

![Neither small molecule had a positive result on the selected comparison. Each CellGemma rule scored 0 in 1 and the three target rules scored 0 in 2.](docs/more-trials.svg)

**ParticleGAN caught seven of 13 low bone cell readings.** Small random changes to the starting rules caught seven too. These 20 checks used the original split of 79 compounds. [Compare the two searches](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/CONTROLLERS.md)

**How well can the search learn a known answer?** We made a score from its 16 inputs using alternating positive and negative weights. The generated rules got 89.3% of the artificial pairs right. The starting rule got 90.9%. [See the model checks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/CONTROLLERS.md)

![In 20 checks, the first ParticleGAN search caught 7 warnings, the full reading with retention 7, the best starting rule 6 and reverse average 4.](docs/controller-check.svg)

**ParticleGAN caught about five of 13 warnings in 20 checks.** We regrouped the same 79 compounds 12 ways. Keeping the original cell profile in CellGemma caught six. We still need to measure how many cells survived. [See which inputs helped](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/REPEATS.md)

**Which of two drugs showed low cell activity?** With CellGemma we got the order right 67% of the time, up from 46% without it. Generating a new bone cell profile did not clearly help. A simple average of the best starting rules got 69%.

![Correct order with the initial cell profile 70%, all profiles 67%, without a generated profile 63%, replacing the profiles with drug text 49%, without CellGemma 46%.](docs/warning-repeats.svg)

**On the first split, ParticleGAN caught seven of 13 warnings for low cell activity in 20 checks.** The best starting rule caught six and regression caught three. Four of the seven also showed a high marker of bone formation. We’d check both readings together. [See the seven warnings](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/WARNINGS.md)

**We checked 550 compounds against a separate bone study.** Five were on the study’s shortlist. All 18 rankings missed them in their first ten choices. That leaves too few examples to tell which method works better. [What the bone screen could tell us](#formation-library)

**We checked 183 more compounds. None repeated the gene change at both amounts.** The lab agreed on the order just 52% of the time. Two ParticleGAN runs picked the stronger response 51% and 48% of the time. Guessing averages 50%. [Compare the tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#batches) · [Which compounds counted?](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/OUTSIDE.md)

**In the earlier test, we found better matches for 2,633 pairs of medicines.** Restoring missing tests gave a typical pair 18 comparable drug families, up from six. ParticleGAN picked the stronger gene response 54% and 53% of the time. Simple regression got 55%. [Compare the models](https://difflabai.github.io/copd-perturb-gan/comparisons/#matching) · [Compare any pair](https://difflabai.github.io/copd-perturb-gan/comparisons/#compare?study=osteo) · [Which missing results matter?](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#osteo)

**The earlier training set had too few positive examples.** Only two compounds passed the repeat gene test in the first stage of training. Both had growth warnings. [What we could learn](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/MATCHING.md) · [Earlier search](https://difflabai.github.io/copd-perturb-gan/comparisons/#proposals)

**We fixed how the model learns from two groups.** It now learns much of the change as bone cells mature. A simple average still predicted new donors better. We need to measure bone breakdown and formation directly. [Check ParticleGAN 0.19.0](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/LABELS.md) · [What changed with the release defaults?](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/DEFAULTS.md)

**Could more gene results settle the earlier ParticleGAN comparison?** No. Both runs picked nine of the same ten drugs as a simple average. A hit for any shared drug helps both lists equally. Each run could add at most one hit. We required two. We can settle all 28 differences between ten-drug lists with eight tests if we keep earlier misses, or 13 if we recheck single misses. [Four shared tests from the two earlier searches](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=both&disease=osteo) · [Check the possible outcomes](https://difflabai.github.io/copd-perturb-gan/comparisons/plan.html#osteo)

**For 148 of the 168 incomplete results, a better blood estimate alone can’t help.** Every pair we could select missed the gene target or raised a growth warning. [See what’s missing](#missing-tests)

**Can we use a six-hour test to fill a gap?** All three early signals fell short at 24 hours. The early test missed the one later signal. [Compare the same drug levels](#time-check)

**Could more data show that ParticleGAN chose better medicines?** Using measured cells instead of generated ones gave exactly the same ten picks in both runs. Across all 186 medicines, measurements from other cells predicted the gene changes better. [Compare all rankings](research/treatment/what_changes/MODELS.md)

**Only one of three donors met the gene target on azacitidine.** A wider test flagged pitavastatin in all three. The lab level was about 1,000 times one blood estimate. We checked fracture reports and still can’t tell if it helps. [Check the fracture reports](#donor-check)

In the earlier search we used ParticleGAN 0.18.1 to combine four clues about each drug. We used its chemical structure, predictions from our trained models, Google’s CellGemma results and measurements in other cells. ParticleGAN also generated cell profiles for CellGemma. We saved each method’s ten choices before checking them against the lab results.

The earlier test counted a single gene result. A model using one other cell type found five in ten. Each ParticleGAN run found two. [Original scores](research/treatment/repurpose/performance.csv)

Using measured cell profiles in place of the generated ones left the repeat counts unchanged. A training failure required reversing the examples for the second run. We treat it as a sensitivity check. [See the runs](research/treatment/shared_tests/methods.csv)

**What could we settle with one complete result?** Vemurafenib is the last unknown in three comparisons, but the blood studies disagree about the levels to use. We’d need new gene and growth measurements. [Which comparisons?](research/treatment/what_changes/README.md)

**Can we predict what’s missing?** We hid 1,271 lower readings for 183 medicines. In ten picks, ParticleGAN found three positive readings. A simpler method found four. A second study had no bone cells. [See the comparison](research/treatment/levels/README.md)

**An average hid a growth warning for capivasertib.** The lab reported 84% of its control signal across its panel at the higher amount. The cell line we used gave 62%. We’d keep the warning. Six of 26 planned bone experiments have readings at both amounts in these labs. [Check the two amounts](https://difflabai.github.io/copd-perturb-gan/growth-check/#find?disease=osteo&drug=CHEMBL2325741)

**Can other cells fill the gap?** We checked 138 medicines. Other cells missed both drugs that cleared the gene target twice. None supplied the missing lower reading for bortezomib. [Check the evidence](research/treatment/paired_cells/README.md)

[How we combined the models](research/treatment/repurpose/README.md#what-particlegan-did)

### Could one reading save a second test?

**We still have trial comparisons for 7 of 168 medicines missing lab data.** Four women had fractures in a small pioglitazone trial. That result is too uncertain to suggest protection. A larger trial in another population found more fractures with the drug. [Find a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/trials.html#find) · [What the trials tell us](#recovered-trials)

**Did the lab test the same drug?** We set aside the ranitidine readings because we couldn’t verify the drug form. [Check drug identities](#drug-form)

**Can a lower reading fill the gap?** For 41 medicines, the higher reading already missed the gene target. Adding only a lower reading cannot make that pair pass. [See which tests matter](research/treatment/exposure_gaps/README.md#which-level-first)

**We found two levels to test for 3 more medicines.** Another growth test raised concerns about 3 earlier plans. [Which tests are still worth doing?](#growth-data) · [Blood levels](research/treatment/exposure_gaps/README.md) · [Drug binding](research/treatment/media_limits/README.md)

**Did the original results hold up if we required two usable plates?** 121 of 160 medicines still fell short. We could recheck 115 at the original levels and 6 at other measured levels. The remaining 39 need more data. [Check the repeats](research/treatment/exposure_gaps/README.md#repeat-measurements)

**Did the individual plates agree?** At their originally chosen levels, 114 medicines missed the gene target on repeated plates, 45 lacked repeats, one showed a repeatable gene change with a growth warning and one had mixed readings. This time we recalculated the gene change on each plate. [Compare the readings](#individual)

**Can we use the rejected measurements?** We checked 78 samples the lab had flagged. Including them would let us compare three more medicines. None would meet the gene target twice. [Check the evidence](#flags)

### Did other cell tests find a lead?

**The strongest bone marker came with low cell activity.** Gemcitabine raised the marker to 356% of control. Cell activity fell to 75%. We also found that the promising decitabine test used nearly four times the blood estimate. [Review the measurements](research/treatment/cell_checks/README.md)

### What did we find beyond the product lists?

**We’d set linifanib and rabusertib aside.** None of six plates met the gene target for linifanib. One of five did for rabusertib. Of 55 compounds we could check at two levels within the blood estimate, none met the gene target twice. Three of the 55 had too little data before. [See the repeat measurements](research/treatment/wider_plates/README.md)

## Earlier results

**Three earlier results need a second look.** Other blood studies put amoxapine, ibutilide and risperidone below the levels needed for two readings. Their earlier results don’t tell us what happens at lower levels. [Which tests can we compare?](research/treatment/source_check/README.md) · [Earlier blood studies](research/treatment/parent_levels/README.md)

**We could follow three pairs of medicines through a second year.** No group showed a clear advantage for fracture records. Ten more pairs had enough people but too few events to compare. [Follow-up results](https://difflabai.github.io/osteoporosis-perturb-gan/follow.html) · [Exam comparisons](https://difflabai.github.io/osteoporosis-perturb-gan/exams.html) · [Methods and limits](research/treatment/daily_function/README.md)

These earlier analyses used different outcomes and candidate sets. Their results did not determine the order of medicines in the current search.

### In the lab

**ParticleGAN found two leads other lists missed**

**RG-108 and DMOG** raised a bone formation marker in human cells while cell activity stayed above our cutoff. Neither appeared in the five picks from any simpler method.

![RG-108 and DMOG had marker levels of 122% and 121% of control, with cell activity at 84% and 92%. Daminozide and CBHA also passed. C646 missed the marker cutoff.](docs/candidates.svg)

The marker alone cannot tell us how much mineral the cells deposited. Other studies of these two compounds gave [mixed results](research/treatment/feedback/within/FUNCTION.md).

**Do the cells deposit more mineral while staying alive at drug levels people could tolerate?**

[All five picks](research/treatment/feedback/within/README.md) · [Original screen](https://doi.org/10.1038/s41598-018-34511-7) · [How we read the plots](research/treatment/morphology/README.md)

### In people

**Fewer new spinal fractures with minodronate**

In a Japanese trial of 704 postmenopausal women with prior spinal fractures, the estimated two-year risk of a new spinal fracture was **10.4% with minodronate and 24.0% with placebo**.

![An estimated 10.4% of women on minodronate and 24.0% on placebo had a new spinal fracture on imaging within two years.](docs/people.svg)

This trial tested a different drug and measured fractures on spine images. The researchers found no clear difference in fractures at other sites.

**Which treatments also prevent hip fractures and help people stay mobile with tolerable side effects?**

[Trial and safety results](research/treatment/human_use/README.md) · [Original trial](https://doi.org/10.1007/s00198-008-0816-7) · [Eight placebo comparisons](research/treatment/trial_effects/TRIALS.md)

## Research approach

**Use fewer fractures as the benchmark.** In a [Japanese trial of daily minodronate](research/treatment/human_use/README.md) in women with prior vertebral fractures, new vertebral fractures on imaging occurred in 10.4% versus 24.0% on placebo over two years. In [men with osteoporosis](research/treatment/trial_effects/README.md), a different trial of zoledronic acid found 1.6% versus 4.9%. These trials do not compare the drugs with one another or establish hip protection.

[All eight placebo comparisons and harms](research/treatment/trial_effects/TRIALS.md) · [Fractures across drugs](research/treatment/fractures/share.md) · [Bone biopsy results](research/treatment/biopsy/DENOSUMAB.md)

Look for less erosion while monitoring bone formation, cell survival and harms. [Human denosumab data](research/treatment/biopsy/DENOSUMAB.md) show why both sides of turnover matter. A marker of breakdown and a marker of formation fell together in all 24 treated women. For an experimental lead, [TUG-891](research/treatment/ffar4/model/README.md), a large decrease in erosion coincided with a low viability signal in another assay. [Apremilast](research/treatment/pde4/EXPOSURE.md) poses a separate question about the concentration reaching bone.

[ParticleGAN, Google CellGemma and the trained networks](research/treatment/mechanisms/README.md) supplied inputs to [16 learned preferences](research/treatment/feedback/README.md). A reduction in warnings from adding generated profiles reversed on [41 more bone compounds](research/treatment/feedback/extension/README.md). In the [marrow study](research/treatment/pde4/README.md), total cells fell more than the osteoclast marker count at the closest apremilast concentration to the free plasma estimate. Keep total cell counts, metabolic activity and function beside the marker. See also [estradiol in human biopsies](research/treatment/biopsy/ESTRADIOL.md).

[Learning from the same screen](research/treatment/feedback/within/README.md) led one controller to four hits missed by regression in five slots. Two simpler pairings tied the best ten-slot result. [RG-108 and DMOG](research/treatment/feedback/within/FUNCTION.md) have mixed evidence on mineral formation and bone strength.

[CellGemma and the trained networks](research/treatment/transfer/README.md) ranked odanacatib first in one comparison despite evidence of excess stroke. Every trial in that panel passed its specified efficacy threshold. There was no way to demonstrate an advantage over random selection.

**How the earlier screen worked.** The [catalogue](results/catalog_screen/REPORT.md) scored 2,265 structures against two osteoclast profiles. The [original confirmation](protocols/catalog_screen.md) used a restricted subset of US-listed drugs. The [current search](research/PROTOCOL.md) starts from the needed function and includes medicines used elsewhere, experimental agents and other interventions.

## Candidate leaderboard

**Earlier screens.** These are the original model rankings. [Current follow-up decisions](research/treatment/README.md) use the later measurements.

The table shows the first three candidates in the longer confirmation, ordered by worst rank across the four settings, then mean rank and ID. Each rank compares the same 12 drugs. The advance rule also required a positive margin and at least six wins over untreated in eight draws in every setting. [All 12 confirmations](results/catalog_screen/confirmation_ranking.csv) · [All 2,265 first-pass ranks](results/catalog_screen/ranking.csv)

| Confirmation order | Candidate | What determines the next decision |
| --- | --- | --- |
| 1 | Technetium Tc-99m medronate | Ranked first in three settings and sixth in one. It is a diagnostic bone-imaging agent. Its registry representation includes disconnected fragments. The missed top-three criterion keeps it out of the assay shortlist. |
| 2 | Sodium gluconate | Worst rank 7 and as few as two wins over untreated. Its injectable and irrigation listings require formulation-specific interpretation. |
| 3 | Carboplatin | Worst rank 7 and as few as three wins over untreated. The structure representation and cell toxicity complicate the interpretation of an RNA shift. |

### Clinical references and other candidate classes

- **Available drug — zoledronic acid.** In HORIZON, three-year hip fracture incidence in postmenopausal women with osteoporosis was 1.4% with zoledronic acid and 2.5% with placebo. Use an antiresorptive with human evidence as a positive reference. Losartan and telmisartan remain a repurposing comparison, with unknown free bone exposure, inconsistent RNA rankings and observational human evidence for telmisartan. [HORIZON](https://pubmed.ncbi.nlm.nih.gov/17476007/) · [Repurposing evidence and harms](STATUS.md#drug-selection)
- **Custom peptide reference — OGP(10–14).** The synthetic active fragment of osteogenic growth peptide has been studied in primary human osteoblast cultures. Use the published material as the parent comparator for a formation assay. Measure mineralized matrix, viability, stability and exposure before prioritizing an analogue. Fracture benefit and tolerable human bone exposure are open questions. [Human osteoblast study](https://pubmed.ncbi.nlm.nih.gov/16795077/)
- **Supplement — calcium plus vitamin D3.** A randomized trial in elderly women found fewer hip fractures with the combination. VITAL found no reduction in total fractures with vitamin D3 alone in adults recruited without selection for deficiency, osteoporosis or low bone mass. Track baseline status, calcium intake, formulation and harms when choosing a population for a follow-up. [Combination trial](https://doi.org/10.1056/NEJM199212033272305) · [VITAL fracture study](https://pubmed.ncbi.nlm.nih.gov/35939577/)

## Benchmark leaderboard

A hit is a drug meeting the frozen full-response criteria across both profiles and both signatures. The table counts six slots in each arm. Eight stochastic draws per profile measure variation in the model output. Biological response to treatment remains unmeasured. [Compound decisions](results/catalog_screen/confirmation_ranking.csv)

<!-- begin scored round -->

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Catalogue leaders | 0 / 6 | 0 |
| Score-independent controls | 0 / 6 | 0 |

<!-- end scored round -->

The six leaders averaged rank 4.96 of 12, versus 8.04 for the six controls. The original first-gene readout missed the required correlation of 0.50 with full responses in all four calibration settings. Even restoring the original prompts gave correlations of only 0.17–0.40. Keep the empty shortlist and use the confirmation data as development evidence for the next ranking rule. [Group comparison](results/catalog_screen/confirmation_groups.csv) · [Calibration by setting](results/catalog_screen/pilot_calibration.csv)

<!-- begin follow-ups -->

### Bone formation warnings using CellGemma representations

ALP per DNA at most 70% of control. A hit is a warning. Retrospective family-held ranking. Drug-only text, measured and generated states use the same pool. Previous assay outcomes are known. [Source](research/treatment/cell_state/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-cell-state/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Measured difference | 2 / 5 | 0 |
| Separate fit difference | 2 / 5 | 0 |
| Reference input | 1 / 5 | 0 |
| Measured case input | 1 / 5 | 0 |
| Structure and measured case input | 1 / 5 | 0 |
| Training mean | 0 / 5 | 1 |
| Three chemical neighbors | 0 / 5 | 0 |
| Chemical kernel | 0 / 5 | 0 |
| Drug text | 0 / 5 | 0 |
| Model before cell input | 0 / 5 | 0 |
| Joint fit difference | 0 / 5 | 0 |
| Structure and drug text | 0 / 5 | 0 |
| Structure and model before cell input | 0 / 5 | 0 |
| Structure and reference input | 0 / 5 | 0 |
| Structure and measured difference | 0 / 5 | 0 |
| Structure and joint fit difference | 0 / 5 | 0 |
| Structure and separate fit difference | 0 / 5 | 0 |

### Osteoporosis · retrieval of clinical development targets

Direct clinical precedence at Phase 2 or later, including preapproval and approval. Retrospective target prioritization on Open Targets 26.09. No qualifying record counts as a retrieval miss. A hit cannot establish therapeutic benefit. [Source](research/treatment/human_targets/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-clinical-targets/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Human genetics | 4 / 20 | 0 |
| Separate ParticleGAN and genetics | 4 / 20 | 0 |
| Measured change and genetics | 4 / 20 | 0 |
| Separate ParticleGAN | 2 / 20 | 0 |
| Joint ParticleGAN | 2 / 20 | 0 |
| Measured change | 2 / 20 | 0 |
| Empirical reconstruction | 2 / 20 | 0 |
| Number of drugs and genetics | 2 / 20 | 0 |
| Number of drugs | 1 / 20 | 0 |
| Reference expression | 0 / 20 | 0 |
| CellGemma residual | 0 / 20 | 0 |
| Separate ParticleGAN and CellGemma | 0 / 20 | 0 |

### Osteoporosis · predict drug RNA across chemical families

Measured 24 h RNA opposition in THP1 at 10 µM above 0.070819 (full precision in forecast.csv). Retrospective transfer to 109 reserved compounds after fitting to 410. One slot per compound. No evidence of functional benefit from RNA alone. [Source](research/treatment/mechanisms/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-family-transfer/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 3 / 10 | 0 |
| Assay networks | 3 / 10 | 0 |
| Character counts | 2 / 10 | 0 |
| ChemBERTa | 2 / 10 | 0 |
| Combined chemistry | 2 / 10 | 0 |
| Linked with prefix | 2 / 10 | 0 |
| CellGemma with ParticleGAN | 2 / 10 | 0 |
| Training mean | 1 / 10 | 0 |
| Three neighbors | 1 / 10 | 0 |
| CellGemma prefix | 1 / 10 | 0 |
| Linked with measured state | 1 / 10 | 0 |
| Linked with ParticleGAN | 1 / 10 | 0 |

### FFAR4 calcium response

FFAR4 EC50 at or below 300 nM. Source intervals restored after scoring. No FFAR1 selectivity test. Retrospective export of ordered choices committed at ae27b99 before scoring. [Source](research/treatment/ffar4/ligands/README.md) · [Registered lists](research/rounds/2026-12-12-ffar4-calcium/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Chemical kernel ridge | 4 / 5 | 1 |
| Three neighbors | 3 / 5 | 1 |
| TUG-891 similarity | 2 / 5 | 2 |

### Osteoclast erosion at 10 µM

At least 20% lower median eroded area than vehicle across the complete reading range. One pick among four agonists. Price et al. 2025, Figure 5E. Retrospective calibration on known published directions. The imaging comparator uses the same study. This endpoint cannot establish cell survival, protection against fracture or safety. [Source](research/treatment/ffar4/model/ALLOCATION.md) · [Registered lists](research/rounds/2026-12-12-ffar4-erosion/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Component full RNA | 1 / 1 | 0 |
| Conditional ParticleGAN | 1 / 1 | 0 |
| Conditional full RNA | 1 / 1 | 0 |
| Direct full RNA | 1 / 1 | 0 |
| Erosion regression | 1 / 1 | 0 |
| Measured nuclear signal | 1 / 1 | 0 |
| Observed RNA | 1 / 1 | 0 |
| Observed components | 1 / 1 | 0 |
| Separate ParticleGAN | 1 / 1 | 0 |
| Separate full RNA | 1 / 1 | 0 |
| Target abundance | 1 / 1 | 0 |
| Tied scores | 1 / 1 | 0 |

### FFAR4 dynamic mass response

FFAR4 EC50 at or below 300 nM and FFAR1 EC50 at least 3,000 nM. Uninformative limits remain unresolved. This tests receptor activity. Retrospective export of ordered choices committed at ae27b99 before scoring. [Source](research/treatment/ffar4/ligands/README.md) · [Registered lists](research/rounds/2026-12-12-ffar4-mass/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| TUG-891 similarity | 0 / 5 | 1 |
| Three neighbors | 0 / 5 | 0 |
| Chemical kernel ridge | 0 / 5 | 1 |

### FFAR4 inositol phosphate response

FFAR4 EC50 at or below 300 nM and FFAR1 EC50 at least 3,000 nM. Uninformative limits remain unresolved. This tests receptor activity. Retrospective export of ordered choices committed at ae27b99 before scoring. [Source](research/treatment/ffar4/ligands/README.md) · [Registered lists](research/rounds/2026-12-12-ffar4-phosphate/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| TUG-891 similarity | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Chemical kernel ridge | 0 / 5 | 0 |

### GPR35 activity in a newer chemical series

Agonist EC50 at or below 1 µM. Full held panel. Receptor activation alone cannot establish reduced erosion. Retrospective export of ordered choices committed at 28a62ef before scoring. [Source](research/treatment/gpr35/README.md) · [Registered lists](research/rounds/2026-12-12-gpr35-dose/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Nearest positive | 5 / 5 | 0 |
| Chemical kernel ridge | 5 / 5 | 0 |
| Acidity | 2 / 5 | 0 |

### GPR35 activity in a different library

Response at least 50% of maximum. Full held panel. Receptor activation alone cannot establish reduced erosion. Retrospective export of ordered choices committed at 28a62ef before scoring. [Source](research/treatment/gpr35/README.md) · [Registered lists](research/rounds/2026-12-12-gpr35-library/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Nearest positive | 0 / 10 | 0 |
| Chemical kernel ridge | 0 / 10 | 0 |
| Acidity | 0 / 10 | 0 |

### Bone formation warnings using independent RNA profiles

ALP per DNA at most 70% of control. A hit is a warning. Retrospective comparison using 24-hour LINCS profiles. Complete chemical families are held out for prediction. The original endpoint measurements are known. [Source](research/treatment/lincs/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-lincs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Training mean | 0 / 5 | 1 |
| Three chemical neighbors | 0 / 5 | 0 |
| Three RNA neighbors | 0 / 5 | 0 |
| Chemical kernel | 0 / 5 | 0 |
| RNA kernel | 0 / 5 | 0 |
| Chemistry plus RNA | 0 / 5 | 0 |
| Cell line count and agreement | 0 / 5 | 0 |
| Mixture with measured contrast | 0 / 5 | 0 |
| Mixture with ParticleGAN | 0 / 5 | 0 |
| Mixture with separate fits | 0 / 5 | 0 |

### Bone formation warnings from an independent screen

Day 14 ALP per DNA at most 70% of control. A hit is a warning. External transfer with choices stored before measuring supplementary bars. Selected article examples were known. Low ALP may reflect toxicity. No therapeutic effect is inferred. [Source](research/treatment/morphology/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-morphology/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Training mean | 0 / 5 | 0 |
| Three chemical neighbors | 0 / 5 | 0 |
| Three image neighbors | 0 / 5 | 0 |
| Chemical kernel | 0 / 5 | 0 |
| Image kernel | 0 / 5 | 0 |
| Equal kernel mixture | 0 / 5 | 0 |
| Image response length | 0 / 5 | 1 |

### TRAP-positive cells adjusted for total human marrow cells

At least 20% lower ratio of group means, retaining at least 80% of total cells across the reading interval. Retrospective. Two of five conditions, three concentrations of one drug. Published directions known. No erosion, survival or fracture endpoint. [Source](research/treatment/pde4/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-pde4/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Panel conditional | 0 / 2 | 0 |
| Panel measured difference | 0 / 2 | 0 |
| Panel projected difference | 0 / 2 | 0 |
| Panel separate | 0 / 2 | 0 |
| Whole measured difference | 0 / 2 | 0 |
| Whole projected difference | 0 / 2 | 0 |
| Whole separate 3000 | 0 / 2 | 0 |
| Whole conditional 3000 | 0 / 2 | 0 |
| Whole conditional 750 | 0 / 2 | 0 |
| Whole conditional 1500 | 0 / 2 | 0 |
| Whole separate 750 | 0 / 2 | 0 |
| Whole separate 1500 | 0 / 2 | 0 |
| Resorption markers | 0 / 2 | 0 |
| ACP5 only | 0 / 2 | 0 |
| Lower concentration | 0 / 2 | 0 |
| Higher concentration | 0 / 2 | 0 |
| Constant score | 0 / 2 | 0 |

### Osteoporosis · RNA rules applied to a cell experiment

ALP per DNA at least equal to control and both MTS values at least 80% of control. Retrospective with known assay results. Five distinct parents among 47 eligible compounds in 40 families. No functional retraining of the RNA rules. Prior rules use additional information. [Source](research/treatment/mechanisms/FUNCTION.md) · [Registered lists](research/rounds/2026-12-12-phenotype/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 3 / 5 | 0 |
| Supervised ridge | 3 / 5 | 0 |
| Elite mean (seed 251) | 3 / 5 | 0 |
| Supervised ridge (seed 251) | 3 / 5 | 0 |
| Three neighbors | 2 / 5 | 0 |
| Initial draw | 2 / 5 | 0 |
| Elite mean | 2 / 5 | 0 |
| ParticleGAN 20 at 1200 (seed 251) | 2 / 5 | 0 |
| Initial draw (seed 251) | 2 / 5 | 0 |
| Fresh uniform (seed 251) | 2 / 5 | 0 |
| Controller settings (seed 251) | 2 / 5 | 0 |
| Restore variation (seed 251) | 2 / 5 | 0 |
| Development winner (seed 251) | 2 / 5 | 0 |
| Prior linked fit | 2 / 5 | 0 |
| Prior measured fit | 2 / 5 | 0 |
| Prior reference state | 2 / 5 | 0 |
| Linked with ParticleGAN | 1 / 5 | 0 |
| Combined chemistry | 1 / 5 | 0 |
| Linked with measured state | 1 / 5 | 0 |
| ParticleGAN 20 at 1200 | 1 / 5 | 0 |
| Gaussian | 1 / 5 | 0 |
| Controller settings | 1 / 5 | 0 |
| Restore variation | 1 / 5 | 0 |
| Prior chemical fit | 1 / 5 | 0 |
| Fresh uniform | 0 / 5 | 0 |
| Development winner | 0 / 5 | 0 |
| Gaussian (seed 251) | 0 / 5 | 0 |

### Osteoporosis · placebo comparisons by mapped target

Favorable active versus placebo contrast on a specified primary measure with nominal two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective. ClinicalTrials.gov protocol snapshot processed 11 December 2026. One study per parent. A pass on one measure does not establish an overall benefit or tolerable safety. [Source](research/treatment/trial_effects/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-placebo/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Separate ParticleGAN | 5 / 5 | 0 |
| Joint ParticleGAN | 5 / 5 | 0 |
| Measured change | 5 / 5 | 0 |
| Empirical reconstruction | 5 / 5 | 0 |
| Reference abundance | 5 / 5 | 0 |
| Number of drugs | 5 / 5 | 0 |
| Other indications | 5 / 5 | 0 |
| Study enrollment | 5 / 5 | 0 |

### Osteoporosis · placebo comparisons by small molecule

Favorable active versus placebo contrast on a specified primary measure with nominal two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective. ClinicalTrials.gov protocol snapshot processed 11 December 2026. One study per parent. A pass on one measure does not establish an overall benefit or tolerable safety. [Source](research/treatment/trial_effects/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-placebo-molecules/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Separate ParticleGAN | 2 / 2 | 0 |
| Joint ParticleGAN | 2 / 2 | 0 |
| Measured change | 2 / 2 | 0 |
| Empirical reconstruction | 2 / 2 | 0 |
| Reference abundance | 2 / 2 | 0 |
| Number of drugs | 2 / 2 | 0 |
| Other indications | 2 / 2 | 0 |
| Study enrollment | 2 / 2 | 0 |
| Separate ParticleGAN with CellGemma | 2 / 2 | 0 |
| Joint ParticleGAN with CellGemma | 2 / 2 | 0 |
| Measured state with CellGemma | 2 / 2 | 0 |

### Osteoporosis · transfer from two reference interventions

Favorable primary contrast with placebo on a fixed endpoint with two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective transfer using representations of compounds and disease states. Same trials as the small molecule comparison. No credit for approval, trial phase or target annotation. [Source](research/treatment/transfer/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-pretrained/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN with CellGemma, ChemBERTa and tau network | 2 / 2 | 0 |
| Measured state with the same networks | 2 / 2 | 0 |
| Joint ParticleGAN with the same networks | 2 / 2 | 0 |
| Reference state with the same networks | 2 / 2 | 0 |
| Before cell profile with the same networks | 2 / 2 | 0 |
| ChemBERTa and tau network | 2 / 2 | 0 |
| Separate state with ChemBERTa only | 2 / 2 | 0 |
| Separate state with tau network only | 2 / 2 | 0 |
| Morgan similarity | 2 / 2 | 0 |
| Same target and action | 2 / 2 | 0 |
| Shared mechanism target | 2 / 2 | 0 |
| ChemBERTa | 2 / 2 | 0 |
| Tau and viability network | 2 / 2 | 0 |
| CellGemma on separate ParticleGAN | 2 / 2 | 0 |
| CellGemma on joint ParticleGAN | 2 / 2 | 0 |
| CellGemma on measured state | 2 / 2 | 0 |
| CellGemma on reference state | 2 / 2 | 0 |
| CellGemma before cell profile | 2 / 2 | 0 |
| Separate ParticleGAN with CellGemma | 2 / 2 | 0 |
| Measured state with CellGemma | 2 / 2 | 0 |
| Separate ParticleGAN | 2 / 2 | 0 |
| Measured change | 2 / 2 | 0 |
| Other indications | 2 / 2 | 0 |
| Study enrollment | 2 / 2 | 0 |

### Osteoporosis · retrieval of human genetic support

Direct disease GWAS evidence with Locus-to-Gene score at least 0.5. Retrospective target prioritization on Open Targets 26.09. No qualifying record counts as a retrieval miss. A hit cannot establish therapeutic benefit. [Source](research/treatment/human_targets/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-12-risk-genes/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma residual | 2 / 20 | 0 |
| Separate ParticleGAN | 1 / 20 | 0 |
| Joint ParticleGAN | 1 / 20 | 0 |
| Measured change | 1 / 20 | 0 |
| Empirical reconstruction | 1 / 20 | 0 |
| Separate ParticleGAN and CellGemma | 1 / 20 | 0 |
| Reference expression | 0 / 20 | 0 |
| Number of drugs | 0 / 20 | 0 |

### Osteoporosis · ParticleGAN decision weights

Same RNA outcome as the family test. Opposition above 0.070819 at 24 h in THP1 at 10 µM. Full precision in forecast.csv. Retrospective. One fixed set of 16 preferences per rule. Ten slots among 109 reserved drugs. Identical family holdout to the RNA test, no independent replication. [Source](research/treatment/mechanisms/SEARCH.md) · [Registered lists](research/rounds/2026-12-12-search/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fresh uniform | 4 / 10 | 0 |
| Development winner | 4 / 10 | 0 |
| Fingerprint | 3 / 10 | 0 |
| Gaussian | 3 / 10 | 0 |
| ParticleGAN 20 at 1200 (seed 251) | 3 / 10 | 0 |
| Measured state substitution (seed 251) | 3 / 10 | 0 |
| Combined chemistry | 2 / 10 | 0 |
| Initial draw | 2 / 10 | 0 |
| ParticleGAN 20 at 1200 | 2 / 10 | 0 |
| ParticleGAN 24 at 3000 | 2 / 10 | 0 |
| Controller settings | 2 / 10 | 0 |
| Restore variation | 2 / 10 | 0 |
| Initial draw (seed 251) | 2 / 10 | 0 |
| ParticleGAN 20 at 3000 (seed 251) | 2 / 10 | 0 |
| ParticleGAN 24 at 750 (seed 251) | 2 / 10 | 0 |
| ParticleGAN 24 at 1200 (seed 251) | 2 / 10 | 0 |
| ParticleGAN 24 at 3000 (seed 251) | 2 / 10 | 0 |
| Fresh uniform (seed 251) | 2 / 10 | 0 |
| Controller settings (seed 251) | 2 / 10 | 0 |
| Development winner (seed 251) | 2 / 10 | 0 |
| Linked with ParticleGAN | 1 / 10 | 0 |
| Linked with measured state | 1 / 10 | 0 |
| Three neighbors | 1 / 10 | 0 |
| ParticleGAN 20 at 750 | 1 / 10 | 0 |
| ParticleGAN 20 at 3000 | 1 / 10 | 0 |
| ParticleGAN 24 at 750 | 1 / 10 | 0 |
| ParticleGAN 24 at 1200 | 1 / 10 | 0 |
| Elite mean | 1 / 10 | 0 |
| State removed | 1 / 10 | 0 |
| Measured state substitution | 1 / 10 | 0 |
| ParticleGAN 20 at 750 (seed 251) | 1 / 10 | 0 |
| Gaussian (seed 251) | 1 / 10 | 0 |
| Elite mean (seed 251) | 1 / 10 | 0 |
| Restore variation (seed 251) | 1 / 10 | 0 |
| State removed (seed 251) | 1 / 10 | 0 |
| Supervised ridge | 0 / 10 | 0 |
| Supervised ridge (seed 251) | 0 / 10 | 0 |

### Osteoporosis · Five more measurements

Day 14 ALP/DNA at least control and MTS at least 80% at both times. Exploratory after seeing the five-slot results. Add a second list to the first five regression choices. Skip duplicates and fill to ten from the regression list. Same historical outcomes. [Source](research/treatment/feedback/within/COVERAGE.md) · [Registered lists](research/rounds/2026-12-13-coverage/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Ridge + Half initial families, Supervised ridge | 8 / 10 | 0 |
| Ridge + Game settings within assay | 8 / 10 | 0 |
| Ridge + Game settings within assay / no_state | 8 / 10 | 0 |
| Ridge + Half initial families, Elite mean (251) | 8 / 10 | 0 |
| Ridge + Other assays, ParticleGAN controller settings (251) | 7 / 10 | 0 |
| Supervised ridge | 6 / 10 | 0 |
| Initial measurement | 6 / 10 | 0 |
| Ridge + Initial measurement | 6 / 10 | 0 |
| Ridge + Other assays, ParticleGAN controller settings | 6 / 10 | 0 |
| Ridge + Gaussian | 6 / 10 | 0 |
| Ridge + Half initial families, Elite mean | 6 / 10 | 0 |
| Ridge + ParticleGAN within assay / no_state | 6 / 10 | 0 |
| Ridge + Game settings within assay / no_early | 6 / 10 | 0 |
| Ridge + Elite mean (251) | 6 / 10 | 0 |
| Ridge + Fresh uniform (251) | 6 / 10 | 0 |
| Ridge + Gaussian (251) | 6 / 10 | 0 |
| Ridge + ParticleGAN within assay (251) | 6 / 10 | 0 |
| Ridge + ParticleGAN within assay (251) / no_state | 6 / 10 | 0 |
| Ridge + ParticleGAN within assay (251) / no_early | 6 / 10 | 0 |
| Ridge + Elite mean | 5 / 10 | 0 |
| Ridge + Initial draws | 5 / 10 | 0 |
| Ridge + Fresh uniform | 5 / 10 | 0 |
| Ridge + ParticleGAN within assay | 5 / 10 | 0 |
| Ridge + ParticleGAN within assay / no_early | 5 / 10 | 0 |
| Ridge + Initial draws (251) | 5 / 10 | 0 |
| Ridge + Game settings within assay (251) | 5 / 10 | 0 |
| Ridge + Game settings within assay (251) / no_state | 5 / 10 | 0 |
| Ridge + Game settings within assay (251) / no_early | 5 / 10 | 0 |
| Ridge + Fixed linked | 4 / 10 | 0 |

### Osteoporosis · Follow-up after an initial assay

Day 14 ALP/DNA at least control and MTS at least 80% at both times. Retrospective. Five of 38 parents in 34 families. Fit on two other assays without overlapping families. Known historical results. Numerical failures omitted and recorded. [Source](research/treatment/feedback/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-13-feedback/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fresh uniform | 5 / 5 | 0 |
| Gaussian | 5 / 5 | 0 |
| Gaussian (251) | 5 / 5 | 0 |
| Initial draws (251) | 4 / 5 | 0 |
| ParticleGAN controller settings (251) | 4 / 5 | 0 |
| Refit without generated profiles (251) | 4 / 5 | 0 |
| Fresh uniform (251) | 3 / 5 | 0 |
| Initial measurement | 2 / 5 | 0 |
| Fixed linked | 2 / 5 | 0 |
| RNA preferences | 2 / 5 | 0 |
| Initial draws | 2 / 5 | 0 |
| Supervised ridge | 2 / 5 | 0 |
| ParticleGAN controller settings | 2 / 5 | 0 |
| RNA preferences (251) | 2 / 5 | 0 |
| Elite mean (251) | 2 / 5 | 0 |
| Supervised ridge (251) | 2 / 5 | 0 |
| Refit without initial measurement (251) | 2 / 5 | 0 |
| Refit without initial measurement | 1 / 5 | 0 |
| Elite mean | 0 / 5 | 0 |
| Refit without generated profiles | 0 / 5 | 0 |

### Osteoporosis · Does regression need the neural forecasts?

Day 14 ALP/DNA at least control and MTS at least 80% at both times. Historical diagnostic. Refit ridge on the same families after removing forecast groups. Ten slots, including a pair of rankings trained on full and smaller development sets. [Source](research/treatment/feedback/within/INPUTS.md) · [Registered lists](research/rounds/2026-12-13-inputs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Smaller ridge / all forecasts | 8 / 10 | 0 |
| Paired ridge / all forecasts | 8 / 10 | 0 |
| Smaller ridge / no generated profiles | 8 / 10 | 0 |
| Smaller ridge / no CellGemma | 8 / 10 | 0 |
| Paired ridge / no generated profiles | 7 / 10 | 0 |
| Paired ridge / no CellGemma | 7 / 10 | 0 |
| Initial measurement | 6 / 10 | 0 |
| Ridge / all forecasts | 6 / 10 | 0 |
| Ridge / no generated profiles | 6 / 10 | 0 |
| Ridge / no CellGemma | 5 / 10 | 0 |
| Ridge / no neural forecasts | 5 / 10 | 0 |
| Smaller ridge / no neural forecasts | 5 / 10 | 0 |
| Paired ridge / no neural forecasts | 5 / 10 | 0 |

### Osteoporosis · Learn from the same assay

Day 14 ALP/DNA at least control and MTS at least 80% at both times. Historical outcomes known. Choose five from 38 held parents in 34 families. Fit on 29, select on 12 from the same assay. Failed fits recorded separately. [Source](research/treatment/feedback/within/DESIGN.md) · [Registered lists](research/rounds/2026-12-13-within/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Half initial families, Elite mean (251) | 5 / 5 | 0 |
| Supervised ridge | 4 / 5 | 0 |
| Half initial families, Supervised ridge | 4 / 5 | 0 |
| Game settings within assay | 4 / 5 | 0 |
| Game settings within assay / no_state | 4 / 5 | 0 |
| Other assays, ParticleGAN controller settings | 3 / 5 | 0 |
| Half initial families, Elite mean | 3 / 5 | 0 |
| Other assays, ParticleGAN controller settings (251) | 3 / 5 | 0 |
| Elite mean (251) | 3 / 5 | 0 |
| Fresh uniform (251) | 3 / 5 | 0 |
| Gaussian (251) | 3 / 5 | 0 |
| ParticleGAN within assay (251) | 3 / 5 | 0 |
| ParticleGAN within assay (251) / no_state | 3 / 5 | 0 |
| ParticleGAN within assay (251) / no_early | 3 / 5 | 0 |
| Initial measurement | 2 / 5 | 0 |
| Initial draws | 2 / 5 | 0 |
| Fresh uniform | 2 / 5 | 0 |
| Gaussian | 2 / 5 | 0 |
| ParticleGAN within assay / no_state | 2 / 5 | 0 |
| ParticleGAN within assay / no_early | 2 / 5 | 0 |
| Game settings within assay / no_early | 2 / 5 | 0 |
| Initial draws (251) | 2 / 5 | 0 |
| Game settings within assay (251) | 2 / 5 | 0 |
| Game settings within assay (251) / no_state | 2 / 5 | 0 |
| Game settings within assay (251) / no_early | 2 / 5 | 0 |
| Fixed linked | 1 / 5 | 0 |
| Elite mean | 1 / 5 | 0 |
| ParticleGAN within assay | 1 / 5 | 0 |

### Osteoporosis · predicting a missing concentration

Measured 24-hour RNA opposition in THP1 above 0.076346 at the available lower level nearest 1 µM. Full precision in the freeze. Retrospective masking of 183 listed drugs. Every method sees the same 10 µM reading and chooses ten drugs to measure. These are single laboratory readings. [Source](research/treatment/levels/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-15-levels/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 5 / 10 | 0 |
| Assay networks | 5 / 10 | 0 |
| Dose trend | 4 / 10 | 0 |
| ChemBERTa | 4 / 10 | 0 |
| CellGemma drug | 4 / 10 | 0 |
| CellGemma generated | 4 / 10 | 0 |
| Combined neighbors | 4 / 10 | 0 |
| Best component | 4 / 10 | 0 |
| Ridge stack | 4 / 10 | 0 |
| Stack without generated cells | 4 / 10 | 0 |
| Best initial | 4 / 10 | 0 |
| Random search | 4 / 10 | 0 |
| Gaussian search | 4 / 10 | 0 |
| ParticleGAN 300 | 4 / 10 | 0 |
| Example mean repeat | 4 / 10 | 0 |
| Gaussian search repeat | 4 / 10 | 0 |
| Reordered 251 step 750 | 4 / 10 | 0 |
| Reordered 251 step 1200 | 4 / 10 | 0 |
| Copy 10 µM | 3 / 10 | 0 |
| Change in other cells | 3 / 10 | 0 |
| Trees | 3 / 10 | 0 |
| CellGemma measured | 3 / 10 | 0 |
| Example mean | 3 / 10 | 0 |
| ParticleGAN 750 | 3 / 10 | 0 |
| ParticleGAN | 3 / 10 | 0 |
| Best initial repeat | 3 / 10 | 0 |
| Random search repeat | 3 / 10 | 0 |
| Other cells | 2 / 10 | 0 |
| PC3 | 2 / 10 | 0 |
| Regression | 2 / 10 | 0 |
| ParticleGAN repeat 300 | 2 / 10 | 0 |
| Reordered 251 step 300 | 2 / 10 | 0 |
| Mean | 1 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |

### Osteoporosis · finding listed medicines

Measured RNA opposition above 0.076346 at 24 hours in THP1 at 10 µM. Full precision in freeze.json. Retrospective ranking of 186 listed drugs. All listed families excluded from fitting. Each method chooses ten. An RNA change alone cannot establish benefit. [Source](research/treatment/repurpose/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-15-products/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| PC3 transfer | 5 / 10 | 0 |
| Joint transfer | 4 / 10 | 0 |
| Regression | 4 / 10 | 0 |
| Regression without ParticleGAN | 4 / 10 | 0 |
| Gaussian search | 4 / 10 | 0 |
| Random search repeat | 4 / 10 | 0 |
| CellGemma drug | 3 / 10 | 0 |
| Full measured | 3 / 10 | 0 |
| Random search | 3 / 10 | 0 |
| Gaussian search repeat | 3 / 10 | 0 |
| Fingerprint | 2 / 10 | 0 |
| PC3 | 2 / 10 | 0 |
| MCF7 | 2 / 10 | 0 |
| MCF7 transfer | 2 / 10 | 0 |
| Full generated | 2 / 10 | 0 |
| Other cells | 2 / 10 | 0 |
| Example mean | 2 / 10 | 0 |
| ParticleGAN 750 | 2 / 10 | 0 |
| ParticleGAN | 2 / 10 | 0 |
| Example mean repeat | 2 / 10 | 0 |
| ParticleGAN 300 repeat | 2 / 10 | 0 |
| ParticleGAN 750 repeat | 2 / 10 | 0 |
| ParticleGAN repeat | 2 / 10 | 0 |
| Measured substitute | 2 / 10 | 0 |
| Measured substitute repeat | 2 / 10 | 0 |
| Three neighbors | 1 / 10 | 0 |
| ChemBERTa | 1 / 10 | 0 |
| CellGemma measured | 1 / 10 | 0 |
| CellGemma generated | 1 / 10 | 0 |
| Linked measured | 1 / 10 | 0 |
| Linked generated | 1 / 10 | 0 |
| ParticleGAN 300 | 1 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |

### Can a flagged bone sample predict a passing plate?

A hit means the gene score on other plates passed the target for one concentration. It cannot establish benefit in people. Each method chose ten of 73 medicines within the estimated blood range. We held out chemical families. Reordered runs and precision checks are diagnostics. [Source](research/treatment/flagged_samples/PLAN.md) · [Registered lists](research/rounds/2026-12-16-flag-bone/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Mean | 0 / 10 | 0 |
| Technical | 0 / 10 | 0 |
| Flagged | 0 / 10 | 0 |
| Solvent | 0 / 10 | 0 |
| Linear | 0 / 10 | 0 |
| Ridge | 0 / 10 | 0 |
| Trees | 0 / 10 | 0 |
| RNA | 0 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assays | 0 / 10 | 0 |
| Drug context | 0 / 10 | 0 |
| CellGemma | 0 / 10 | 0 |
| Generated linear | 0 / 10 | 0 |
| Generated context | 0 / 10 | 0 |
| All kernels | 0 / 10 | 0 |
| Best component | 0 / 10 | 0 |
| Uniform | 0 / 10 | 0 |
| Stack without generated | 0 / 10 | 0 |
| Stack | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian 300 | 0 / 10 | 0 |
| Gaussian 750 | 0 / 10 | 0 |
| Gaussian | 0 / 10 | 0 |
| Initial | 0 / 10 | 0 |
| Precision check 300 | 0 / 10 | 0 |
| Precision check 750 | 0 / 10 | 0 |
| Precision check | 0 / 10 | 0 |
| Random 300 | 0 / 10 | 0 |
| Random 750 | 0 / 10 | 0 |
| Random | 0 / 10 | 0 |
| Reordered 300 | 0 / 10 | 0 |
| Reordered 750 | 0 / 10 | 0 |
| Reordered | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Gaussian repeat 300 | 0 / 10 | 0 |
| Gaussian repeat 750 | 0 / 10 | 0 |
| Gaussian repeat | 0 / 10 | 0 |
| Initial repeat | 0 / 10 | 0 |
| ParticleGAN repeat 300 | 0 / 10 | 0 |
| Precision check repeat 300 | 0 / 10 | 0 |
| Precision check repeat 750 | 0 / 10 | 0 |
| Precision check repeat | 0 / 10 | 0 |
| Random repeat 300 | 0 / 10 | 0 |
| Random repeat 750 | 0 / 10 | 0 |
| Random repeat | 0 / 10 | 0 |
| Reordered repeat 300 | 0 / 10 | 0 |
| Reordered repeat 750 | 0 / 10 | 0 |
| Reordered repeat | 0 / 10 | 0 |

### Can a flagged lung sample predict a passing plate?

A hit means the gene score on other plates passed the target for one concentration. It cannot establish benefit in people. Each method chose ten of 138 medicines within the estimated blood range. We held out chemical families. Reordered runs and precision checks are diagnostics. [Source](research/treatment/flagged_samples/PLAN.md) · [Registered lists](research/rounds/2026-12-16-flag-lung/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Drug context | 1 / 10 | 0 |
| CellGemma | 1 / 10 | 0 |
| Generated context | 1 / 10 | 0 |
| All kernels | 1 / 10 | 0 |
| ParticleGAN repeat 300 | 1 / 10 | 0 |
| Precision check repeat 300 | 1 / 10 | 0 |
| Precision check repeat | 1 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| Technical | 0 / 10 | 0 |
| Flagged | 0 / 10 | 0 |
| Solvent | 0 / 10 | 0 |
| Linear | 0 / 10 | 0 |
| Ridge | 0 / 10 | 0 |
| Trees | 0 / 10 | 0 |
| RNA | 0 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assays | 0 / 10 | 0 |
| Generated linear | 0 / 10 | 0 |
| Best component | 0 / 10 | 0 |
| Uniform | 0 / 10 | 0 |
| Stack without generated | 0 / 10 | 0 |
| Stack | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian 300 | 0 / 10 | 0 |
| Gaussian 750 | 0 / 10 | 0 |
| Gaussian | 0 / 10 | 0 |
| Initial | 0 / 10 | 0 |
| Precision check 300 | 0 / 10 | 0 |
| Precision check 750 | 0 / 10 | 0 |
| Precision check | 0 / 10 | 0 |
| Random 300 | 0 / 10 | 0 |
| Random 750 | 0 / 10 | 0 |
| Random | 0 / 10 | 0 |
| Reordered 300 | 0 / 10 | 0 |
| Reordered 750 | 0 / 10 | 0 |
| Reordered | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Gaussian repeat 300 | 0 / 10 | 0 |
| Gaussian repeat 750 | 0 / 10 | 0 |
| Gaussian repeat | 0 / 10 | 0 |
| Initial repeat | 0 / 10 | 0 |
| Precision check repeat 750 | 0 / 10 | 0 |
| Random repeat 300 | 0 / 10 | 0 |
| Random repeat 750 | 0 / 10 | 0 |
| Random repeat | 0 / 10 | 0 |
| Reordered repeat 300 | 0 / 10 | 0 |
| Reordered repeat 750 | 0 / 10 | 0 |
| Reordered repeat | 0 / 10 | 0 |

### Can we spot growth warnings in another lab? NCI and CTRP

A hit means the other lab’s median signal was below 80% of control when the preferred PRISM run was at least 80%. A high count finds problems, not treatments. Each list names ten of 104 held medicines, one level each. These same cross-project results appear in all three reports. The reordered run is a diagnostic. [Source](research/treatment/growth_transfer/PLAN.md) · [Registered lists](research/rounds/2026-12-16-growth/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 10 / 10 | 0 |
| Assay networks | 10 / 10 | 0 |
| CellGemma measured | 10 / 10 | 0 |
| CellGemma generated | 10 / 10 | 0 |
| All representations | 10 / 10 | 0 |
| Uniform | 10 / 10 | 0 |
| Stack without generated | 10 / 10 | 0 |
| Initial | 10 / 10 | 0 |
| Example mean | 10 / 10 | 0 |
| Random search 300 | 10 / 10 | 0 |
| Gaussian search 300 | 10 / 10 | 0 |
| Random search | 10 / 10 | 0 |
| Gaussian search | 10 / 10 | 0 |
| Reordered diagnostic 300 | 10 / 10 | 0 |
| Reordered diagnostic 750 | 10 / 10 | 0 |
| Reordered diagnostic | 10 / 10 | 0 |
| Initial repeat | 10 / 10 | 0 |
| Example mean repeat | 10 / 10 | 0 |
| Random search repeat 300 | 10 / 10 | 0 |
| Gaussian search repeat 300 | 10 / 10 | 0 |
| Gaussian search repeat | 10 / 10 | 0 |
| ParticleGAN repeat 300 | 10 / 10 | 0 |
| ParticleGAN repeat 750 | 10 / 10 | 0 |
| ParticleGAN repeat | 10 / 10 | 0 |
| Distribution | 9 / 10 | 0 |
| Curve | 9 / 10 | 0 |
| Trees | 9 / 10 | 0 |
| ChemBERTa | 9 / 10 | 0 |
| CellGemma drug | 9 / 10 | 0 |
| Best component | 9 / 10 | 0 |
| Stack | 9 / 10 | 0 |
| Random search 750 | 9 / 10 | 0 |
| Gaussian search 750 | 9 / 10 | 0 |
| Random search repeat 750 | 9 / 10 | 0 |
| Gaussian search repeat 750 | 9 / 10 | 0 |
| Random search repeat | 9 / 10 | 0 |
| Ridge | 8 / 10 | 0 |
| Fraction low | 6 / 10 | 0 |
| Concentration | 4 / 10 | 0 |
| Concentration and source | 4 / 10 | 0 |
| Median | 4 / 10 | 0 |
| Highest level | 4 / 10 | 0 |
| Lowest PRISM median | 4 / 10 | 0 |
| Prevalence | 0 / 10 | 0 |

### Osteoporosis · Bone cell reporter

Active at 12.46 µM with all four Shn3 reporter values at least 75%. Retrospective, exact matches. Ten choices per method from 53 previously scored drugs. The models predicted gene changes. This test measures a different property. It cannot show a health benefit. [Source](research/treatment/original_screens/PLAN.md) · [Registered lists](research/rounds/2026-12-16-library-bone/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Fingerprint | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| PC3 | 0 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |
| PC3 transfer | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 0 |
| Joint transfer | 0 / 10 | 0 |
| Full measured | 0 / 10 | 0 |
| Full generated | 0 / 10 | 0 |
| Other cells | 0 / 10 | 0 |
| Regression | 0 / 10 | 0 |
| Regression without ParticleGAN | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian search | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| ParticleGAN 300 | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Gaussian search repeat | 0 / 10 | 0 |
| Random search repeat | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 0 |
| ParticleGAN 750 repeat | 0 / 10 | 0 |
| ParticleGAN repeat | 0 / 10 | 0 |
| Measured substitute | 0 / 10 | 0 |
| Measured substitute repeat | 0 / 10 | 0 |

### Osteoporosis · choosing by paired comparisons (History)

At 10 µM in THP1 at 24 hours, the first plate and the other plates together must each clear the existing gene threshold. Retrospective. Ten picks from 92 compounds outside the product lists. Same cell, chemical family exclusions and held material rules. No measurement here demonstrates a treatment effect. [Source](research/treatment/plate_order/PLAN.md) · [Registered lists](research/rounds/2026-12-16-order-history/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma measured | 2 / 10 | 0 |
| CellGemma generated | 2 / 10 | 0 |
| Full measured | 2 / 10 | 0 |
| Full generated | 2 / 10 | 0 |
| Pair random | 2 / 10 | 0 |
| Pair Gaussian repeat | 2 / 10 | 0 |
| Fingerprint | 1 / 10 | 0 |
| Linked measured | 1 / 10 | 0 |
| Linked generated | 1 / 10 | 0 |
| PC3 transfer | 1 / 10 | 0 |
| Joint transfer | 1 / 10 | 0 |
| Regression | 1 / 10 | 0 |
| Regression without ParticleGAN | 1 / 10 | 0 |
| Gaussian search repeat | 1 / 10 | 0 |
| Best input for pairs | 1 / 10 | 0 |
| Average for pairs | 1 / 10 | 0 |
| Ridge for pairs | 1 / 10 | 0 |
| Pair search initial | 1 / 10 | 0 |
| Pair search initial repeat | 1 / 10 | 0 |
| ParticleGAN for pairs repeat 300 | 1 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| ChemBERTa | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| CellGemma drug | 0 / 10 | 0 |
| PC3 | 0 / 10 | 0 |
| MCF7 | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 0 |
| Other cells | 0 / 10 | 0 |
| Example mean | 0 / 10 | 0 |
| Gaussian search | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| ParticleGAN 300 | 0 / 10 | 0 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 0 |
| Random search repeat | 0 / 10 | 0 |
| ParticleGAN 300 repeat | 0 / 10 | 0 |
| ParticleGAN 750 repeat | 0 / 10 | 0 |
| ParticleGAN repeat | 0 / 10 | 0 |
| Measured substitute | 0 / 10 | 0 |
| Measured substitute repeat | 0 / 10 | 0 |
| Constant | 0 / 10 | 0 |
| Pair example mean | 0 / 10 | 0 |
| Pair Gaussian | 0 / 10 | 0 |
| ParticleGAN for pairs 300 | 0 / 10 | 0 |
| ParticleGAN for pairs 750 | 0 / 10 | 0 |
| ParticleGAN for pairs | 0 / 10 | 0 |
| Pair measured substitute | 0 / 10 | 0 |
| Pair without other cells | 0 / 10 | 0 |
| Pair example mean repeat | 0 / 10 | 0 |
| Pair random repeat | 0 / 10 | 0 |
| ParticleGAN for pairs repeat 750 | 0 / 10 | 0 |
| ParticleGAN for pairs repeat | 0 / 10 | 0 |
| Pair measured substitute repeat | 0 / 10 | 0 |
| Pair without other cells repeat | 0 / 10 | 0 |

### Osteoporosis · choosing by paired comparisons (Lower)

At the highest repeated predicted level per drug between 0.01 and 5 µM in THP1 at 24 hours, the first plate and the other plates together must each clear the existing gene threshold. Retrospective. Ten picks from 158 listed medicines. Same cell, chemical family exclusions and held material rules. No measurement here demonstrates a treatment effect. Every method can see the 10 µM response. [Source](research/treatment/plate_order/PLAN.md) · [Registered lists](research/rounds/2026-12-16-order-lower/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma drug | 4 / 10 | 0 |
| Best component | 4 / 10 | 0 |
| Gaussian search | 4 / 10 | 0 |
| Pair Gaussian repeat | 4 / 10 | 0 |
| Copy 10 µM | 3 / 10 | 0 |
| Dose trend | 3 / 10 | 0 |
| Trees | 3 / 10 | 0 |
| Fingerprint | 3 / 10 | 0 |
| ChemBERTa | 3 / 10 | 0 |
| Assay networks | 3 / 10 | 0 |
| CellGemma measured | 3 / 10 | 0 |
| CellGemma generated | 3 / 10 | 0 |
| Combined neighbors | 3 / 10 | 0 |
| Ridge stack | 3 / 10 | 0 |
| Stack without generated cells | 3 / 10 | 0 |
| Random search | 3 / 10 | 0 |
| ParticleGAN 300 | 3 / 10 | 0 |
| Best initial repeat | 3 / 10 | 0 |
| Gaussian search repeat | 3 / 10 | 0 |
| Best input for pairs | 3 / 10 | 0 |
| Ridge for pairs | 3 / 10 | 0 |
| Pair search initial | 3 / 10 | 0 |
| Pair Gaussian | 3 / 10 | 0 |
| Pair without other cells | 3 / 10 | 0 |
| Pair example mean repeat | 3 / 10 | 0 |
| ParticleGAN for pairs repeat 300 | 3 / 10 | 0 |
| ParticleGAN for pairs repeat 750 | 3 / 10 | 0 |
| ParticleGAN for pairs repeat | 3 / 10 | 0 |
| Pair measured substitute repeat | 3 / 10 | 0 |
| Pair without other cells repeat | 3 / 10 | 0 |
| Change in other cells | 2 / 10 | 0 |
| Regression | 2 / 10 | 0 |
| Best initial | 2 / 10 | 0 |
| Example mean | 2 / 10 | 0 |
| ParticleGAN 750 | 2 / 10 | 0 |
| ParticleGAN | 2 / 10 | 0 |
| Example mean repeat | 2 / 10 | 0 |
| Random search repeat | 2 / 10 | 0 |
| ParticleGAN repeat 300 | 2 / 10 | 0 |
| Reordered 251 step 300 | 2 / 10 | 0 |
| Reordered 251 step 750 | 2 / 10 | 0 |
| Reordered 251 step 1200 | 2 / 10 | 0 |
| Average for pairs | 2 / 10 | 0 |
| Pair example mean | 2 / 10 | 0 |
| Pair random | 2 / 10 | 0 |
| ParticleGAN for pairs 750 | 2 / 10 | 0 |
| ParticleGAN for pairs | 2 / 10 | 0 |
| Pair measured substitute | 2 / 10 | 0 |
| Pair search initial repeat | 2 / 10 | 0 |
| Pair random repeat | 2 / 10 | 0 |
| Mean | 1 / 10 | 0 |
| Other cells | 1 / 10 | 0 |
| PC3 | 1 / 10 | 0 |
| MCF7 | 1 / 10 | 0 |
| Constant | 1 / 10 | 0 |
| ParticleGAN for pairs 300 | 1 / 10 | 0 |

### Osteoporosis · choosing by paired comparisons (10 µM)

At 10 µM in THP1 at 24 hours, the first plate and the other plates together must each clear the existing gene threshold. Retrospective. Ten picks from 158 listed medicines. Same cell, chemical family exclusions and held material rules. No measurement here demonstrates a treatment effect. [Source](research/treatment/plate_order/PLAN.md) · [Registered lists](research/rounds/2026-12-16-order-ten/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| PC3 transfer | 5 / 10 | 0 |
| Best input for pairs | 5 / 10 | 0 |
| CellGemma drug | 3 / 10 | 0 |
| Joint transfer | 3 / 10 | 0 |
| Regression | 3 / 10 | 0 |
| Regression without ParticleGAN | 3 / 10 | 0 |
| Full measured | 2 / 10 | 0 |
| Gaussian search | 2 / 10 | 0 |
| Gaussian search repeat | 2 / 10 | 0 |
| Random search repeat | 2 / 10 | 0 |
| Constant | 2 / 10 | 0 |
| Average for pairs | 2 / 10 | 0 |
| Ridge for pairs | 2 / 10 | 0 |
| Pair Gaussian repeat | 2 / 10 | 0 |
| Pair without other cells repeat | 2 / 10 | 0 |
| Fingerprint | 1 / 10 | 0 |
| Three neighbors | 1 / 10 | 0 |
| ChemBERTa | 1 / 10 | 0 |
| Assay networks | 1 / 10 | 0 |
| Linked measured | 1 / 10 | 0 |
| Linked generated | 1 / 10 | 0 |
| PC3 | 1 / 10 | 0 |
| MCF7 | 1 / 10 | 0 |
| Full generated | 1 / 10 | 0 |
| Other cells | 1 / 10 | 0 |
| Example mean | 1 / 10 | 0 |
| Random search | 1 / 10 | 0 |
| ParticleGAN 750 | 1 / 10 | 0 |
| ParticleGAN | 1 / 10 | 0 |
| Example mean repeat | 1 / 10 | 0 |
| ParticleGAN 300 repeat | 1 / 10 | 0 |
| ParticleGAN 750 repeat | 1 / 10 | 0 |
| ParticleGAN repeat | 1 / 10 | 0 |
| Measured substitute | 1 / 10 | 0 |
| Measured substitute repeat | 1 / 10 | 0 |
| Pair search initial | 1 / 10 | 0 |
| Pair example mean | 1 / 10 | 0 |
| Pair random | 1 / 10 | 0 |
| ParticleGAN for pairs 750 | 1 / 10 | 0 |
| ParticleGAN for pairs | 1 / 10 | 0 |
| Pair measured substitute | 1 / 10 | 0 |
| Pair search initial repeat | 1 / 10 | 0 |
| Pair example mean repeat | 1 / 10 | 0 |
| ParticleGAN for pairs repeat 300 | 1 / 10 | 0 |
| ParticleGAN for pairs repeat 750 | 1 / 10 | 0 |
| ParticleGAN for pairs repeat | 1 / 10 | 0 |
| Pair measured substitute repeat | 1 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 0 |
| ParticleGAN 300 | 0 / 10 | 0 |
| Pair Gaussian | 0 / 10 | 0 |
| ParticleGAN for pairs 300 | 0 / 10 | 0 |
| Pair without other cells | 0 / 10 | 0 |
| Pair random repeat | 0 / 10 | 0 |

### Osteoporosis · did the gene response repeat?

At 10 µM in THP1 after 24 hours, the first plate and the remaining plates together must each clear the gene threshold. Retrospective comparison of 158 medicines with at least two usable plates. Frozen scores from the listed-drug search. Repeats in the same lab do not establish benefit in people. [Source](research/treatment/shared_tests/PLAN.md) · [Registered lists](research/rounds/2026-12-16-repeat/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| PC3 transfer | 5 / 10 | 0 |
| CellGemma drug | 3 / 10 | 0 |
| Joint transfer | 3 / 10 | 0 |
| Regression | 3 / 10 | 0 |
| Regression without ParticleGAN | 3 / 10 | 0 |
| Full measured | 2 / 10 | 0 |
| Gaussian search | 2 / 10 | 0 |
| Gaussian search repeat | 2 / 10 | 0 |
| Random search repeat | 2 / 10 | 0 |
| Fingerprint | 1 / 10 | 0 |
| Three neighbors | 1 / 10 | 0 |
| ChemBERTa | 1 / 10 | 0 |
| Assay networks | 1 / 10 | 0 |
| Linked measured | 1 / 10 | 0 |
| Linked generated | 1 / 10 | 0 |
| PC3 | 1 / 10 | 0 |
| MCF7 | 1 / 10 | 0 |
| Full generated | 1 / 10 | 0 |
| Other cells | 1 / 10 | 0 |
| Example mean | 1 / 10 | 0 |
| Random search | 1 / 10 | 0 |
| ParticleGAN 750 | 1 / 10 | 0 |
| ParticleGAN | 1 / 10 | 0 |
| Example mean repeat | 1 / 10 | 0 |
| ParticleGAN 300 repeat | 1 / 10 | 0 |
| ParticleGAN 750 repeat | 1 / 10 | 0 |
| ParticleGAN repeat | 1 / 10 | 0 |
| Measured substitute | 1 / 10 | 0 |
| Measured substitute repeat | 1 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 0 |
| ParticleGAN 300 | 0 / 10 | 0 |

### Can we spot growth warnings in another lab? Sanger

A hit means the other lab’s median signal was below 80% of control when the preferred PRISM run was at least 80%. A high count finds problems, not treatments. Each list names ten of 34 held medicines, one level each. These same cross-project results appear in all three reports. The reordered run is a diagnostic. [Source](research/treatment/growth_transfer/PLAN.md) · [Registered lists](research/rounds/2026-12-16-sanger/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| All representations | 10 / 10 | 0 |
| ChemBERTa | 8 / 10 | 0 |
| Uniform | 8 / 10 | 0 |
| Initial | 8 / 10 | 0 |
| Random search | 8 / 10 | 0 |
| Reordered diagnostic 300 | 8 / 10 | 0 |
| Example mean repeat | 8 / 10 | 0 |
| Gaussian search repeat 300 | 8 / 10 | 0 |
| ParticleGAN repeat | 8 / 10 | 0 |
| Distribution | 7 / 10 | 0 |
| Curve | 7 / 10 | 0 |
| Ridge | 7 / 10 | 0 |
| Assay networks | 7 / 10 | 0 |
| CellGemma drug | 7 / 10 | 0 |
| CellGemma measured | 7 / 10 | 0 |
| CellGemma generated | 7 / 10 | 0 |
| Example mean | 7 / 10 | 0 |
| Random search 300 | 7 / 10 | 0 |
| Gaussian search 750 | 7 / 10 | 0 |
| Gaussian search | 7 / 10 | 0 |
| Reordered diagnostic 750 | 7 / 10 | 0 |
| Reordered diagnostic | 7 / 10 | 0 |
| Random search repeat 300 | 7 / 10 | 0 |
| Random search repeat 750 | 7 / 10 | 0 |
| ParticleGAN repeat 300 | 7 / 10 | 0 |
| Fingerprint | 6 / 10 | 0 |
| Stack | 6 / 10 | 0 |
| Gaussian search 300 | 6 / 10 | 0 |
| Random search 750 | 6 / 10 | 0 |
| Initial repeat | 6 / 10 | 0 |
| Gaussian search repeat 750 | 6 / 10 | 0 |
| Random search repeat | 6 / 10 | 0 |
| Gaussian search repeat | 6 / 10 | 0 |
| ParticleGAN repeat 750 | 6 / 10 | 0 |
| Fraction low | 5 / 10 | 0 |
| Stack without generated | 5 / 10 | 0 |
| Concentration | 4 / 10 | 0 |
| Concentration and source | 4 / 10 | 0 |
| Highest level | 4 / 10 | 0 |
| Median | 3 / 10 | 0 |
| Trees | 3 / 10 | 0 |
| Best component | 3 / 10 | 0 |
| Lowest PRISM median | 3 / 10 | 0 |
| Prevalence | 0 / 10 | 0 |

### Osteoporosis · beyond two product directories

First and remaining plates both exceed the gene cutoff at 10 µM after 24 hours in THP1. Missing or held repeats remain unknown. Retrospective. Ten picks per method among 107 previously ranked compounds with a catalog approval history but no product match in the two databases. This does not test current supply or clinical benefit. [Source](research/treatment/wider_plates/PLAN.md) · [Registered lists](research/rounds/2026-12-16-wider/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma measured | 2 / 10 | 1 |
| CellGemma generated | 2 / 10 | 1 |
| Full measured | 2 / 10 | 1 |
| Full generated | 2 / 10 | 1 |
| Fingerprint | 1 / 10 | 1 |
| Linked measured | 1 / 10 | 0 |
| Linked generated | 1 / 10 | 0 |
| PC3 transfer | 1 / 10 | 1 |
| Joint transfer | 1 / 10 | 1 |
| Regression | 1 / 10 | 3 |
| Regression without ParticleGAN | 1 / 10 | 3 |
| Gaussian search repeat | 1 / 10 | 1 |
| Three neighbors | 0 / 10 | 1 |
| ChemBERTa | 0 / 10 | 1 |
| Assay networks | 0 / 10 | 3 |
| CellGemma drug | 0 / 10 | 3 |
| PC3 | 0 / 10 | 2 |
| MCF7 | 0 / 10 | 0 |
| MCF7 transfer | 0 / 10 | 2 |
| Other cells | 0 / 10 | 2 |
| Example mean | 0 / 10 | 0 |
| Gaussian search | 0 / 10 | 2 |
| Random search | 0 / 10 | 1 |
| ParticleGAN 300 | 0 / 10 | 1 |
| ParticleGAN 750 | 0 / 10 | 0 |
| ParticleGAN | 0 / 10 | 0 |
| Example mean repeat | 0 / 10 | 1 |
| Random search repeat | 0 / 10 | 1 |
| ParticleGAN 300 repeat | 0 / 10 | 1 |
| ParticleGAN 750 repeat | 0 / 10 | 1 |
| ParticleGAN repeat | 0 / 10 | 1 |
| Measured substitute | 0 / 10 | 0 |
| Measured substitute repeat | 0 / 10 | 1 |

### Osteoporosis · ranking by cell response at two levels

The first plate and the remaining plates together must each clear the earlier direct gene threshold at both levels in THP1 at 24 hours. Historical replay of ten choices among 121 medicines with two repeated levels inside the blood estimate. Whole drug families held out. Cell response replaces concentration as a predictor. No treatment inference. [Source](research/rounds/2026-12-17-cell-responses/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-17-cell-responses/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Centered Direct ridge | 1 / 10 | 0 |
| Centered Full ridge | 1 / 10 | 0 |
| Centered ParticleGAN 22 | 1 / 10 | 0 |
| Centered ParticleGAN 251 | 1 / 10 | 0 |
| Direct ridge | 1 / 10 | 0 |
| Direct ridge 25% | 1 / 10 | 0 |
| Direct ridge 50% | 1 / 10 | 0 |
| Direct ridge 75% | 1 / 10 | 0 |
| Direct swap 22 | 1 / 10 | 0 |
| Direct swap 251 | 1 / 10 | 0 |
| Example mean 22 | 1 / 10 | 0 |
| Example mean 251 | 1 / 10 | 0 |
| Full ridge | 1 / 10 | 0 |
| Full ridge 25% | 1 / 10 | 0 |
| Full ridge 50% | 1 / 10 | 0 |
| Full ridge 75% | 1 / 10 | 0 |
| Gaussian 22 | 1 / 10 | 0 |
| Gaussian 251 | 1 / 10 | 0 |
| Higher response | 1 / 10 | 0 |
| Lower response | 1 / 10 | 0 |
| Mean | 1 / 10 | 0 |
| Median | 1 / 10 | 0 |
| Old Direct ridge | 1 / 10 | 0 |
| Old Full ridge | 1 / 10 | 0 |
| Old Mean | 1 / 10 | 0 |
| Old Median | 1 / 10 | 0 |
| Old ParticleGAN 22 | 1 / 10 | 0 |
| Old ParticleGAN 251 | 1 / 10 | 0 |
| ParticleGAN 22 | 1 / 10 | 0 |
| ParticleGAN 251 | 1 / 10 | 0 |
| Starting examples 22 | 1 / 10 | 0 |
| Starting examples 251 | 1 / 10 | 0 |
| Step 300 22 | 1 / 10 | 0 |
| Step 300 251 | 1 / 10 | 0 |
| Step 750 22 | 1 / 10 | 0 |
| Step 750 251 | 1 / 10 | 0 |
| Weaker median | 1 / 10 | 0 |
| Uniform 22 | 0 / 10 | 0 |
| Uniform 251 | 0 / 10 | 0 |

### Can bone tissue scores flag low formation?

ALP per DNA at most 70% of control. A hit is a warning. Retrospective. Same 48 compounds for every method, with five slots each. Historical outcomes. Cell tests only. [Source](research/treatment/drug_readouts/PLAN.md) · [Registered lists](research/rounds/2026-12-17-drug-readouts/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma case | 0 / 5 | 0 |
| CellGemma control | 0 / 5 | 0 |
| CellGemma drug text | 0 / 5 | 0 |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry + RNA | 0 / 5 | 0 |
| Coverage | 0 / 5 | 0 |
| Denosumab | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| Enriched | 0 / 5 | 0 |
| Estradiol | 0 / 5 | 2 |
| ParticleGAN reversal | 0 / 5 | 0 |
| RNA | 0 / 5 | 0 |
| RNA + conditional model | 0 / 5 | 0 |
| RNA + measured cells | 0 / 5 | 0 |
| RNA + separate models | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Tissue + CellGemma | 0 / 5 | 0 |
| Tissue + CellGemma + ParticleGAN | 0 / 5 | 0 |
| Training mean | 0 / 5 | 1 |
| Without SPP1 | 0 / 5 | 0 |

### Recovering a published bone cell shortlist

On the eleven-entry shortlist in Table 1 after a mouse cell ALP screen at 10 µM. Unlisted entries have no individual effect label. Retrospective. Five selections from the same 550 compounds. Training relatives withheld. Drug response profiles at 5–20 µM. Prior study and published names already known. [Source](research/treatment/formation_library/PLAN.md) · [Registered lists](research/rounds/2026-12-17-formation-library/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| CellGemma prefix | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Combined with ParticleGAN | 0 / 5 | 0 |
| Combined with measured cells | 0 / 5 | 0 |
| Coverage | 0 / 5 | 0 |
| Denosumab | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| Four inferred genes | 0 / 5 | 0 |
| ParticleGAN reversal | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Training mean | 0 / 5 | 0 |
| Two measured genes | 0 / 5 | 0 |
| Without ACP5 | 0 / 5 | 0 |
| Without CTSK | 0 / 5 | 0 |
| Without MMP9 | 0 / 5 | 0 |
| Without TNFRSF11A | 0 / 5 | 0 |

### Osteoporosis · using each medicine’s blood estimate

Both the first plate and the remaining plates combined must clear the earlier direct gene threshold at both levels after 24 hours in THP1. Historical sensitivity check. Ten picks among 122 medicines. Kept the original pairs and used fewer reference cell lines only for new comparisons where needed. No treatment inference. [Source](research/rounds/2026-12-17-individual-limits/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-17-individual-limits/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Direct ridge | 1 / 10 | 0 |
| Full ridge | 1 / 10 | 0 |
| Mean | 1 / 10 | 0 |
| Median | 1 / 10 | 0 |
| ParticleGAN 22 | 1 / 10 | 0 |
| ParticleGAN 251 | 1 / 10 | 0 |

### Osteoporosis · repeated changes at two lower levels

At two exact concentrations no higher than 1.25 µM in THP1 at 24 hours, the first plate and the remaining plates together must each clear the direct gene threshold at both levels. Retrospective. Ten picks among 153 listed drugs with two repeated levels in at least three other cell lines. Listed families withheld. Blood estimates, growth and patient benefit are separate questions. [Source](research/treatment/matched_cells/PLAN.md) · [Registered lists](research/rounds/2026-12-17-matched-cells/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| New ridge 50% | 2 / 10 | 0 |
| Combined ridge 50% | 2 / 10 | 0 |
| Combined ridge | 2 / 10 | 0 |
| Example mean 22 | 1 / 10 | 0 |
| Starting examples 22 | 1 / 10 | 0 |
| Uniform 22 | 1 / 10 | 0 |
| Step 750 22 | 1 / 10 | 0 |
| ParticleGAN 22 | 1 / 10 | 0 |
| Remove new 22 | 1 / 10 | 0 |
| Measured 22 | 1 / 10 | 0 |
| Gaussian 251 | 1 / 10 | 0 |
| Uniform 251 | 1 / 10 | 0 |
| Remove new 251 | 1 / 10 | 0 |
| New ridge 25% | 1 / 10 | 0 |
| Combined ridge 25% | 1 / 10 | 0 |
| New ridge 75% | 1 / 10 | 0 |
| Combined ridge 75% | 1 / 10 | 0 |
| New ridge | 1 / 10 | 0 |
| Average new | 1 / 10 | 0 |
| Average all | 1 / 10 | 0 |
| High level | 1 / 10 | 0 |
| Best line | 1 / 10 | 0 |
| ChemBERTa | 1 / 10 | 0 |
| CellGemma drug | 1 / 10 | 0 |
| CellGemma measured | 1 / 10 | 0 |
| CellGemma generated | 1 / 10 | 0 |
| Median | 1 / 10 | 0 |
| Mean | 1 / 10 | 0 |
| First | 1 / 10 | 0 |
| Rest | 1 / 10 | 0 |
| Generated | 1 / 10 | 0 |
| Share positive | 1 / 10 | 0 |
| Gaussian 22 | 0 / 10 | 0 |
| Step 300 22 | 0 / 10 | 0 |
| Example mean 251 | 0 / 10 | 0 |
| Starting examples 251 | 0 / 10 | 0 |
| Step 300 251 | 0 / 10 | 0 |
| Step 750 251 | 0 / 10 | 0 |
| ParticleGAN 251 | 0 / 10 | 0 |
| Measured 251 | 0 / 10 | 0 |
| Old ridge 25% | 0 / 10 | 0 |
| Old ridge 50% | 0 / 10 | 0 |
| Old ridge 75% | 0 / 10 | 0 |
| Old ridge | 0 / 10 | 0 |
| Average old | 0 / 10 | 0 |
| Available lines | 0 / 10 | 0 |
| Fingerprint | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| Assay networks | 0 / 10 | 0 |
| Linked measured | 0 / 10 | 0 |
| Linked generated | 0 / 10 | 0 |
| Other cells | 0 / 10 | 0 |

### Osteoporosis · can we use one drug concentration?

At one concentration after 24 hours in THP1, the first RNA plate and the remaining plates combined must each beat the original gene threshold. Historical check. Each method picks 10 of 33 drugs without an eligible pair. This tests a prediction. Passing at one concentration cannot establish a two-level signal or a treatment benefit. [Source](research/rounds/2026-12-17-matched-gemma/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-17-matched-gemma/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma drug | 0 / 10 | 0 |
| CellGemma generated | 0 / 10 | 0 |
| CellGemma measured | 0 / 10 | 0 |
| CellGemma only | 0 / 10 | 0 |
| Direct ridge | 0 / 10 | 0 |
| Full ridge | 0 / 10 | 0 |
| Gaussian 22 | 0 / 10 | 0 |
| Gaussian 251 | 0 / 10 | 0 |
| Mean | 0 / 10 | 0 |
| Median | 0 / 10 | 0 |
| ParticleGAN 22 | 0 / 10 | 0 |
| ParticleGAN 251 | 0 / 10 | 0 |
| Reference ridge | 0 / 10 | 0 |
| Uniform 22 | 0 / 10 | 0 |
| Uniform 251 | 0 / 10 | 0 |
| Without CellGemma 22 | 0 / 10 | 0 |
| Without CellGemma 251 | 0 / 10 | 0 |

### Osteoporosis · two levels within the blood estimate

First plate and remaining plates each clear the direct gene cutoff at two levels in THP1 at 24 hours. This is a lab signal only. Historical replay. Ten choices among 121 medicines. Levels chosen using coverage and a lower blood estimate. Held out all listed chemical families. Growth and treatment outcomes are separate. [Source](research/treatment/paired_levels/PLAN.md) · [Registered lists](research/rounds/2026-12-17-paired-levels/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Best | 1 / 10 | 0 |
| Direct ridge | 1 / 10 | 0 |
| Direct ridge 75% | 1 / 10 | 0 |
| Direct swap 22 | 1 / 10 | 0 |
| Direct swap 251 | 1 / 10 | 0 |
| Example mean 22 | 1 / 10 | 0 |
| Example mean 251 | 1 / 10 | 0 |
| First | 1 / 10 | 0 |
| Full ridge | 1 / 10 | 0 |
| Full ridge 75% | 1 / 10 | 0 |
| Gaussian 251 | 1 / 10 | 0 |
| Generated best | 1 / 10 | 0 |
| Generated first | 1 / 10 | 0 |
| Generated mean | 1 / 10 | 0 |
| Generated median | 1 / 10 | 0 |
| Generated rest | 1 / 10 | 0 |
| Generated share positive | 1 / 10 | 0 |
| High level | 1 / 10 | 0 |
| Mean | 1 / 10 | 0 |
| Median | 1 / 10 | 0 |
| ParticleGAN 22 | 1 / 10 | 0 |
| ParticleGAN 251 | 1 / 10 | 0 |
| Rest | 1 / 10 | 0 |
| Share positive | 1 / 10 | 0 |
| Six ridge | 1 / 10 | 0 |
| Six ridge 25% | 1 / 10 | 0 |
| Six ridge 50% | 1 / 10 | 0 |
| Six ridge 75% | 1 / 10 | 0 |
| Starting examples 251 | 1 / 10 | 0 |
| Step 300 22 | 1 / 10 | 0 |
| Step 300 251 | 1 / 10 | 0 |
| Step 750 22 | 1 / 10 | 0 |
| Step 750 251 | 1 / 10 | 0 |
| Uniform 251 | 1 / 10 | 0 |
| Available lines | 0 / 10 | 0 |
| Direct ridge 25% | 0 / 10 | 0 |
| Direct ridge 50% | 0 / 10 | 0 |
| Full ridge 25% | 0 / 10 | 0 |
| Full ridge 50% | 0 / 10 | 0 |
| Gaussian 22 | 0 / 10 | 0 |
| Generated worst | 0 / 10 | 0 |
| Starting examples 22 | 0 / 10 | 0 |
| Uniform 22 | 0 / 10 | 0 |
| Worst | 0 / 10 | 0 |

### Low formation in a separate study

ALP per DNA at day 14 at most 70% of control including reading error. A hit is a warning. Retrospective. Five slots per method for the same 37 compounds. Whole chemical families withheld. All drug RNA profiles within a factor of two of the reference level. Historical outcomes. [Source](research/treatment/wider_tests/PLAN.md) · [Registered lists](research/rounds/2026-12-17-wider-tests/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| breakdown_all | 2 / 5 | 0 |
| breakdown_best | 2 / 5 | 0 |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| CellGemma prefix | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry + RNA | 0 / 5 | 0 |
| Combined with ParticleGAN | 0 / 5 | 0 |
| Combined with measured cells | 0 / 5 | 0 |
| Coverage | 0 / 5 | 0 |
| Denosumab | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| ParticleGAN reversal | 0 / 5 | 0 |
| RNA | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Training mean | 0 / 5 | 1 |
| formation_all | 0 / 5 | 1 |
| formation_best | 0 / 5 | 1 |
| formation_measured | 0 / 5 | 0 |

### Osteoporosis · can training at lower amounts help?

At the lowest earlier test amount below the original training range for each drug in THP1, the first plate and the combined remaining plates must both clear the direct gene threshold after 24 hours. Historical replay using 56 drugs. Each method gets 10 choices with the previous and expanded training data. This is a single-amount check. [Source](research/rounds/2026-12-18-lower-amounts/PROTOCOL.md) · [Registered lists](research/rounds/2026-12-18-lower-amounts/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma drug · lower | 0 / 10 | 0 |
| CellGemma drug · previous | 0 / 10 | 0 |
| CellGemma generated · lower | 0 / 10 | 0 |
| CellGemma generated · previous | 0 / 10 | 0 |
| CellGemma measured · lower | 0 / 10 | 0 |
| CellGemma measured · previous | 0 / 10 | 0 |
| CellGemma only · lower | 0 / 10 | 0 |
| CellGemma only · previous | 0 / 10 | 0 |
| Direct ridge · lower | 0 / 10 | 0 |
| Direct ridge · previous | 0 / 10 | 0 |
| Full ridge · lower | 0 / 10 | 0 |
| Full ridge · previous | 0 / 10 | 0 |
| Gaussian 22 · lower | 0 / 10 | 0 |
| Gaussian 22 · previous | 0 / 10 | 0 |
| Gaussian 251 · lower | 0 / 10 | 0 |
| Gaussian 251 · previous | 0 / 10 | 0 |
| Mean · lower | 0 / 10 | 0 |
| Mean · previous | 0 / 10 | 0 |
| Median · lower | 0 / 10 | 0 |
| Median · previous | 0 / 10 | 0 |
| ParticleGAN 22 · lower | 0 / 10 | 0 |
| ParticleGAN 22 · previous | 0 / 10 | 0 |
| ParticleGAN 251 · lower | 0 / 10 | 0 |
| ParticleGAN 251 · previous | 0 / 10 | 0 |
| Reference ridge · lower | 0 / 10 | 0 |
| Reference ridge · previous | 0 / 10 | 0 |
| Uniform 22 · lower | 0 / 10 | 0 |
| Uniform 22 · previous | 0 / 10 | 0 |
| Uniform 251 · lower | 0 / 10 | 0 |
| Uniform 251 · previous | 0 / 10 | 0 |
| Without CellGemma 22 · lower | 0 / 10 | 0 |
| Without CellGemma 22 · previous | 0 / 10 | 0 |
| Without CellGemma 251 · lower | 0 / 10 | 0 |
| Without CellGemma 251 · previous | 0 / 10 | 0 |

### Osteoporosis · changing what CellGemma sees

Warning for low formation marker on day 14. A replay on the original compounds, holding out related drugs. This compares laboratory rankings only. [Source](research/treatment/current_v17/CONTEXT_PLAN.md) · [Registered lists](research/rounds/2026-12-19-cell-context/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| breakdown_all | 2 / 5 | 0 |
| breakdown_best | 2 / 5 | 0 |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| CellGemma prefix | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry + RNA | 0 / 5 | 0 |
| Combined with ParticleGAN | 0 / 5 | 0 |
| Combined with measured cells | 0 / 5 | 0 |
| Coverage | 0 / 5 | 0 |
| Denosumab | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| New CellGemma · ParticleGAN | 0 / 5 | 0 |
| New CellGemma · measured | 0 / 5 | 0 |
| New CellGemma · projected average | 0 / 5 | 0 |
| New tissue · ParticleGAN | 0 / 5 | 0 |
| New tissue · measured | 0 / 5 | 0 |
| New tissue · projected average | 0 / 5 | 0 |
| ParticleGAN reversal | 0 / 5 | 0 |
| RNA | 0 / 5 | 0 |
| Reversal + New CellGemma · ParticleGAN | 0 / 5 | 0 |
| Reversal + New CellGemma · measured | 0 / 5 | 0 |
| Reversal + New CellGemma · projected average | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Tissue + New CellGemma · ParticleGAN | 0 / 5 | 0 |
| Tissue + New CellGemma · measured | 0 / 5 | 0 |
| Tissue + New CellGemma · projected average | 0 / 5 | 0 |
| Training mean | 0 / 5 | 1 |
| formation_all | 0 / 5 | 1 |
| formation_best | 0 / 5 | 1 |
| formation_measured | 0 / 5 | 0 |

### Osteoporosis · all blood tests

A pass means an opposing gene change in all three people with a check on cell proportions at 1 µM. This cannot show treatment benefit. Ten choices from 121 drugs. Retrospective test. [Source](research/treatment/current_v17/BLOOD_PLAN.md) · [Registered lists](research/rounds/2026-12-20-blood-all/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| All genes with CellGemma | 0 / 10 | 0 |
| Alphabetical | 0 / 10 | 0 |
| Compressed with CellGemma | 0 / 10 | 0 |
| Control cells with CellGemma | 0 / 10 | 0 |
| Control cells without blank correction | 0 / 10 | 0 |
| Earlier tissue with CellGemma | 0 / 10 | 0 |
| ParticleGAN with CellGemma | 0 / 10 | 0 |
| ParticleGAN without blank correction | 0 / 10 | 0 |
| Selected genes with CellGemma | 0 / 10 | 0 |

### Osteoporosis · two screens at similar amounts

A pass means an opposing gene change in all three people with a check on cell proportions at 1 µM. This cannot show treatment benefit. Ten choices from 107 drugs. Retrospective test. [Source](research/treatment/current_v17/BLOOD_SECOND_PLAN.md) · [Registered lists](research/rounds/2026-12-20-blood-compare/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| All genes with CellGemma | 0 / 10 | 0 |
| Alphabetical | 0 / 10 | 0 |
| Average of starting finalists | 0 / 10 | 0 |
| Best single score in training | 0 / 10 | 0 |
| Best starting weights | 0 / 10 | 0 |
| Compressed with CellGemma | 0 / 10 | 0 |
| Control cells with CellGemma | 0 / 10 | 0 |
| Control cells without blank correction | 0 / 10 | 0 |
| Earlier tissue with CellGemma | 0 / 10 | 0 |
| Equal weights | 0 / 10 | 0 |
| LINCS with inferred genes, ParticleGAN | 0 / 10 | 0 |
| LINCS with inferred genes, all | 0 / 10 | 0 |
| LINCS with inferred genes, compressed | 0 / 10 | 0 |
| LINCS with inferred genes, selected | 0 / 10 | 0 |
| LINCS, ParticleGAN | 0 / 10 | 0 |
| LINCS, all | 0 / 10 | 0 |
| LINCS, compressed | 0 / 10 | 0 |
| LINCS, selected | 0 / 10 | 0 |
| Measured and CellGemma plus LINCS | 0 / 10 | 0 |
| Measured pair with inferred genes | 0 / 10 | 0 |
| ParticleGAN and CellGemma plus LINCS | 0 / 10 | 0 |
| ParticleGAN pair with inferred genes | 0 / 10 | 0 |
| ParticleGAN search, run 1 | 0 / 10 | 0 |
| ParticleGAN search, run 2 | 0 / 10 | 0 |
| ParticleGAN weight search | 0 / 10 | 0 |
| ParticleGAN with CellGemma | 0 / 10 | 0 |
| ParticleGAN without blank correction | 0 / 10 | 0 |
| Proposals only, run 1 | 0 / 10 | 0 |
| Proposals only, run 2 | 0 / 10 | 0 |
| Proposed weights only | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| Selected genes with CellGemma | 0 / 10 | 0 |
| Six inputs without generation | 0 / 10 | 0 |
| Small changes to finalists | 0 / 10 | 0 |

### Osteoporosis · two screens at the same amount

A pass means an opposing gene change in all three people with a check on cell proportions at 1 µM. This cannot show treatment benefit. Ten choices from 32 drugs. Retrospective test. [Source](research/treatment/current_v17/BLOOD_SECOND_PLAN.md) · [Registered lists](research/rounds/2026-12-20-blood-exact/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| All genes with CellGemma | 0 / 10 | 0 |
| Alphabetical | 0 / 10 | 0 |
| Average of starting finalists | 0 / 10 | 0 |
| Best single score in training | 0 / 10 | 0 |
| Best starting weights | 0 / 10 | 0 |
| Compressed with CellGemma | 0 / 10 | 0 |
| Control cells with CellGemma | 0 / 10 | 0 |
| Control cells without blank correction | 0 / 10 | 0 |
| Earlier tissue with CellGemma | 0 / 10 | 0 |
| Equal weights | 0 / 10 | 0 |
| LINCS with inferred genes, ParticleGAN | 0 / 10 | 0 |
| LINCS with inferred genes, all | 0 / 10 | 0 |
| LINCS with inferred genes, compressed | 0 / 10 | 0 |
| LINCS with inferred genes, selected | 0 / 10 | 0 |
| LINCS, ParticleGAN | 0 / 10 | 0 |
| LINCS, all | 0 / 10 | 0 |
| LINCS, compressed | 0 / 10 | 0 |
| LINCS, selected | 0 / 10 | 0 |
| Measured and CellGemma plus LINCS | 0 / 10 | 0 |
| Measured pair with inferred genes | 0 / 10 | 0 |
| ParticleGAN and CellGemma plus LINCS | 0 / 10 | 0 |
| ParticleGAN pair with inferred genes | 0 / 10 | 0 |
| ParticleGAN search, run 1 | 0 / 10 | 0 |
| ParticleGAN search, run 2 | 0 / 10 | 0 |
| ParticleGAN weight search | 0 / 10 | 0 |
| ParticleGAN with CellGemma | 0 / 10 | 0 |
| ParticleGAN without blank correction | 0 / 10 | 0 |
| Proposals only, run 1 | 0 / 10 | 0 |
| Proposals only, run 2 | 0 / 10 | 0 |
| Proposed weights only | 0 / 10 | 0 |
| Random search | 0 / 10 | 0 |
| Selected genes with CellGemma | 0 / 10 | 0 |
| Six inputs without generation | 0 / 10 | 0 |
| Small changes to finalists | 0 / 10 | 0 |

### Osteoporosis · which tests need a closer look?

A pass here means we correctly flagged a low MTS metabolic reading at either time. It is a laboratory warning. Historical check. Five choices per held group of drug families. Finding a warning does not count as a treatment success. [Source](research/treatment/current_v17/WARNING_PLAN.md) · [Registered lists](research/rounds/2026-12-20-cell-warnings/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN | 7 / 20 | 0 |
| Example mean | 6 / 20 | 0 |
| Local search | 6 / 20 | 0 |
| Original best | 6 / 20 | 0 |
| ParticleGAN 22 | 5 / 20 | 0 |
| ParticleGAN 251 | 5 / 20 | 0 |
| Image change | 4 / 20 | 0 |
| Lab and chemistry | 4 / 20 | 0 |
| All inputs ridge | 3 / 20 | 0 |
| Availability only | 3 / 20 | 0 |
| Chemistry only | 3 / 20 | 0 |
| Count at 10 | 3 / 20 | 0 |
| Count at 3.33 | 3 / 20 | 0 |
| Image agreement | 3 / 20 | 0 |
| No generated profile | 3 / 20 | 0 |
| Random search | 3 / 20 | 0 |
| Shuffled training | 3 / 20 | 0 |
| Simulated and chemistry | 3 / 20 | 0 |
| CellGemma generated length | 2 / 20 | 0 |
| CellGemma generated ridge | 2 / 20 | 0 |
| CellGemma measured length | 2 / 20 | 0 |
| CellGemma measured ridge | 2 / 20 | 0 |
| CellGemma projected ridge | 2 / 20 | 0 |
| CellGemma reference length | 2 / 20 | 0 |
| Chemistry neighbors | 2 / 20 | 0 |
| RNA ridge | 2 / 20 | 0 |
| Average of 6 lab scores | 1 / 20 | 0 |
| CellGemma projected length | 1 / 20 | 0 |
| CellGemma reference ridge | 1 / 20 | 0 |
| Chemistry ridge | 1 / 20 | 0 |
| Image ridge | 1 / 20 | 0 |
| Random order | 1 / 20 | 0 |
| Average of 16 | 0 / 20 | 0 |

### Predicting separate control results

Active Shn3 response with both checks clear. An unresolved result is never counted as a pass. Known outcomes, four held groups of families. Five choices each. [Source](research/treatment/current_v17/COMPONENT_PLAN.md) · [Registered lists](research/rounds/2026-12-20-components/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Minimum Full forest | 9 / 20 | 0 |
| Centered / Fresh | 6 / 20 | 0 |
| Centered / ParticleGAN | 6 / 20 | 0 |
| Centered / ParticleGAN 22 | 6 / 20 | 0 |
| Centered / ParticleGAN 251 | 6 / 20 | 0 |
| Centered / Starting winner | 6 / 20 | 0 |
| Equal vote | 6 / 20 | 0 |
| Forced ParticleGAN | 6 / 20 | 0 |
| Fresh | 6 / 20 | 0 |
| Minimum First boosting | 6 / 20 | 0 |
| Minimum First forest | 6 / 20 | 0 |
| ParticleGAN | 6 / 20 | 0 |
| ParticleGAN 22 | 6 / 20 | 0 |
| ParticleGAN 251 | 6 / 20 | 0 |
| Separate only / Example mean | 6 / 20 | 0 |
| Separate only / Forced ParticleGAN | 6 / 20 | 0 |
| Separate only / ParticleGAN | 6 / 20 | 0 |
| Separate only / ParticleGAN 251 | 6 / 20 | 0 |
| Starting winner | 6 / 20 | 0 |
| Average Full logistic | 5 / 20 | 0 |
| Centered / Example mean | 5 / 20 | 0 |
| Centered / Forced ParticleGAN | 5 / 20 | 0 |
| Centered / Local | 5 / 20 | 0 |
| Example mean | 5 / 20 | 0 |
| Local | 5 / 20 | 0 |
| Original inputs / Forced ParticleGAN | 5 / 20 | 0 |
| Product First forest | 5 / 20 | 0 |
| Product First logistic | 5 / 20 | 0 |
| Separate only / Fresh | 5 / 20 | 0 |
| Separate only / ParticleGAN 22 | 5 / 20 | 0 |
| Separate only / Starting winner | 5 / 20 | 0 |
| Average First boosting | 4 / 20 | 0 |
| Average First logistic | 4 / 20 | 0 |
| Combined only / Forced ParticleGAN | 4 / 20 | 0 |
| Combined only / ParticleGAN | 4 / 20 | 0 |
| Combined only / ParticleGAN 22 | 4 / 20 | 0 |
| Combined only / ParticleGAN 251 | 4 / 20 | 0 |
| Combined only / Starting winner | 4 / 20 | 0 |
| Joint First logistic | 4 / 20 | 0 |
| Minimum First logistic | 4 / 20 | 0 |
| Original inputs / Example mean | 4 / 20 | 0 |
| Original inputs / ParticleGAN 22 | 4 / 20 | 0 |
| Product Full logistic | 4 / 20 | 0 |
| Product consensus | 4 / 20 | 0 |
| Separate only / Local | 4 / 20 | 0 |
| Average First forest | 3 / 20 | 0 |
| Average Full forest | 3 / 20 | 0 |
| Combined only / Fresh | 3 / 20 | 0 |
| Earlier ParticleGAN | 3 / 20 | 0 |
| Full models only / Forced ParticleGAN | 3 / 20 | 0 |
| Full models only / ParticleGAN 251 | 3 / 20 | 0 |
| Original inputs / ParticleGAN | 3 / 20 | 0 |
| Original inputs / ParticleGAN 251 | 3 / 20 | 0 |
| Original inputs / Starting winner | 3 / 20 | 0 |
| Product First boosting | 3 / 20 | 0 |
| Product Full forest | 3 / 20 | 0 |
| Shuffled / Starting winner | 3 / 20 | 0 |
| Stack forest | 3 / 20 | 0 |
| Combined only / Example mean | 2 / 20 | 0 |
| Combined only / Local | 2 / 20 | 0 |
| Forest | 2 / 20 | 0 |
| Full models only / Fresh | 2 / 20 | 0 |
| Full models only / Local | 2 / 20 | 0 |
| Full models only / ParticleGAN 22 | 2 / 20 | 0 |
| Full models only / Starting winner | 2 / 20 | 0 |
| Joint First boosting | 2 / 20 | 0 |
| Joint First forest | 2 / 20 | 0 |
| Joint Full forest | 2 / 20 | 0 |
| Minimum Full logistic | 2 / 20 | 0 |
| Original inputs / Fresh | 2 / 20 | 0 |
| Original inputs / Local | 2 / 20 | 0 |
| Readable | 2 / 20 | 0 |
| Shuffled / Fresh | 2 / 20 | 0 |
| Shuffled / Local | 2 / 20 | 0 |
| Shuffled / ParticleGAN | 2 / 20 | 0 |
| Shuffled / ParticleGAN 22 | 2 / 20 | 0 |
| Shuffled / ParticleGAN 251 | 2 / 20 | 0 |
| First logistic | 1 / 20 | 0 |
| Full models only / Example mean | 1 / 20 | 0 |
| Full models only / ParticleGAN | 1 / 20 | 0 |
| Shuffled / Forced ParticleGAN | 1 / 20 | 0 |
| Stack logistic | 1 / 20 | 0 |
| Deposited score | 0 / 20 | 0 |
| Full logistic | 0 / 20 | 0 |
| Full ridge | 0 / 20 | 0 |
| Joint Full logistic | 0 / 20 | 0 |
| Shuffled / Example mean | 0 / 20 | 0 |
| Stack ridge | 0 / 20 | 0 |

### Osteoporosis · should we keep the first rule?

A hit identifies a low MTS metabolic reading at either time. It is a laboratory warning. Retrospective check of training choices. Five places per held group of chemical families, 20 in total. [Source](research/treatment/current_v17/CONTROLLER_PLAN.md) · [Registered lists](research/rounds/2026-12-20-controllers/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Reading / Negative mean | 8 / 20 | 0 |
| Reading / Local search | 7 / 20 | 0 |
| Reading / Local search 22 | 7 / 20 | 0 |
| Reading / Local search with retention | 7 / 20 | 0 |
| Reading / Local search with retention 22 | 7 / 20 | 0 |
| Reading / ParticleGAN | 7 / 20 | 0 |
| Reading / ParticleGAN with retention | 7 / 20 | 0 |
| Reading / Proposal mean | 7 / 20 | 0 |
| Warning / Local search 22 | 7 / 20 | 0 |
| Warning / Local search with retention 22 | 7 / 20 | 0 |
| Warning / ParticleGAN | 7 / 20 | 0 |
| Warning / ParticleGAN with retention | 7 / 20 | 0 |
| Reading / Example mean | 6 / 20 | 0 |
| Reading / Local search with retention 251 | 6 / 20 | 0 |
| Reading / Original best | 6 / 20 | 0 |
| Reading / ParticleGAN 22 | 6 / 20 | 0 |
| Reading / ParticleGAN with retention 22 | 6 / 20 | 0 |
| Reading / ParticleGAN with retention 251 | 6 / 20 | 0 |
| Reading / Random search with retention | 6 / 20 | 0 |
| Reading / Random search with retention 251 | 6 / 20 | 0 |
| Warning / Example mean | 6 / 20 | 0 |
| Warning / Local search | 6 / 20 | 0 |
| Warning / Local search 251 | 6 / 20 | 0 |
| Warning / Local search with retention | 6 / 20 | 0 |
| Warning / Local search with retention 251 | 6 / 20 | 0 |
| Warning / Original best | 6 / 20 | 0 |
| Warning / ParticleGAN with retention 22 | 6 / 20 | 0 |
| Warning / ParticleGAN with retention 251 | 6 / 20 | 0 |
| Warning / Proposal mean | 6 / 20 | 0 |
| Warning / Random search with retention 251 | 6 / 20 | 0 |
| Reading / Local search 251 | 5 / 20 | 0 |
| Reading / ParticleGAN 251 | 5 / 20 | 0 |
| Warning / ParticleGAN 22 | 5 / 20 | 0 |
| Warning / ParticleGAN 251 | 5 / 20 | 0 |
| Warning / Random search 22 | 5 / 20 | 0 |
| Warning / Random search with retention | 5 / 20 | 0 |
| Warning / Random search with retention 22 | 5 / 20 | 0 |
| Reading / Random search with retention 22 | 4 / 20 | 0 |
| Reading / Ridge | 4 / 20 | 0 |
| Warning / Negative mean | 4 / 20 | 0 |
| Warning / Random search 251 | 4 / 20 | 0 |
| Reading / Random search | 3 / 20 | 0 |
| Reading / Random search 251 | 3 / 20 | 0 |
| Warning / Random search | 3 / 20 | 0 |
| Warning / Ridge | 3 / 20 | 0 |
| Reading / Random search 22 | 2 / 20 | 0 |
| Reading / Input mean | 0 / 20 | 0 |
| Warning / Input mean | 0 / 20 | 0 |

### New fractures · molecule ranking

Nominal superiority in new fractures. A test of ranking only. Larger effects, harms and replication are separate. Retrospective. One selected placebo comparison per parent. Includes previously reviewed trials and secondary measures. [Source](research/treatment/current_v17/EVERYDAY_PLAN.md) · [Registered lists](research/rounds/2026-12-20-everyday-structure/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Study size | 2 / 2 | 0 |
| Alphabetical | 1 / 2 | 1 |
| CellGemma blood 56815 · ParticleGAN | 1 / 2 | 1 |
| CellGemma blood 56815 · complete | 1 / 2 | 1 |
| CellGemma blood 56815 · compressed | 1 / 2 | 1 |
| CellGemma blood 56815 · measured | 1 / 2 | 1 |
| CellGemma tissue and blood · ParticleGAN | 1 / 2 | 1 |
| CellGemma tissue and blood · compressed | 1 / 2 | 1 |
| CellGemma tissue and blood · measured | 1 / 2 | 1 |
| CellGemma tissue difference · ParticleGAN | 1 / 2 | 0 |
| CellGemma tissue difference · compressed | 1 / 2 | 0 |
| CellGemma tissue difference · measured | 1 / 2 | 0 |
| CellGemma tissue · ParticleGAN | 1 / 2 | 1 |
| CellGemma tissue · compressed | 1 / 2 | 1 |
| CellGemma tissue · measured | 1 / 2 | 1 |
| Compressed target | 1 / 2 | 0 |
| Measured target | 1 / 2 | 0 |
| Number of drugs | 1 / 2 | 0 |
| Other indications | 1 / 2 | 0 |
| ParticleGAN target | 1 / 2 | 0 |
| Reference target activity | 1 / 2 | 0 |

### New fractures · target ranking

Nominal superiority in new fractures. A test of ranking only. Larger effects, harms and replication are separate. Retrospective. One selected placebo comparison per parent. Includes previously reviewed trials and secondary measures. [Source](research/treatment/current_v17/EVERYDAY_PLAN.md) · [Registered lists](research/rounds/2026-12-20-everyday-target/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 2 / 2 | 0 |
| Study size | 2 / 2 | 0 |
| Compressed target | 1 / 2 | 0 |
| Measured target | 1 / 2 | 0 |
| Number of drugs | 1 / 2 | 0 |
| Other indications | 1 / 2 | 1 |
| ParticleGAN target | 1 / 2 | 0 |
| Reference target activity | 1 / 2 | 0 |

### Osteoporosis · low activity at day 14

Osteoporosis · low activity at day 14 in a historical screen. Laboratory measurements only. Earlier measurement given to the method. Keep related drugs in the same held group. Five choices per group. [Source](research/treatment/current_v17/FIRST_PLAN.md) · [Registered lists](research/rounds/2026-12-20-first/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| First regression | 6 / 20 | 0 |
| First score | 6 / 20 | 0 |
| First only / Example mean | 5 / 20 | 0 |
| First detail A | 4 / 20 | 0 |
| First detail B | 4 / 20 | 0 |
| First only / Forced ParticleGAN | 4 / 20 | 0 |
| First only / Fresh | 4 / 20 | 0 |
| First only / Local | 4 / 20 | 0 |
| First only / ParticleGAN | 4 / 20 | 0 |
| First only / ParticleGAN 22 | 4 / 20 | 0 |
| First only / ParticleGAN 251 | 4 / 20 | 0 |
| First only / Starting winner | 4 / 20 | 0 |
| Similar first values | 4 / 20 | 0 |
| Without CellGemma / Example mean | 4 / 20 | 0 |
| Without CellGemma / ParticleGAN 22 | 4 / 20 | 0 |
| Count at 10 | 3 / 20 | 0 |
| Count at 3.33 | 3 / 20 | 0 |
| Equal vote | 3 / 20 | 0 |
| Example mean | 3 / 20 | 0 |
| Local | 3 / 20 | 0 |
| ParticleGAN | 3 / 20 | 0 |
| RNA ridge | 3 / 20 | 0 |
| Similar first hits | 3 / 20 | 0 |
| Without CellGemma / Fresh | 3 / 20 | 0 |
| Without CellGemma / Local | 3 / 20 | 0 |
| Without CellGemma / ParticleGAN | 3 / 20 | 0 |
| Without CellGemma / ParticleGAN 251 | 3 / 20 | 0 |
| Without generated / Example mean | 3 / 20 | 0 |
| Without generated / Fresh | 3 / 20 | 0 |
| Without generated / ParticleGAN 22 | 3 / 20 | 0 |
| Without generated / Starting winner | 3 / 20 | 0 |
| Chemistry neighbors | 2 / 20 | 0 |
| Forced ParticleGAN | 2 / 20 | 0 |
| Fresh | 2 / 20 | 0 |
| Full regression | 2 / 20 | 0 |
| Image ridge | 2 / 20 | 0 |
| ParticleGAN 22 | 2 / 20 | 0 |
| ParticleGAN 251 | 2 / 20 | 0 |
| Ridge | 2 / 20 | 0 |
| Starting winner | 2 / 20 | 0 |
| Without CellGemma / Forced ParticleGAN | 2 / 20 | 0 |
| Without CellGemma / Starting winner | 2 / 20 | 0 |
| Without generated / Forced ParticleGAN | 2 / 20 | 0 |
| Without generated / Local | 2 / 20 | 0 |
| Without generated / ParticleGAN | 2 / 20 | 0 |
| Without generated / ParticleGAN 251 | 2 / 20 | 0 |
| CellGemma generated ridge | 1 / 20 | 0 |
| CellGemma measured ridge | 1 / 20 | 0 |
| CellGemma projected ridge | 1 / 20 | 0 |
| CellGemma reference ridge | 1 / 20 | 0 |
| Chemistry ridge | 1 / 20 | 0 |
| Without first / Example mean | 1 / 20 | 0 |
| Without first / Fresh | 1 / 20 | 0 |
| Without first / Local | 1 / 20 | 0 |
| Without first / ParticleGAN | 1 / 20 | 0 |
| Without first / ParticleGAN 22 | 1 / 20 | 0 |
| Without first / ParticleGAN 251 | 1 / 20 | 0 |
| Without first / Starting winner | 1 / 20 | 0 |
| Without first / Forced ParticleGAN | 0 / 20 | 0 |

### Learning from the strongest proposals

Active Shn3 response with both checks clear. A missing result does not count as a pass. Known results. Five picks in each of four groups of held chemical families. [Source](research/treatment/current_v17/ITERATION_PLAN.md) · [Registered lists](research/rounds/2026-12-20-iteration/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Minimum Full forest | 9 / 20 | 0 |
| Covariance round 1 | 6 / 20 | 0 |
| Covariance round 2 | 6 / 20 | 0 |
| Covariance round 3 | 6 / 20 | 0 |
| Equal vote | 6 / 20 | 0 |
| Fixed examples | 6 / 20 | 0 |
| Fixed examples round 1 | 6 / 20 | 0 |
| Fixed examples round 2 | 6 / 20 | 0 |
| Fixed examples round 3 | 6 / 20 | 0 |
| Fresh | 6 / 20 | 0 |
| Fresh round 1 | 6 / 20 | 0 |
| Fresh round 2 | 6 / 20 | 0 |
| Fresh round 3 | 6 / 20 | 0 |
| Minimum First boosting | 6 / 20 | 0 |
| Minimum First forest | 6 / 20 | 0 |
| ParticleGAN | 6 / 20 | 0 |
| ParticleGAN 22 | 6 / 20 | 0 |
| ParticleGAN 251 | 6 / 20 | 0 |
| Previous component search | 6 / 20 | 0 |
| Round 1 | 6 / 20 | 0 |
| Round 2 | 6 / 20 | 0 |
| Round 3 | 6 / 20 | 0 |
| Starting winner | 6 / 20 | 0 |
| Average Full logistic | 5 / 20 | 0 |
| Covariance | 5 / 20 | 0 |
| Example mean | 5 / 20 | 0 |
| Local | 5 / 20 | 0 |
| Local round 1 | 5 / 20 | 0 |
| Local round 2 | 5 / 20 | 0 |
| Local round 3 | 5 / 20 | 0 |
| Product First forest | 5 / 20 | 0 |
| Product First logistic | 5 / 20 | 0 |
| Average First boosting | 4 / 20 | 0 |
| Average First logistic | 4 / 20 | 0 |
| Joint First logistic | 4 / 20 | 0 |
| Minimum First logistic | 4 / 20 | 0 |
| Product Full logistic | 4 / 20 | 0 |
| Product consensus | 4 / 20 | 0 |
| Average First forest | 3 / 20 | 0 |
| Average Full forest | 3 / 20 | 0 |
| Earlier ParticleGAN | 3 / 20 | 0 |
| Product First boosting | 3 / 20 | 0 |
| Product Full forest | 3 / 20 | 0 |
| Stack forest | 3 / 20 | 0 |
| Forest | 2 / 20 | 0 |
| Joint First boosting | 2 / 20 | 0 |
| Joint First forest | 2 / 20 | 0 |
| Joint Full forest | 2 / 20 | 0 |
| Minimum Full logistic | 2 / 20 | 0 |
| Readable | 2 / 20 | 0 |
| Shuffled | 2 / 20 | 0 |
| First logistic | 1 / 20 | 0 |
| Stack logistic | 1 / 20 | 0 |
| Deposited score | 0 / 20 | 0 |
| Full logistic | 0 / 20 | 0 |
| Full ridge | 0 / 20 | 0 |
| Joint Full logistic | 0 / 20 | 0 |
| Stack ridge | 0 / 20 | 0 |

### Additional placebo comparisons · CellGemma and molecule

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Historical trial lookup. First matching dose, largest additional trial per parent. Distinct clinical outcomes. This does not establish safety or benefit for an individual. [Source](research/treatment/current_v17/MULTI_PLAN.md) · [Registered lists](research/rounds/2026-12-20-more-molecule/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| CellGemma change with Compressed change | 0 / 1 | 0 |
| CellGemma change with Measured change | 0 / 1 | 0 |
| CellGemma change with ParticleGAN v21 | 0 / 1 | 0 |
| CellGemma reversal with Compressed change | 0 / 1 | 0 |
| CellGemma reversal with Measured change | 0 / 1 | 0 |
| CellGemma reversal with ParticleGAN v21 | 0 / 1 | 0 |
| Compressed change | 0 / 1 | 0 |
| Enrollment | 0 / 1 | 0 |
| Joint v17 | 0 / 1 | 0 |
| Measured change | 0 / 1 | 0 |
| Number of drugs | 0 / 1 | 0 |
| Other indications | 0 / 1 | 0 |
| ParticleGAN v21 | 0 / 1 | 0 |
| Reference abundance | 0 / 1 | 0 |
| Separate v17 | 0 / 1 | 0 |

### Additional placebo comparisons · mapped targets

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Historical trial lookup. First matching dose, largest additional trial per parent. Distinct clinical outcomes. This does not establish safety or benefit for an individual. [Source](research/treatment/current_v17/MULTI_PLAN.md) · [Registered lists](research/rounds/2026-12-20-more-target/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Enrollment | 1 / 2 | 0 |
| Compressed change | 0 / 2 | 0 |
| Joint v17 | 0 / 2 | 0 |
| Measured change | 0 / 2 | 0 |
| Number of drugs | 0 / 2 | 1 |
| Other indications | 0 / 2 | 0 |
| ParticleGAN v21 | 0 / 2 | 0 |
| Reference abundance | 0 / 2 | 0 |
| Separate v17 | 0 / 2 | 0 |

### Osteoporosis · can the warning travel to another lab?

More than 30% inhibition of a bone cell ATP signal at 2.5 µM in 48 hours. Research only. A hit identifies a warning in the assay. Train on 79 compounds. Use 20 places among 1,139 members of unrelated chemical families. [Source](research/treatment/current_v17/OSTEOBLAST_PLAN.md) · [Registered lists](research/rounds/2026-12-20-osteoblast/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Average of 6 lab scores | 13 / 20 | 0 |
| Count at 3.33 | 11 / 20 | 0 |
| Count at 10 | 10 / 20 | 0 |
| Average · No CellGemma | 6 / 20 | 0 |
| Image change | 5 / 20 | 0 |
| Average · Drug text | 4 / 20 | 0 |
| Average · All inputs | 3 / 20 | 0 |
| Average · No generated profile | 3 / 20 | 0 |
| CellGemma reference length | 3 / 20 | 0 |
| Image agreement | 3 / 20 | 0 |
| RNA ridge | 3 / 20 | 0 |
| Random search · Reference profile | 3 / 20 | 0 |
| Average · Reference profile | 2 / 20 | 0 |
| CellGemma generated length | 2 / 20 | 0 |
| CellGemma measured length | 2 / 20 | 0 |
| Original best · Drug text | 2 / 20 | 0 |
| ParticleGAN 22 · Drug text | 2 / 20 | 0 |
| Availability only | 1 / 20 | 0 |
| CellGemma generated ridge | 1 / 20 | 0 |
| CellGemma projected length | 1 / 20 | 0 |
| Example mean · All inputs | 1 / 20 | 0 |
| Example mean · Reference profile | 1 / 20 | 0 |
| Local search · No CellGemma | 1 / 20 | 0 |
| Original best · All inputs | 1 / 20 | 0 |
| Original best · No CellGemma | 1 / 20 | 0 |
| ParticleGAN 22 · All inputs | 1 / 20 | 0 |
| ParticleGAN 251 · All inputs | 1 / 20 | 0 |
| ParticleGAN 251 · No CellGemma | 1 / 20 | 0 |
| ParticleGAN · All inputs | 1 / 20 | 0 |
| ParticleGAN · Drug text | 1 / 20 | 0 |
| ParticleGAN · No CellGemma | 1 / 20 | 0 |
| CellGemma measured ridge | 0 / 20 | 0 |
| CellGemma projected ridge | 0 / 20 | 0 |
| CellGemma reference ridge | 0 / 20 | 0 |
| Chemistry neighbors | 0 / 20 | 0 |
| Chemistry only | 0 / 20 | 0 |
| Chemistry ridge | 0 / 20 | 0 |
| Example mean · Drug text | 0 / 20 | 0 |
| Example mean · No CellGemma | 0 / 20 | 0 |
| Example mean · No generated profile | 0 / 20 | 0 |
| Image ridge | 0 / 20 | 0 |
| Local search · All inputs | 0 / 20 | 0 |
| Local search · Drug text | 0 / 20 | 0 |
| Local search · No generated profile | 0 / 20 | 0 |
| Local search · Reference profile | 0 / 20 | 0 |
| Negative average · All inputs | 0 / 20 | 0 |
| Negative average · Drug text | 0 / 20 | 0 |
| Negative average · No CellGemma | 0 / 20 | 0 |
| Negative average · No generated profile | 0 / 20 | 0 |
| Negative average · Reference profile | 0 / 20 | 0 |
| Original best · No generated profile | 0 / 20 | 0 |
| Original best · Reference profile | 0 / 20 | 0 |
| ParticleGAN 22 · No CellGemma | 0 / 20 | 0 |
| ParticleGAN 22 · No generated profile | 0 / 20 | 0 |
| ParticleGAN 22 · Reference profile | 0 / 20 | 0 |
| ParticleGAN 251 · Drug text | 0 / 20 | 0 |
| ParticleGAN 251 · No generated profile | 0 / 20 | 0 |
| ParticleGAN 251 · Reference profile | 0 / 20 | 0 |
| ParticleGAN · No generated profile | 0 / 20 | 0 |
| ParticleGAN · Reference profile | 0 / 20 | 0 |
| Random order | 0 / 20 | 0 |
| Random search · All inputs | 0 / 20 | 0 |
| Random search · Drug text | 0 / 20 | 0 |
| Random search · No CellGemma | 0 / 20 | 0 |
| Random search · No generated profile | 0 / 20 | 0 |
| Ridge · All inputs | 0 / 20 | 0 |
| Ridge · Drug text | 0 / 20 | 0 |
| Ridge · No CellGemma | 0 / 20 | 0 |
| Ridge · No generated profile | 0 / 20 | 0 |
| Ridge · Reference profile | 0 / 20 | 0 |

### Low cell activity · paired ParticleGAN

Low cell activity in the earlier screen. No patient outcomes. Predict two lab measurements. Hold out chemical families and select five per group. [Source](research/treatment/current_v17/PAIRED_PLAN.md) · [Registered lists](research/rounds/2026-12-20-paired/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN v21 search | 7 / 20 | 0 |
| Ridge | 5 / 20 | 0 |
| Ridge with guard | 5 / 20 | 0 |
| Single ridge | 5 / 20 | 0 |
| Squared error 251 | 5 / 20 | 0 |
| Standalone E22 251 | 5 / 20 | 0 |
| Full single ridge | 4 / 20 | 0 |
| Input Image change | 4 / 20 | 0 |
| No generated state 251 | 4 / 20 | 0 |
| No generated state at 100 | 4 / 20 | 0 |
| ParticleGAN E22 | 4 / 20 | 0 |
| Squared error | 4 / 20 | 0 |
| Squared error 22 | 4 / 20 | 0 |
| Squared error at 100 | 4 / 20 | 0 |
| Standalone E22 22 | 4 / 20 | 0 |
| Standalone E22 at 100 | 4 / 20 | 0 |
| Input Chemistry neighbors | 3 / 20 | 0 |
| Input Chemistry ridge | 3 / 20 | 0 |
| Input Count at 10 | 3 / 20 | 0 |
| Input Count at 3.33 | 3 / 20 | 0 |
| Input Image agreement | 3 / 20 | 0 |
| Mean | 3 / 20 | 0 |
| No CellGemma at 100 | 3 / 20 | 0 |
| No generated state | 3 / 20 | 0 |
| No generated state 22 | 3 / 20 | 0 |
| ParticleGAN E22 22 | 3 / 20 | 0 |
| ParticleGAN E22 251 | 3 / 20 | 0 |
| ParticleGAN E22 at 100 | 3 / 20 | 0 |
| Standalone E22 | 3 / 20 | 0 |
| Input CellGemma generated length | 2 / 20 | 0 |
| Input CellGemma measured length | 2 / 20 | 0 |
| Input CellGemma reference length | 2 / 20 | 0 |
| Input Image ridge | 2 / 20 | 0 |
| Input RNA ridge | 2 / 20 | 0 |
| Lab average | 2 / 20 | 0 |
| No CellGemma 251 | 2 / 20 | 0 |
| Full lab average | 1 / 20 | 0 |
| Input CellGemma projected length | 1 / 20 | 0 |
| No CellGemma | 1 / 20 | 0 |
| No CellGemma 22 | 1 / 20 | 0 |
| Input CellGemma generated ridge | 0 / 20 | 0 |
| Input CellGemma measured ridge | 0 / 20 | 0 |
| Input CellGemma projected ridge | 0 / 20 | 0 |
| Input CellGemma reference ridge | 0 / 20 | 0 |

### Checking a local numerical repair

Active Shn3 response with both checks clear. The incomplete primary fits remain in the first comparison. The previous reference rows are repeated for comparison. This diagnostic adds no measurements. [Source](research/treatment/current_v17/PRECISION_PLAN.md) · [Registered lists](research/rounds/2026-12-20-precision/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Minimum Full forest | 9 / 20 | 0 |
| Covariance round 1 | 6 / 20 | 0 |
| Covariance round 2 | 6 / 20 | 0 |
| Covariance round 3 | 6 / 20 | 0 |
| Equal vote | 6 / 20 | 0 |
| Fixed examples | 6 / 20 | 0 |
| Fixed examples round 1 | 6 / 20 | 0 |
| Fixed examples round 2 | 6 / 20 | 0 |
| Fixed examples round 3 | 6 / 20 | 0 |
| Fresh | 6 / 20 | 0 |
| Fresh round 1 | 6 / 20 | 0 |
| Fresh round 2 | 6 / 20 | 0 |
| Fresh round 3 | 6 / 20 | 0 |
| Minimum First boosting | 6 / 20 | 0 |
| Minimum First forest | 6 / 20 | 0 |
| ParticleGAN | 6 / 20 | 0 |
| ParticleGAN 22 | 6 / 20 | 0 |
| ParticleGAN 251 | 6 / 20 | 0 |
| Precision fixed examples | 6 / 20 | 0 |
| Precision repair | 6 / 20 | 0 |
| Precision repair 22 | 6 / 20 | 0 |
| Precision repair 251 | 6 / 20 | 0 |
| Precision round 1 | 6 / 20 | 0 |
| Precision round 2 | 6 / 20 | 0 |
| Precision round 3 | 6 / 20 | 0 |
| Previous component search | 6 / 20 | 0 |
| Round 1 | 6 / 20 | 0 |
| Round 2 | 6 / 20 | 0 |
| Round 3 | 6 / 20 | 0 |
| Starting winner | 6 / 20 | 0 |
| Average Full logistic | 5 / 20 | 0 |
| Covariance | 5 / 20 | 0 |
| Example mean | 5 / 20 | 0 |
| Local | 5 / 20 | 0 |
| Local round 1 | 5 / 20 | 0 |
| Local round 2 | 5 / 20 | 0 |
| Local round 3 | 5 / 20 | 0 |
| Product First forest | 5 / 20 | 0 |
| Product First logistic | 5 / 20 | 0 |
| Average First boosting | 4 / 20 | 0 |
| Average First logistic | 4 / 20 | 0 |
| Joint First logistic | 4 / 20 | 0 |
| Minimum First logistic | 4 / 20 | 0 |
| Product Full logistic | 4 / 20 | 0 |
| Product consensus | 4 / 20 | 0 |
| Average First forest | 3 / 20 | 0 |
| Average Full forest | 3 / 20 | 0 |
| Earlier ParticleGAN | 3 / 20 | 0 |
| Product First boosting | 3 / 20 | 0 |
| Product Full forest | 3 / 20 | 0 |
| Stack forest | 3 / 20 | 0 |
| Forest | 2 / 20 | 0 |
| Joint First boosting | 2 / 20 | 0 |
| Joint First forest | 2 / 20 | 0 |
| Joint Full forest | 2 / 20 | 0 |
| Minimum Full logistic | 2 / 20 | 0 |
| Precision shuffled | 2 / 20 | 0 |
| Readable | 2 / 20 | 0 |
| Shuffled | 2 / 20 | 0 |
| First logistic | 1 / 20 | 0 |
| Stack logistic | 1 / 20 | 0 |
| Deposited score | 0 / 20 | 0 |
| Full logistic | 0 / 20 | 0 |
| Full ridge | 0 / 20 | 0 |
| Joint Full logistic | 0 / 20 | 0 |
| Stack ridge | 0 / 20 | 0 |

### Matched laboratory retests · Active Shn3 response with both checks clear

Active Shn3 response with both checks clear. Inconclusive stays unknown. Five per held group. Families are held out together. [Source](research/treatment/current_v17/RECHECK_FIT_PLAN.md) · [Registered lists](research/rounds/2026-12-20-recheck/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Scaled AID 1006 | 7 / 20 | 0 |
| AID 1006 | 6 / 20 | 0 |
| Published tokenizer / Forced ParticleGAN | 6 / 20 | 0 |
| Without networks / Forced ParticleGAN | 6 / 20 | 0 |
| Without structures / Fresh | 6 / 20 | 0 |
| AID 588342 | 5 / 20 | 0 |
| Forced ParticleGAN | 5 / 20 | 0 |
| Scaled AID 588342 | 5 / 20 | 0 |
| Without first / Example mean | 5 / 20 | 0 |
| Without first / ParticleGAN | 5 / 20 | 0 |
| Without first / ParticleGAN 251 | 5 / 20 | 0 |
| Without structures / Forced ParticleGAN | 5 / 20 | 0 |
| Without structures / Local | 5 / 20 | 0 |
| Without structures / ParticleGAN | 5 / 20 | 0 |
| Without structures / ParticleGAN 22 | 5 / 20 | 0 |
| Without structures / Starting winner | 5 / 20 | 0 |
| Equal vote | 4 / 20 | 0 |
| Morgan ridge | 4 / 20 | 0 |
| Pairs / Example mean | 4 / 20 | 0 |
| Pairs / Forced ParticleGAN | 4 / 20 | 0 |
| ParticleGAN 22 | 4 / 20 | 0 |
| Scaled Morgan ridge | 4 / 20 | 0 |
| Without first / Forced ParticleGAN | 4 / 20 | 0 |
| Without first / Fresh | 4 / 20 | 0 |
| Without first / Local | 4 / 20 | 0 |
| Without first / ParticleGAN 22 | 4 / 20 | 0 |
| Without first / Starting winner | 4 / 20 | 0 |
| Without networks / Example mean | 4 / 20 | 0 |
| Without networks / ParticleGAN | 4 / 20 | 0 |
| Without networks / ParticleGAN 22 | 4 / 20 | 0 |
| Without structures / ParticleGAN 251 | 4 / 20 | 0 |
| Example mean | 3 / 20 | 0 |
| Morgan neighbors | 3 / 20 | 0 |
| Pairs / Fresh | 3 / 20 | 0 |
| Pairs / Local | 3 / 20 | 0 |
| Pairs / ParticleGAN | 3 / 20 | 0 |
| Pairs / ParticleGAN 22 | 3 / 20 | 0 |
| ParticleGAN | 3 / 20 | 0 |
| ParticleGAN 251 | 3 / 20 | 0 |
| Published tokenizer / Example mean | 3 / 20 | 0 |
| Published tokenizer / Fresh | 3 / 20 | 0 |
| Published tokenizer / Local | 3 / 20 | 0 |
| Published tokenizer / ParticleGAN | 3 / 20 | 0 |
| Published tokenizer / Starting winner | 3 / 20 | 0 |
| Scaled Morgan neighbors | 3 / 20 | 0 |
| Starting winner | 3 / 20 | 0 |
| Without networks / Fresh | 3 / 20 | 0 |
| Without networks / Local | 3 / 20 | 0 |
| Without networks / ParticleGAN 251 | 3 / 20 | 0 |
| Without networks / Starting winner | 3 / 20 | 0 |
| Without structures / Example mean | 3 / 20 | 0 |
| ChemBERTa | 2 / 20 | 0 |
| Forest | 2 / 20 | 0 |
| Fresh | 2 / 20 | 0 |
| Local | 2 / 20 | 0 |
| MACCS ridge | 2 / 20 | 0 |
| Pairs / ParticleGAN 251 | 2 / 20 | 0 |
| Pairs / Starting winner | 2 / 20 | 0 |
| Published ChemBERTa | 2 / 20 | 0 |
| Published tokenizer / ParticleGAN 22 | 2 / 20 | 0 |
| Published tokenizer / ParticleGAN 251 | 2 / 20 | 0 |
| Scaled ChemBERTa | 2 / 20 | 0 |
| Scaled MACCS ridge | 2 / 20 | 0 |
| Shuffled / Forced ParticleGAN | 2 / 20 | 0 |
| Training winner | 2 / 20 | 0 |
| Without other screens / Forced ParticleGAN | 2 / 20 | 0 |
| Without other screens / Local | 2 / 20 | 0 |
| AID 1276 | 1 / 20 | 0 |
| AID 1285 | 1 / 20 | 0 |
| AID 1468 | 1 / 20 | 0 |
| AID 720511 | 1 / 20 | 0 |
| Availability | 1 / 20 | 0 |
| First logistic | 1 / 20 | 0 |
| First only / Example mean | 1 / 20 | 0 |
| First only / Forced ParticleGAN | 1 / 20 | 0 |
| First ridge | 1 / 20 | 0 |
| Negative range | 1 / 20 | 0 |
| Scaled AID 1285 | 1 / 20 | 0 |
| Scaled AID 1468 | 1 / 20 | 0 |
| Scaled AID 720511 | 1 / 20 | 0 |
| Scaled Negative range | 1 / 20 | 0 |
| Shuffled / Example mean | 1 / 20 | 0 |
| Shuffled / Fresh | 1 / 20 | 0 |
| Shuffled / Local | 1 / 20 | 0 |
| Shuffled / ParticleGAN | 1 / 20 | 0 |
| Shuffled / ParticleGAN 251 | 1 / 20 | 0 |
| Shuffled / Starting winner | 1 / 20 | 0 |
| Without other screens / Example mean | 1 / 20 | 0 |
| Without other screens / Fresh | 1 / 20 | 0 |
| Without other screens / ParticleGAN | 1 / 20 | 0 |
| Without other screens / ParticleGAN 251 | 1 / 20 | 0 |
| Without other screens / Starting winner | 1 / 20 | 0 |
| ALZ networks | 0 / 20 | 0 |
| Active fraction | 0 / 20 | 0 |
| Agreement count | 0 / 20 | 0 |
| Deposited score | 0 / 20 | 0 |
| First only / Fresh | 0 / 20 | 0 |
| First only / Local | 0 / 20 | 0 |
| First only / ParticleGAN | 0 / 20 | 0 |
| First only / ParticleGAN 22 | 0 / 20 | 0 |
| First only / ParticleGAN 251 | 0 / 20 | 0 |
| First only / Starting winner | 0 / 20 | 0 |
| Full logistic | 0 / 20 | 0 |
| Full ridge | 0 / 20 | 0 |
| Mean | 0 / 20 | 0 |
| Minimum | 0 / 20 | 0 |
| Original call | 0 / 20 | 0 |
| Scaled AID 1276 | 0 / 20 | 0 |
| Scaled ALZ networks | 0 / 20 | 0 |
| Scaled Active fraction | 0 / 20 | 0 |
| Scaled Deposited score | 0 / 20 | 0 |
| Scaled Mean | 0 / 20 | 0 |
| Scaled Minimum | 0 / 20 | 0 |
| Shuffled / ParticleGAN 22 | 0 / 20 | 0 |
| Without other screens / ParticleGAN 22 | 0 / 20 | 0 |

### Osteoporosis · which first readings justify a retest?

Above the fixed gene activity threshold on another plate. This does not establish a treatment effect. Retrospective development study. Hold out entire series and chemical families. Five choices per group, 20 in total. [Source](research/treatment/current_v17/RETEST_PLAN.md) · [Registered lists](research/rounds/2026-12-20-retest/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Compressed | 16 / 20 | 0 |
| Direct | 16 / 20 | 0 |
| Solvent | 16 / 20 | 0 |
| Without profiles / Example mean | 16 / 20 | 0 |
| Without profiles / Fresh | 16 / 20 | 0 |
| Average precision / Fresh | 15 / 20 | 0 |
| Average precision / Local | 15 / 20 | 0 |
| Average precision / ParticleGAN | 15 / 20 | 0 |
| Average precision / ParticleGAN 251 | 15 / 20 | 0 |
| Average precision / Starting winner | 15 / 20 | 0 |
| First and level | 15 / 20 | 0 |
| Forced ParticleGAN | 15 / 20 | 0 |
| Generated | 15 / 20 | 0 |
| Local | 15 / 20 | 0 |
| Ordering / Forced ParticleGAN | 15 / 20 | 0 |
| Ordering / Fresh | 15 / 20 | 0 |
| Ordering / Local | 15 / 20 | 0 |
| Ordering / ParticleGAN | 15 / 20 | 0 |
| Ordering / ParticleGAN 22 | 15 / 20 | 0 |
| Ordering / ParticleGAN 251 | 15 / 20 | 0 |
| Ordering / Starting winner | 15 / 20 | 0 |
| ParticleGAN | 15 / 20 | 0 |
| ParticleGAN 22 | 15 / 20 | 0 |
| ParticleGAN 251 | 15 / 20 | 0 |
| Without profiles / Forced ParticleGAN | 15 / 20 | 0 |
| Without profiles / Local | 15 / 20 | 0 |
| Without profiles / ParticleGAN | 15 / 20 | 0 |
| Without profiles / ParticleGAN 22 | 15 / 20 | 0 |
| Without profiles / ParticleGAN 251 | 15 / 20 | 0 |
| Without profiles / Starting winner | 15 / 20 | 0 |
| Average precision / Forced ParticleGAN | 14 / 20 | 0 |
| Average precision / ParticleGAN 22 | 14 / 20 | 0 |
| Equal vote | 14 / 20 | 0 |
| Fresh | 14 / 20 | 0 |
| Ordering / Example mean | 14 / 20 | 0 |
| RNA 1 | 14 / 20 | 0 |
| RNA event | 14 / 20 | 0 |
| Starting winner | 14 / 20 | 0 |
| Without generated / Forced ParticleGAN | 14 / 20 | 0 |
| Without generated / Fresh | 14 / 20 | 0 |
| Without generated / Local | 14 / 20 | 0 |
| Without generated / ParticleGAN | 14 / 20 | 0 |
| Without generated / ParticleGAN 22 | 14 / 20 | 0 |
| Without generated / ParticleGAN 251 | 14 / 20 | 0 |
| Without generated / Starting winner | 14 / 20 | 0 |
| Average precision / Example mean | 13 / 20 | 0 |
| RNA signs | 13 / 20 | 0 |
| Without generated / Example mean | 13 / 20 | 0 |
| Example mean | 12 / 20 | 0 |
| RNA size | 12 / 20 | 0 |
| Fitted mixture | 11 / 20 | 0 |
| RNA 0.1 | 11 / 20 | 0 |
| RNA 10 | 11 / 20 | 0 |
| RNA ranks | 10 / 20 | 0 |
| RNA quadratic | 9 / 20 | 0 |
| RNA cubic | 8 / 20 | 0 |
| RNA neighbors | 6 / 20 | 0 |
| Chemical ridge | 2 / 20 | 0 |

### Can a low reading be predicted in the same bone test?

Flag more than 30% inhibition of an osteoblast cell line ATP signal. A warning needs independent follow-up. Internal check after the external comparison. Train with separate chemical families. Five slots per group. [Source](research/treatment/current_v17/WITHIN_PLAN.md) · [Registered lists](research/rounds/2026-12-20-same-assay/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| RNA ridge | 16 / 20 | 0 |
| Count at 3.33 | 12 / 20 | 0 |
| All inputs ridge | 11 / 20 | 0 |
| Count at 10 | 11 / 20 | 0 |
| Without generated / Forced ParticleGAN | 11 / 20 | 0 |
| Without generated / Example mean | 10 / 20 | 0 |
| Without generated / Fresh | 10 / 20 | 0 |
| Without generated / ParticleGAN | 10 / 20 | 0 |
| Without generated / ParticleGAN 22 | 10 / 20 | 0 |
| Average of 16 | 9 / 20 | 0 |
| Mixture / Example mean | 9 / 20 | 0 |
| Mixture / Local | 9 / 20 | 0 |
| Signed / ParticleGAN 251 | 9 / 20 | 0 |
| Signed / Random search | 9 / 20 | 0 |
| Without CellGemma / Example mean | 9 / 20 | 0 |
| Without generated / ParticleGAN 251 | 9 / 20 | 0 |
| Without generated / Starting winner | 9 / 20 | 0 |
| Average of 6 lab scores | 8 / 20 | 0 |
| CellGemma reference ridge | 8 / 20 | 0 |
| Signed / ParticleGAN | 8 / 20 | 0 |
| Without CellGemma / Forced ParticleGAN | 8 / 20 | 0 |
| Without CellGemma / Fresh | 8 / 20 | 0 |
| Without generated / Local | 8 / 20 | 0 |
| Mixture / Forced ParticleGAN | 7 / 20 | 0 |
| Mixture / Fresh | 7 / 20 | 0 |
| Mixture / ParticleGAN | 7 / 20 | 0 |
| Mixture / ParticleGAN 22 | 7 / 20 | 0 |
| Mixture / ParticleGAN 251 | 7 / 20 | 0 |
| Mixture / Starting winner | 7 / 20 | 0 |
| Signed / Local search | 7 / 20 | 0 |
| Without CellGemma / Local | 7 / 20 | 0 |
| Without CellGemma / ParticleGAN 251 | 7 / 20 | 0 |
| Without CellGemma / Starting winner | 7 / 20 | 0 |
| CellGemma generated ridge | 6 / 20 | 0 |
| CellGemma measured ridge | 6 / 20 | 0 |
| CellGemma projected ridge | 6 / 20 | 0 |
| Chemistry ridge | 6 / 20 | 0 |
| Signed / Original best | 6 / 20 | 0 |
| Without CellGemma / ParticleGAN | 6 / 20 | 0 |
| Without CellGemma / ParticleGAN 22 | 6 / 20 | 0 |
| CellGemma reference length | 3 / 20 | 0 |
| Chemistry neighbors | 3 / 20 | 0 |
| Random order | 3 / 20 | 0 |
| Signed / Example mean | 3 / 20 | 0 |
| Signed / ParticleGAN 22 | 3 / 20 | 0 |
| Image agreement | 2 / 20 | 0 |
| Image change | 2 / 20 | 0 |
| Availability | 1 / 20 | 0 |
| CellGemma generated length | 1 / 20 | 0 |
| CellGemma measured length | 0 / 20 | 0 |
| CellGemma projected length | 0 / 20 | 0 |
| Image ridge | 0 / 20 | 0 |

### Second gene · New fractures · molecule ranking

Nominal superiority in new fractures. A test of ranking only. Larger effects, harms and replication are separate. Development comparison on previously observed trials with the same labels and budget. Do not combine panels. [Source](research/treatment/current_v17/SECOND_GENE_PLAN.md) · [Registered lists](research/rounds/2026-12-20-second-daily/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Study size | 2 / 2 | 0 |
| Alphabetical | 1 / 2 | 1 |
| Both signs · Compressed | 1 / 2 | 1 |
| Both signs · Measured | 1 / 2 | 1 |
| Both signs · ParticleGAN | 1 / 2 | 1 |
| CellGemma blood 56815 · ParticleGAN | 1 / 2 | 1 |
| CellGemma blood 56815 · complete | 1 / 2 | 1 |
| CellGemma blood 56815 · compressed | 1 / 2 | 1 |
| CellGemma blood 56815 · measured | 1 / 2 | 1 |
| CellGemma tissue and blood · ParticleGAN | 1 / 2 | 1 |
| CellGemma tissue and blood · compressed | 1 / 2 | 1 |
| CellGemma tissue and blood · measured | 1 / 2 | 1 |
| CellGemma tissue difference · ParticleGAN | 1 / 2 | 0 |
| CellGemma tissue difference · compressed | 1 / 2 | 0 |
| CellGemma tissue difference · measured | 1 / 2 | 0 |
| CellGemma tissue · ParticleGAN | 1 / 2 | 1 |
| CellGemma tissue · compressed | 1 / 2 | 1 |
| CellGemma tissue · measured | 1 / 2 | 1 |
| Compressed target | 1 / 2 | 0 |
| Even points · Compressed | 1 / 2 | 1 |
| Even points · Measured | 1 / 2 | 1 |
| Even points · ParticleGAN | 1 / 2 | 1 |
| First gene replay · Compressed | 1 / 2 | 1 |
| First gene replay · Measured | 1 / 2 | 1 |
| First gene replay · ParticleGAN | 1 / 2 | 1 |
| Measured target | 1 / 2 | 0 |
| Negative only · Compressed | 1 / 2 | 1 |
| Negative only · Measured | 1 / 2 | 1 |
| Negative only · ParticleGAN | 1 / 2 | 1 |
| Number of drugs | 1 / 2 | 0 |
| Odd points · Measured | 1 / 2 | 1 |
| Odd points · ParticleGAN | 1 / 2 | 1 |
| Other indications | 1 / 2 | 0 |
| ParticleGAN target | 1 / 2 | 0 |
| Positive only · Compressed | 1 / 2 | 1 |
| Positive only · Measured | 1 / 2 | 1 |
| Positive only · ParticleGAN | 1 / 2 | 1 |
| Reference target activity | 1 / 2 | 0 |
| Subtract reference · Compressed | 1 / 2 | 0 |
| Subtract reference · Measured | 1 / 2 | 0 |
| Subtract reference · ParticleGAN | 1 / 2 | 0 |
| Odd points · Compressed | 0 / 2 | 1 |

### Second gene · Additional placebo comparisons · CellGemma and molecule

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Development comparison on previously observed trials with the same labels and budget. Do not combine panels. [Source](research/treatment/current_v17/SECOND_GENE_PLAN.md) · [Registered lists](research/rounds/2026-12-20-second-primary/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Both signs · Compressed | 0 / 1 | 0 |
| Both signs · Measured | 0 / 1 | 0 |
| Both signs · ParticleGAN | 0 / 1 | 0 |
| CellGemma change with Compressed change | 0 / 1 | 0 |
| CellGemma change with Measured change | 0 / 1 | 0 |
| CellGemma change with ParticleGAN v21 | 0 / 1 | 0 |
| CellGemma reversal with Compressed change | 0 / 1 | 0 |
| CellGemma reversal with Measured change | 0 / 1 | 0 |
| CellGemma reversal with ParticleGAN v21 | 0 / 1 | 0 |
| Compressed change | 0 / 1 | 0 |
| Enrollment | 0 / 1 | 0 |
| Even points · Compressed | 0 / 1 | 0 |
| Even points · Measured | 0 / 1 | 0 |
| Even points · ParticleGAN | 0 / 1 | 0 |
| First gene replay · Compressed | 0 / 1 | 0 |
| First gene replay · Measured | 0 / 1 | 0 |
| First gene replay · ParticleGAN | 0 / 1 | 0 |
| Joint v17 | 0 / 1 | 0 |
| Measured change | 0 / 1 | 0 |
| Negative only · Compressed | 0 / 1 | 0 |
| Negative only · Measured | 0 / 1 | 0 |
| Negative only · ParticleGAN | 0 / 1 | 0 |
| Number of drugs | 0 / 1 | 0 |
| Odd points · Compressed | 0 / 1 | 0 |
| Odd points · Measured | 0 / 1 | 0 |
| Odd points · ParticleGAN | 0 / 1 | 0 |
| Other indications | 0 / 1 | 0 |
| ParticleGAN v21 | 0 / 1 | 0 |
| Positive only · Compressed | 0 / 1 | 0 |
| Positive only · Measured | 0 / 1 | 0 |
| Positive only · ParticleGAN | 0 / 1 | 0 |
| Reference abundance | 0 / 1 | 0 |
| Separate v17 | 0 / 1 | 0 |
| Subtract reference · Compressed | 0 / 1 | 0 |
| Subtract reference · Measured | 0 / 1 | 0 |
| Subtract reference · ParticleGAN | 0 / 1 | 0 |

### Allowing negative weights in the search

Active Shn3 response with both checks clear. A missing result earns no pass. Retrospective. Five choices per held group of chemical families. Earlier assay results were known. [Source](research/treatment/current_v17/SIGNED_PLAN.md) · [Registered lists](research/rounds/2026-12-20-signed/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Minimum Full forest | 9 / 20 | 0 |
| ParticleGAN | 8 / 20 | 0 |
| ParticleGAN 22 | 8 / 20 | 0 |
| Round 3 | 8 / 20 | 0 |
| ParticleGAN 251 | 7 / 20 | 0 |
| Covariance round 1 | 6 / 20 | 0 |
| Covariance round 2 | 6 / 20 | 0 |
| Covariance round 3 | 6 / 20 | 0 |
| Equal vote | 6 / 20 | 0 |
| Fixed examples | 6 / 20 | 0 |
| Fixed examples round 1 | 6 / 20 | 0 |
| Fixed examples round 2 | 6 / 20 | 0 |
| Fixed examples round 3 | 6 / 20 | 0 |
| Fresh | 6 / 20 | 0 |
| Fresh round 1 | 6 / 20 | 0 |
| Fresh round 2 | 6 / 20 | 0 |
| Fresh round 3 | 6 / 20 | 0 |
| Minimum First boosting | 6 / 20 | 0 |
| Minimum First forest | 6 / 20 | 0 |
| Positive Fixed examples | 6 / 20 | 0 |
| Positive Fresh | 6 / 20 | 0 |
| Positive feedback | 6 / 20 | 0 |
| Positive first round | 6 / 20 | 0 |
| Previous component search | 6 / 20 | 0 |
| Round 1 | 6 / 20 | 0 |
| Round 2 | 6 / 20 | 0 |
| Starting winner | 6 / 20 | 0 |
| Average Full logistic | 5 / 20 | 0 |
| Covariance | 5 / 20 | 0 |
| Example mean | 5 / 20 | 0 |
| Local | 5 / 20 | 0 |
| Local round 1 | 5 / 20 | 0 |
| Local round 2 | 5 / 20 | 0 |
| Local round 3 | 5 / 20 | 0 |
| Positive Covariance | 5 / 20 | 0 |
| Positive Local | 5 / 20 | 0 |
| Product First forest | 5 / 20 | 0 |
| Product First logistic | 5 / 20 | 0 |
| Average First boosting | 4 / 20 | 0 |
| Average First logistic | 4 / 20 | 0 |
| Joint First logistic | 4 / 20 | 0 |
| Minimum First logistic | 4 / 20 | 0 |
| Product Full logistic | 4 / 20 | 0 |
| Product consensus | 4 / 20 | 0 |
| Average First forest | 3 / 20 | 0 |
| Average Full forest | 3 / 20 | 0 |
| Earlier ParticleGAN | 3 / 20 | 0 |
| Product First boosting | 3 / 20 | 0 |
| Product Full forest | 3 / 20 | 0 |
| Stack forest | 3 / 20 | 0 |
| Forest | 2 / 20 | 0 |
| Joint First boosting | 2 / 20 | 0 |
| Joint First forest | 2 / 20 | 0 |
| Joint Full forest | 2 / 20 | 0 |
| Minimum Full logistic | 2 / 20 | 0 |
| Positive Shuffled | 2 / 20 | 0 |
| Readable | 2 / 20 | 0 |
| First logistic | 1 / 20 | 0 |
| Shuffled | 1 / 20 | 0 |
| Stack logistic | 1 / 20 | 0 |
| Deposited score | 0 / 20 | 0 |
| Full logistic | 0 / 20 | 0 |
| Full ridge | 0 / 20 | 0 |
| Joint Full logistic | 0 / 20 | 0 |
| Stack ridge | 0 / 20 | 0 |

### Osteoporosis · low activity in bone cells · three cell screens

Osteoporosis · low activity in bone cells. One hit means a laboratory warning that needs a tissue check. Four chemical family groups. Five picks per group. Other tissues supplied where stated. [Source](research/treatment/current_v17/THREE_FIT_PLAN.md) · [Registered lists](research/rounds/2026-12-20-three/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Count at 3.33 | 7 / 20 | 0 |
| Local states only / ParticleGAN | 7 / 20 | 0 |
| Local states only / ParticleGAN 22 | 7 / 20 | 0 |
| Local states only / ParticleGAN 251 | 7 / 20 | 0 |
| Local states only / Starting winner | 7 / 20 | 0 |
| Without other assays / Forced ParticleGAN | 7 / 20 | 0 |
| Count at 10 | 6 / 20 | 0 |
| Example mean | 6 / 20 | 0 |
| Local states only / Example mean | 6 / 20 | 0 |
| Local states only / Forced ParticleGAN | 6 / 20 | 0 |
| Local states only / Fresh | 6 / 20 | 0 |
| Local states only / Local | 6 / 20 | 0 |
| Other assays only / Example mean | 6 / 20 | 0 |
| Other assays only / Forced ParticleGAN | 6 / 20 | 0 |
| Other assays only / Fresh | 6 / 20 | 0 |
| Other assays only / Local | 6 / 20 | 0 |
| Other assays only / ParticleGAN | 6 / 20 | 0 |
| Other assays only / ParticleGAN 22 | 6 / 20 | 0 |
| Other assays only / ParticleGAN 251 | 6 / 20 | 0 |
| Other assays only / Starting winner | 6 / 20 | 0 |
| Pairs / Example mean | 6 / 20 | 0 |
| Strongest individual | 6 / 20 | 0 |
| Without CellGemma / Example mean | 6 / 20 | 0 |
| Without generated / Forced ParticleGAN | 6 / 20 | 0 |
| Without generated / ParticleGAN | 6 / 20 | 0 |
| Without generated / ParticleGAN 22 | 6 / 20 | 0 |
| Without labs / Forced ParticleGAN | 6 / 20 | 0 |
| Without labs / ParticleGAN | 6 / 20 | 0 |
| Without other assays / Fresh | 6 / 20 | 0 |
| Without other assays / Local | 6 / 20 | 0 |
| Without other assays / ParticleGAN | 6 / 20 | 0 |
| Without other assays / ParticleGAN 251 | 6 / 20 | 0 |
| Without other assays / Starting winner | 6 / 20 | 0 |
| Forced ParticleGAN | 5 / 20 | 0 |
| Fresh | 5 / 20 | 0 |
| Local | 5 / 20 | 0 |
| Pairs / Forced ParticleGAN | 5 / 20 | 0 |
| Pairs / Fresh | 5 / 20 | 0 |
| Pairs / Local | 5 / 20 | 0 |
| Pairs / ParticleGAN | 5 / 20 | 0 |
| Pairs / ParticleGAN 22 | 5 / 20 | 0 |
| Pairs / ParticleGAN 251 | 5 / 20 | 0 |
| Pairs / Starting winner | 5 / 20 | 0 |
| ParticleGAN | 5 / 20 | 0 |
| ParticleGAN 22 | 5 / 20 | 0 |
| ParticleGAN 251 | 5 / 20 | 0 |
| Without CellGemma / Forced ParticleGAN | 5 / 20 | 0 |
| Without generated / Example mean | 5 / 20 | 0 |
| Without generated / Fresh | 5 / 20 | 0 |
| Without generated / Local | 5 / 20 | 0 |
| Without generated / Starting winner | 5 / 20 | 0 |
| Without labs / ParticleGAN 22 | 5 / 20 | 0 |
| Without other assays / Example mean | 5 / 20 | 0 |
| Without other assays / ParticleGAN 22 | 5 / 20 | 0 |
| Max percentile | 4 / 20 | 0 |
| Mean vote | 4 / 20 | 0 |
| Other neuron | 4 / 20 | 0 |
| Two assay regression | 4 / 20 | 0 |
| Without CellGemma / Fresh | 4 / 20 | 0 |
| Without CellGemma / Local | 4 / 20 | 0 |
| Without CellGemma / ParticleGAN | 4 / 20 | 0 |
| Without CellGemma / ParticleGAN 22 | 4 / 20 | 0 |
| Without CellGemma / ParticleGAN 251 | 4 / 20 | 0 |
| Without CellGemma / Starting winner | 4 / 20 | 0 |
| Without generated / ParticleGAN 251 | 4 / 20 | 0 |
| Without labs / Example mean | 4 / 20 | 0 |
| Without labs / Local | 4 / 20 | 0 |
| CellGemma generated | 3 / 20 | 0 |
| CellGemma neuron generated | 3 / 20 | 0 |
| Other neuron indicator | 3 / 20 | 0 |
| Shuffled / Local | 3 / 20 | 0 |
| Shuffled / Starting winner | 3 / 20 | 0 |
| Starting winner | 3 / 20 | 0 |
| Without labs / Fresh | 3 / 20 | 0 |
| Without labs / Starting winner | 3 / 20 | 0 |
| CellGemma direct | 2 / 20 | 0 |
| CellGemma only / Example mean | 2 / 20 | 0 |
| CellGemma only / Forced ParticleGAN | 2 / 20 | 0 |
| CellGemma only / Fresh | 2 / 20 | 0 |
| CellGemma only / Local | 2 / 20 | 0 |
| CellGemma only / ParticleGAN | 2 / 20 | 0 |
| CellGemma only / ParticleGAN 22 | 2 / 20 | 0 |
| CellGemma only / ParticleGAN 251 | 2 / 20 | 0 |
| CellGemma only / Starting winner | 2 / 20 | 0 |
| CellGemma projected | 2 / 20 | 0 |
| Full regression | 2 / 20 | 0 |
| Image ridge | 2 / 20 | 0 |
| Mean percentile | 2 / 20 | 0 |
| Shuffled / Fresh | 2 / 20 | 0 |
| Shuffled / ParticleGAN 22 | 2 / 20 | 0 |
| Without labs / ParticleGAN 251 | 2 / 20 | 0 |
| Availability only | 1 / 20 | 0 |
| CellGemma reference | 1 / 20 | 0 |
| Chemistry neighbors | 1 / 20 | 0 |
| Full ridge | 1 / 20 | 0 |
| Other air | 1 / 20 | 0 |
| Other air indicator | 1 / 20 | 0 |
| Shuffled / Example mean | 1 / 20 | 0 |
| Shuffled / Forced ParticleGAN | 1 / 20 | 0 |
| Shuffled / ParticleGAN | 1 / 20 | 0 |
| CellGemma air generated | 0 / 20 | 0 |
| CellGemma bone5 | 0 / 20 | 0 |
| Chemistry ridge | 0 / 20 | 0 |
| RNA ridge | 0 / 20 | 0 |
| Regression without other assays | 0 / 20 | 0 |
| Shuffled / ParticleGAN 251 | 0 / 20 | 0 |

### Three labs · do low readings travel across tissues?

A correct warning means over 30% inhibition of an osteoblast ATP signal at 2.5 µM after 48 hours. No patient outcome. Retrospective. Five per held chemical group among the same 587 compounds, no bone outcomes for training. [Source](research/treatment/current_v17/TRANSFER_PLAN.md) · [Registered lists](research/rounds/2026-12-20-tissue-transfer/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Count at 10 | 6 / 20 | 0 |
| Count at 3.33 | 6 / 20 | 0 |
| Counts | 6 / 20 | 0 |
| Average · without CellGemma | 5 / 20 | 0 |
| Neuron ATP | 5 / 20 | 0 |
| Neuron survival | 5 / 20 | 0 |
| Airway / Average · without CellGemma | 4 / 20 | 0 |
| Average | 4 / 20 | 0 |
| Average · without generated | 4 / 20 | 0 |
| Average · without other cells | 4 / 20 | 0 |
| Neuron / Average · without either | 4 / 20 | 0 |
| Neuron / Average · without generated | 4 / 20 | 0 |
| One third on model | 4 / 20 | 0 |
| Airway / Average · without generated | 3 / 20 | 0 |
| Airway / Random search · without either | 3 / 20 | 0 |
| Average · without either | 3 / 20 | 0 |
| Neuron / Average | 3 / 20 | 0 |
| Neuron / Average · without CellGemma | 3 / 20 | 0 |
| Neuron / Average · without other cells | 3 / 20 | 0 |
| Neuron / ParticleGAN 22 · without either | 3 / 20 | 0 |
| Neuron / ParticleGAN 251 · without either | 3 / 20 | 0 |
| Neuron / ParticleGAN · without either | 3 / 20 | 0 |
| Neuron / Random search · without either | 3 / 20 | 0 |
| Neuron network | 3 / 20 | 0 |
| Ridge · without either | 3 / 20 | 0 |
| Two measurements | 3 / 20 | 0 |
| Airway / Average | 2 / 20 | 0 |
| Airway / Average · without either | 2 / 20 | 0 |
| Airway / Average · without other cells | 2 / 20 | 0 |
| Airway / ParticleGAN 22 · without other cells | 2 / 20 | 0 |
| Airway / ParticleGAN 251 · without generated | 2 / 20 | 0 |
| Airway / ParticleGAN · without other cells | 2 / 20 | 0 |
| Half on measurements | 2 / 20 | 0 |
| Neuron / Example mean · without CellGemma | 2 / 20 | 0 |
| Neuron / Example mean · without either | 2 / 20 | 0 |
| Neuron / Local search · without generated | 2 / 20 | 0 |
| Neuron / ParticleGAN | 2 / 20 | 0 |
| Neuron / ParticleGAN 22 | 2 / 20 | 0 |
| Neuron / ParticleGAN 251 | 2 / 20 | 0 |
| Neuron / Random search · without other cells | 2 / 20 | 0 |
| ParticleGAN 22 · without other cells | 2 / 20 | 0 |
| ParticleGAN 251 · without either | 2 / 20 | 0 |
| ParticleGAN 251 · without generated | 2 / 20 | 0 |
| ParticleGAN · without other cells | 2 / 20 | 0 |
| Random search · without either | 2 / 20 | 0 |
| Random search · without generated | 2 / 20 | 0 |
| Airway / Original best · without CellGemma | 1 / 20 | 0 |
| Airway / Random search | 1 / 20 | 0 |
| Airway / Reversed average | 1 / 20 | 0 |
| Airway / Reversed average · without generated | 1 / 20 | 0 |
| Airway donor 1 | 1 / 20 | 0 |
| Airway donor 2 | 1 / 20 | 0 |
| Airway growth | 1 / 20 | 0 |
| Local search · without CellGemma | 1 / 20 | 0 |
| Local search · without other cells | 1 / 20 | 0 |
| Neuron / Example mean · without generated | 1 / 20 | 0 |
| Neuron / Local search · without either | 1 / 20 | 0 |
| Neuron / Local search · without other cells | 1 / 20 | 0 |
| Neuron / Original best · without CellGemma | 1 / 20 | 0 |
| Neuron / Original best · without other cells | 1 / 20 | 0 |
| Neuron / ParticleGAN 22 · without other cells | 1 / 20 | 0 |
| Neuron / ParticleGAN 251 · without generated | 1 / 20 | 0 |
| Neuron / ParticleGAN 251 · without other cells | 1 / 20 | 0 |
| Neuron / ParticleGAN · without CellGemma | 1 / 20 | 0 |
| Neuron / ParticleGAN · without generated | 1 / 20 | 0 |
| Neuron / ParticleGAN · without other cells | 1 / 20 | 0 |
| Neuron / Random search | 1 / 20 | 0 |
| Neuron / Random search · without CellGemma | 1 / 20 | 0 |
| Neuron / Random search · without generated | 1 / 20 | 0 |
| Neuron / Ridge | 1 / 20 | 0 |
| Neuron / Ridge · without CellGemma | 1 / 20 | 0 |
| Neuron / Ridge · without either | 1 / 20 | 0 |
| Neuron / Ridge · without generated | 1 / 20 | 0 |
| Neuron / Ridge · without other cells | 1 / 20 | 0 |
| Original best · without CellGemma | 1 / 20 | 0 |
| ParticleGAN | 1 / 20 | 0 |
| ParticleGAN 22 | 1 / 20 | 0 |
| ParticleGAN 22 · without CellGemma | 1 / 20 | 0 |
| ParticleGAN 251 · without other cells | 1 / 20 | 0 |
| ParticleGAN · without CellGemma | 1 / 20 | 0 |
| ParticleGAN · without generated | 1 / 20 | 0 |
| Random search | 1 / 20 | 0 |
| Random search · without other cells | 1 / 20 | 0 |
| Reversed average | 1 / 20 | 0 |
| Reversed average · without generated | 1 / 20 | 0 |
| Reversed average · without other cells | 1 / 20 | 0 |
| Ridge | 1 / 20 | 0 |
| Ridge · without generated | 1 / 20 | 0 |
| Ridge · without other cells | 1 / 20 | 0 |
| 79 examples / Negative average · All inputs | 0 / 20 | 0 |
| 79 examples / Negative average · Reference profile | 0 / 20 | 0 |
| 79 examples / ParticleGAN · All inputs | 0 / 20 | 0 |
| 79 examples / ParticleGAN · Reference profile | 0 / 20 | 0 |
| Airway / Example mean | 0 / 20 | 0 |
| Airway / Example mean · without CellGemma | 0 / 20 | 0 |
| Airway / Example mean · without either | 0 / 20 | 0 |
| Airway / Example mean · without generated | 0 / 20 | 0 |
| Airway / Example mean · without other cells | 0 / 20 | 0 |
| Airway / Local search | 0 / 20 | 0 |
| Airway / Local search · without CellGemma | 0 / 20 | 0 |
| Airway / Local search · without either | 0 / 20 | 0 |
| Airway / Local search · without generated | 0 / 20 | 0 |
| Airway / Local search · without other cells | 0 / 20 | 0 |
| Airway / Original best | 0 / 20 | 0 |
| Airway / Original best · without either | 0 / 20 | 0 |
| Airway / Original best · without generated | 0 / 20 | 0 |
| Airway / Original best · without other cells | 0 / 20 | 0 |
| Airway / ParticleGAN | 0 / 20 | 0 |
| Airway / ParticleGAN 22 | 0 / 20 | 0 |
| Airway / ParticleGAN 22 · without CellGemma | 0 / 20 | 0 |
| Airway / ParticleGAN 22 · without either | 0 / 20 | 0 |
| Airway / ParticleGAN 22 · without generated | 0 / 20 | 0 |
| Airway / ParticleGAN 251 | 0 / 20 | 0 |
| Airway / ParticleGAN 251 · without CellGemma | 0 / 20 | 0 |
| Airway / ParticleGAN 251 · without either | 0 / 20 | 0 |
| Airway / ParticleGAN 251 · without other cells | 0 / 20 | 0 |
| Airway / ParticleGAN · without CellGemma | 0 / 20 | 0 |
| Airway / ParticleGAN · without either | 0 / 20 | 0 |
| Airway / ParticleGAN · without generated | 0 / 20 | 0 |
| Airway / Random search · without CellGemma | 0 / 20 | 0 |
| Airway / Random search · without generated | 0 / 20 | 0 |
| Airway / Random search · without other cells | 0 / 20 | 0 |
| Airway / Reversed average · without CellGemma | 0 / 20 | 0 |
| Airway / Reversed average · without either | 0 / 20 | 0 |
| Airway / Reversed average · without other cells | 0 / 20 | 0 |
| Airway / Ridge | 0 / 20 | 0 |
| Airway / Ridge · without CellGemma | 0 / 20 | 0 |
| Airway / Ridge · without either | 0 / 20 | 0 |
| Airway / Ridge · without generated | 0 / 20 | 0 |
| Airway / Ridge · without other cells | 0 / 20 | 0 |
| Example mean | 0 / 20 | 0 |
| Example mean · without CellGemma | 0 / 20 | 0 |
| Example mean · without either | 0 / 20 | 0 |
| Example mean · without generated | 0 / 20 | 0 |
| Example mean · without other cells | 0 / 20 | 0 |
| Local search | 0 / 20 | 0 |
| Local search · without either | 0 / 20 | 0 |
| Local search · without generated | 0 / 20 | 0 |
| Neuron / Example mean | 0 / 20 | 0 |
| Neuron / Example mean · without other cells | 0 / 20 | 0 |
| Neuron / Local search | 0 / 20 | 0 |
| Neuron / Local search · without CellGemma | 0 / 20 | 0 |
| Neuron / Original best | 0 / 20 | 0 |
| Neuron / Original best · without either | 0 / 20 | 0 |
| Neuron / Original best · without generated | 0 / 20 | 0 |
| Neuron / ParticleGAN 22 · without CellGemma | 0 / 20 | 0 |
| Neuron / ParticleGAN 22 · without generated | 0 / 20 | 0 |
| Neuron / ParticleGAN 251 · without CellGemma | 0 / 20 | 0 |
| Neuron / Reversed average | 0 / 20 | 0 |
| Neuron / Reversed average · without CellGemma | 0 / 20 | 0 |
| Neuron / Reversed average · without either | 0 / 20 | 0 |
| Neuron / Reversed average · without generated | 0 / 20 | 0 |
| Neuron / Reversed average · without other cells | 0 / 20 | 0 |
| Original best | 0 / 20 | 0 |
| Original best · without either | 0 / 20 | 0 |
| Original best · without generated | 0 / 20 | 0 |
| Original best · without other cells | 0 / 20 | 0 |
| ParticleGAN 22 · without either | 0 / 20 | 0 |
| ParticleGAN 22 · without generated | 0 / 20 | 0 |
| ParticleGAN 251 | 0 / 20 | 0 |
| ParticleGAN 251 · without CellGemma | 0 / 20 | 0 |
| ParticleGAN · without either | 0 / 20 | 0 |
| Random | 0 / 20 | 0 |
| Random search · without CellGemma | 0 / 20 | 0 |
| Reversed average · without CellGemma | 0 / 20 | 0 |
| Reversed average · without either | 0 / 20 | 0 |
| Ridge · without CellGemma | 0 / 20 | 0 |

### Which medicine in each of 13 trials had fewer serious reports?

An exact two-sided 95% interval below equal odds for the chosen medicine on “Hip fracture”. Retain all missing or inconclusive outcomes. Development comparison. One decision per trial. Same medicines may recur. A tie uses a slot and stays unresolved. Do not treat slots as independent treatments. [Source](research/treatment/current_v17/ADDITIONAL_PLAN.md) · [Registered lists](research/rounds/2026-12-21-additional-pairs/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 0 / 13 | 13 |
| Compressed target | 0 / 13 | 13 |
| Compressed · Both signs | 0 / 13 | 13 |
| Compressed · Even points | 0 / 13 | 13 |
| Compressed · First gene replay | 0 / 13 | 13 |
| Compressed · Negative only | 0 / 13 | 13 |
| Compressed · Odd points | 0 / 13 | 13 |
| Compressed · Positive only | 0 / 13 | 13 |
| Compressed · Subtract reference | 0 / 13 | 13 |
| Measured target | 0 / 13 | 13 |
| Measured · Both signs | 0 / 13 | 13 |
| Measured · Even points | 0 / 13 | 13 |
| Measured · First gene replay | 0 / 13 | 13 |
| Measured · Negative only | 0 / 13 | 13 |
| Measured · Odd points | 0 / 13 | 13 |
| Measured · Positive only | 0 / 13 | 13 |
| Measured · Subtract reference | 0 / 13 | 13 |
| Number of drugs | 0 / 13 | 13 |
| Other indications | 0 / 13 | 13 |
| ParticleGAN target | 0 / 13 | 13 |
| ParticleGAN · Both signs | 0 / 13 | 13 |
| ParticleGAN · Even points | 0 / 13 | 13 |
| ParticleGAN · First gene replay | 0 / 13 | 13 |
| ParticleGAN · Negative only | 0 / 13 | 13 |
| ParticleGAN · Odd points | 0 / 13 | 13 |
| ParticleGAN · Positive only | 0 / 13 | 13 |
| ParticleGAN · Subtract reference | 0 / 13 | 13 |
| Reference target activity | 0 / 13 | 13 |
| Study size | 0 / 13 | 13 |

### Testing a fifth choice by agreement

Active Shn3 response with both checks clear. A missing result earns no pass. Retrospective. Five choices per held group of chemical families. Earlier assay results were known. [Source](research/treatment/current_v17/AGREEMENT_PLAN.md) · [Registered lists](research/rounds/2026-12-21-agreement/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Minimum Full forest | 9 / 20 | 0 |
| ParticleGAN 22 | 8 / 20 | 0 |
| Round 3 | 8 / 20 | 0 |
| Signed winner | 8 / 20 | 0 |
| ParticleGAN 251 | 7 / 20 | 0 |
| Covariance round 1 | 6 / 20 | 0 |
| Covariance round 2 | 6 / 20 | 0 |
| Covariance round 3 | 6 / 20 | 0 |
| Equal vote | 6 / 20 | 0 |
| Fixed examples | 6 / 20 | 0 |
| Fixed examples points | 6 / 20 | 0 |
| Fixed examples round 1 | 6 / 20 | 0 |
| Fixed examples round 2 | 6 / 20 | 0 |
| Fixed examples round 3 | 6 / 20 | 0 |
| Fresh | 6 / 20 | 0 |
| Fresh round 1 | 6 / 20 | 0 |
| Fresh round 2 | 6 / 20 | 0 |
| Fresh round 3 | 6 / 20 | 0 |
| Initial agreement | 6 / 20 | 0 |
| Minimum First boosting | 6 / 20 | 0 |
| Minimum First forest | 6 / 20 | 0 |
| Positive Fixed examples | 6 / 20 | 0 |
| Positive Fresh | 6 / 20 | 0 |
| Positive feedback | 6 / 20 | 0 |
| Positive first round | 6 / 20 | 0 |
| Previous component search | 6 / 20 | 0 |
| Round 1 | 6 / 20 | 0 |
| Round 2 | 6 / 20 | 0 |
| Starting winner | 6 / 20 | 0 |
| Average Full logistic | 5 / 20 | 0 |
| Covariance | 5 / 20 | 0 |
| Covariance votes | 5 / 20 | 0 |
| Example mean | 5 / 20 | 0 |
| Fixed examples change | 5 / 20 | 0 |
| Fixed examples votes | 5 / 20 | 0 |
| Local | 5 / 20 | 0 |
| Local round 1 | 5 / 20 | 0 |
| Local round 2 | 5 / 20 | 0 |
| Local round 3 | 5 / 20 | 0 |
| Local votes | 5 / 20 | 0 |
| ParticleGAN | 5 / 20 | 0 |
| ParticleGAN points | 5 / 20 | 0 |
| ParticleGAN votes | 5 / 20 | 0 |
| Positive Covariance | 5 / 20 | 0 |
| Positive Local | 5 / 20 | 0 |
| Product First forest | 5 / 20 | 0 |
| Product First logistic | 5 / 20 | 0 |
| Average First boosting | 4 / 20 | 0 |
| Average First logistic | 4 / 20 | 0 |
| Covariance points | 4 / 20 | 0 |
| Fresh change | 4 / 20 | 0 |
| Fresh points | 4 / 20 | 0 |
| Joint First logistic | 4 / 20 | 0 |
| Local points | 4 / 20 | 0 |
| Minimum First logistic | 4 / 20 | 0 |
| Product Full logistic | 4 / 20 | 0 |
| Product consensus | 4 / 20 | 0 |
| Average First forest | 3 / 20 | 0 |
| Average Full forest | 3 / 20 | 0 |
| Earlier ParticleGAN | 3 / 20 | 0 |
| Fresh votes | 3 / 20 | 0 |
| Local change | 3 / 20 | 0 |
| Product First boosting | 3 / 20 | 0 |
| Product Full forest | 3 / 20 | 0 |
| Stack forest | 3 / 20 | 0 |
| Covariance change | 2 / 20 | 0 |
| Forest | 2 / 20 | 0 |
| Joint First boosting | 2 / 20 | 0 |
| Joint First forest | 2 / 20 | 0 |
| Joint Full forest | 2 / 20 | 0 |
| Minimum Full logistic | 2 / 20 | 0 |
| Positive Shuffled | 2 / 20 | 0 |
| Readable | 2 / 20 | 0 |
| Shuffled change | 2 / 20 | 0 |
| First logistic | 1 / 20 | 0 |
| Shuffled | 1 / 20 | 0 |
| Stack logistic | 1 / 20 | 0 |
| Deposited score | 0 / 20 | 0 |
| Full logistic | 0 / 20 | 0 |
| Full ridge | 0 / 20 | 0 |
| Joint Full logistic | 0 / 20 | 0 |
| Stack ridge | 0 / 20 | 0 |

### Osteoporosis · using bone-forming cells with CellGemma

Warning for low formation marker on day 14. Retrospective. Select five low formation warnings in a separate lab. Hold out related compounds. [Source](research/treatment/current_v17/FORMATION_BRIDGE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-bone-formation/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| breakdown_all | 2 / 5 | 0 |
| breakdown_best | 2 / 5 | 0 |
| Formation · reversal · ParticleGAN | 1 / 5 | 0 |
| Formation · reversal · measured | 1 / 5 | 0 |
| Formation · reversal · projected average | 1 / 5 | 0 |
| Breakdown · CellGemma · ParticleGAN | 0 / 5 | 0 |
| Breakdown · CellGemma · measured | 0 / 5 | 0 |
| Breakdown · CellGemma · projected average | 0 / 5 | 0 |
| Breakdown · reversal · ParticleGAN | 0 / 5 | 0 |
| Breakdown · reversal · measured | 0 / 5 | 0 |
| Breakdown · reversal · projected average | 0 / 5 | 0 |
| CellGemma generated | 0 / 5 | 0 |
| CellGemma measured | 0 / 5 | 0 |
| CellGemma prefix | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry + RNA | 0 / 5 | 0 |
| Combined with ParticleGAN | 0 / 5 | 0 |
| Combined with measured cells | 0 / 5 | 0 |
| Coverage | 0 / 5 | 0 |
| Denosumab | 0 / 5 | 0 |
| Disease reversal | 0 / 5 | 0 |
| Formation · CellGemma · ParticleGAN | 0 / 5 | 0 |
| Formation · CellGemma · measured | 0 / 5 | 0 |
| Formation · CellGemma · projected average | 0 / 5 | 0 |
| Lower COL1A1 | 0 / 5 | 0 |
| Lower SPP1 | 0 / 5 | 1 |
| New CellGemma · ParticleGAN | 0 / 5 | 0 |
| New CellGemma · measured | 0 / 5 | 0 |
| New CellGemma · projected average | 0 / 5 | 0 |
| New tissue · ParticleGAN | 0 / 5 | 0 |
| New tissue · measured | 0 / 5 | 0 |
| New tissue · projected average | 0 / 5 | 0 |
| ParticleGAN reversal | 0 / 5 | 0 |
| RNA | 0 / 5 | 0 |
| Reversal + Breakdown · CellGemma · ParticleGAN | 0 / 5 | 0 |
| Reversal + Breakdown · CellGemma · measured | 0 / 5 | 0 |
| Reversal + Breakdown · CellGemma · projected average | 0 / 5 | 0 |
| Reversal + Formation · CellGemma · ParticleGAN | 0 / 5 | 0 |
| Reversal + Formation · CellGemma · measured | 0 / 5 | 0 |
| Reversal + Formation · CellGemma · projected average | 0 / 5 | 0 |
| Reversal + New CellGemma · ParticleGAN | 0 / 5 | 0 |
| Reversal + New CellGemma · measured | 0 / 5 | 0 |
| Reversal + New CellGemma · projected average | 0 / 5 | 0 |
| Three neighbors | 0 / 5 | 0 |
| Tissue + Breakdown · CellGemma · ParticleGAN | 0 / 5 | 0 |
| Tissue + Breakdown · CellGemma · measured | 0 / 5 | 0 |
| Tissue + Breakdown · CellGemma · projected average | 0 / 5 | 0 |
| Tissue + Formation · CellGemma · ParticleGAN | 0 / 5 | 0 |
| Tissue + Formation · CellGemma · measured | 0 / 5 | 0 |
| Tissue + Formation · CellGemma · projected average | 0 / 5 | 0 |
| Tissue + New CellGemma · ParticleGAN | 0 / 5 | 0 |
| Tissue + New CellGemma · measured | 0 / 5 | 0 |
| Tissue + New CellGemma · projected average | 0 / 5 | 0 |
| Training mean | 0 / 5 | 1 |
| Two markers · ParticleGAN | 0 / 5 | 0 |
| Two markers · lower | 0 / 5 | 0 |
| formation_all | 0 / 5 | 1 |
| formation_best | 0 / 5 | 1 |
| formation_measured | 0 / 5 | 0 |

### Osteoporosis · learning myeloid RNA

Myeloid RNA clears the noise, plate and cell share checks in all three donors. Retrospective. Pick five in each of two held-out blocks. Remove related drugs from training. [Source](research/treatment/current_v17/CALIBRATION_PLAN.md) · [Registered lists](research/rounds/2026-12-21-calibration/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Amount | 0 / 10 | 0 |
| Chemistry | 0 / 10 | 0 |
| Chemistry + Compressed | 0 / 10 | 0 |
| Chemistry + Measured | 0 / 10 | 0 |
| Chemistry + ParticleGAN | 0 / 10 | 0 |
| Chemistry + Tissue | 0 / 10 | 0 |
| Chemistry + Vehicle | 0 / 10 | 0 |
| Fit Compressed | 0 / 10 | 0 |
| Fit Measured | 0 / 10 | 0 |
| Fit ParticleGAN | 0 / 10 | 0 |
| Fit Tissue | 0 / 10 | 0 |
| Fit Vehicle | 0 / 10 | 0 |
| Projection | 0 / 10 | 0 |
| Raw Compressed | 0 / 10 | 0 |
| Raw Measured | 0 / 10 | 0 |
| Raw ParticleGAN | 0 / 10 | 0 |
| Raw Tissue | 0 / 10 | 0 |
| Raw Vehicle | 0 / 10 | 0 |
| Shuffled training | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |
| Training mean | 0 / 10 | 0 |

### Do two control checks predict a better shortlist?

Active Shn3 response with both checks clear. Retrospective, five choices from the overlapping 12 prior-use matches. Do not add the two panels together. Single-screen results cannot establish bone function. [Source](research/treatment/current_v17/CONTROL_PLAN.md) · [Registered lists](research/rounds/2026-12-21-controls-reserved/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Covariance | 1 / 5 | 0 |
| Equal vote | 1 / 5 | 0 |
| Example mean | 1 / 5 | 0 |
| Fixed examples | 1 / 5 | 0 |
| Fresh | 1 / 5 | 0 |
| Local | 1 / 5 | 0 |
| ParticleGAN | 1 / 5 | 0 |
| Round 1 | 1 / 5 | 0 |
| Starting winner | 1 / 5 | 0 |
| Two control product | 1 / 5 | 0 |
| Weaker control | 1 / 5 | 0 |
| Deposited score | 0 / 5 | 0 |
| Previous ParticleGAN | 0 / 5 | 0 |
| Shuffled controls | 0 / 5 | 0 |
| Target alone | 0 / 5 | 0 |
| Weakest of three | 0 / 5 | 0 |

### Do two control checks predict a better shortlist?

Active Shn3 response with both checks clear. Retrospective, 20 assignments, five per family group. Do not add the two panels together. Single-screen results cannot establish bone function. [Source](research/treatment/current_v17/CONTROL_PLAN.md) · [Registered lists](research/rounds/2026-12-21-controls-screen/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Weakest of three | 9 / 20 | 0 |
| Equal vote | 7 / 20 | 0 |
| Example mean | 7 / 20 | 0 |
| Weaker control | 7 / 20 | 0 |
| Previous ParticleGAN | 6 / 20 | 0 |
| Covariance | 5 / 20 | 0 |
| Local | 5 / 20 | 0 |
| Two control product | 5 / 20 | 0 |
| Fresh | 4 / 20 | 0 |
| Fixed examples | 3 / 20 | 0 |
| ParticleGAN | 3 / 20 | 0 |
| Round 1 | 3 / 20 | 0 |
| Shuffled controls | 3 / 20 | 0 |
| Starting winner | 3 / 20 | 0 |
| Target alone | 1 / 20 | 0 |
| Deposited score | 0 / 20 | 0 |

### Longer responses · New fractures · molecule ranking

Nominal superiority in new fractures. A test of ranking only. Larger effects, harms and replication are separate. Retrospective comparison on known outcomes with frozen daily and primary panels. Do not combine panels. [Source](research/treatment/current_v17/FULL_DECODER_PLAN.md) · [Registered lists](research/rounds/2026-12-21-decoder-daily/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| 8,192 tokens · Measured · Mean vector | 2 / 2 | 0 |
| Signed presence · Compressed · Seed 61 | 2 / 2 | 0 |
| Study size | 2 / 2 | 0 |
| 1,024 tokens · Compressed | 1 / 2 | 0 |
| 1,024 tokens · Compressed · Mean vector | 1 / 2 | 0 |
| 1,024 tokens · Compressed · Seed 127 | 1 / 2 | 1 |
| 1,024 tokens · Compressed · Seed 293 | 1 / 2 | 0 |
| 1,024 tokens · Compressed · Seed 61 | 1 / 2 | 0 |
| 1,024 tokens · Measured · Seed 61 | 1 / 2 | 0 |
| 1,024 tokens · ParticleGAN | 1 / 2 | 0 |
| 1,024 tokens · ParticleGAN · Mean vector | 1 / 2 | 0 |
| 1,024 tokens · ParticleGAN · Seed 127 | 1 / 2 | 0 |
| 1,024 tokens · ParticleGAN · Seed 61 | 1 / 2 | 0 |
| 8,192 tokens · Compressed | 1 / 2 | 0 |
| 8,192 tokens · Compressed · Mean vector | 1 / 2 | 0 |
| 8,192 tokens · Compressed · Seed 127 | 1 / 2 | 0 |
| 8,192 tokens · Compressed · Seed 293 | 1 / 2 | 0 |
| 8,192 tokens · Compressed · Seed 61 | 1 / 2 | 0 |
| 8,192 tokens · Measured | 1 / 2 | 0 |
| 8,192 tokens · Measured · Seed 127 | 1 / 2 | 1 |
| 8,192 tokens · Measured · Seed 293 | 1 / 2 | 0 |
| 8,192 tokens · Measured · Seed 61 | 1 / 2 | 0 |
| 8,192 tokens · ParticleGAN | 1 / 2 | 0 |
| 8,192 tokens · ParticleGAN · Mean vector | 1 / 2 | 0 |
| 8,192 tokens · ParticleGAN · Seed 127 | 1 / 2 | 0 |
| 8,192 tokens · ParticleGAN · Seed 293 | 1 / 2 | 0 |
| 8,192 tokens · ParticleGAN · Seed 61 | 1 / 2 | 1 |
| Alphabetical | 1 / 2 | 1 |
| Both signs · Compressed | 1 / 2 | 1 |
| Both signs · Measured | 1 / 2 | 1 |
| Both signs · ParticleGAN | 1 / 2 | 1 |
| CellGemma blood 56815 · ParticleGAN | 1 / 2 | 1 |
| CellGemma blood 56815 · complete | 1 / 2 | 1 |
| CellGemma blood 56815 · compressed | 1 / 2 | 1 |
| CellGemma blood 56815 · measured | 1 / 2 | 1 |
| CellGemma tissue and blood · ParticleGAN | 1 / 2 | 1 |
| CellGemma tissue and blood · compressed | 1 / 2 | 1 |
| CellGemma tissue and blood · measured | 1 / 2 | 1 |
| CellGemma tissue difference · ParticleGAN | 1 / 2 | 0 |
| CellGemma tissue difference · compressed | 1 / 2 | 0 |
| CellGemma tissue difference · measured | 1 / 2 | 0 |
| CellGemma tissue · ParticleGAN | 1 / 2 | 1 |
| CellGemma tissue · compressed | 1 / 2 | 1 |
| CellGemma tissue · measured | 1 / 2 | 1 |
| Compressed target | 1 / 2 | 0 |
| Even points · Compressed | 1 / 2 | 1 |
| Even points · Measured | 1 / 2 | 1 |
| Even points · ParticleGAN | 1 / 2 | 1 |
| First gene replay · Compressed | 1 / 2 | 1 |
| First gene replay · Measured | 1 / 2 | 1 |
| First gene replay · ParticleGAN | 1 / 2 | 1 |
| Measured target | 1 / 2 | 0 |
| Negative only · Compressed | 1 / 2 | 1 |
| Negative only · Measured | 1 / 2 | 1 |
| Negative only · ParticleGAN | 1 / 2 | 1 |
| Number of drugs | 1 / 2 | 0 |
| Odd points · Measured | 1 / 2 | 1 |
| Odd points · ParticleGAN | 1 / 2 | 1 |
| Other indications | 1 / 2 | 0 |
| ParticleGAN target | 1 / 2 | 0 |
| Positive only · Compressed | 1 / 2 | 1 |
| Positive only · Measured | 1 / 2 | 1 |
| Positive only · ParticleGAN | 1 / 2 | 1 |
| Reference target activity | 1 / 2 | 0 |
| Signed presence · Compressed | 1 / 2 | 0 |
| Signed presence · Compressed · Mean vector | 1 / 2 | 0 |
| Signed presence · Compressed · Seed 127 | 1 / 2 | 0 |
| Signed presence · Compressed · Seed 293 | 1 / 2 | 0 |
| Signed presence · Measured · Seed 293 | 1 / 2 | 0 |
| Signed presence · ParticleGAN | 1 / 2 | 0 |
| Signed presence · ParticleGAN · Mean vector | 1 / 2 | 0 |
| Signed presence · ParticleGAN · Seed 127 | 1 / 2 | 0 |
| Signed presence · ParticleGAN · Seed 293 | 1 / 2 | 1 |
| Signed presence · ParticleGAN · Seed 61 | 1 / 2 | 0 |
| Subtract reference · Compressed | 1 / 2 | 0 |
| Subtract reference · Measured | 1 / 2 | 0 |
| Subtract reference · ParticleGAN | 1 / 2 | 0 |
| 1,024 tokens · Measured | 0 / 2 | 1 |
| 1,024 tokens · Measured · Mean vector | 0 / 2 | 1 |
| 1,024 tokens · Measured · Seed 127 | 0 / 2 | 1 |
| 1,024 tokens · Measured · Seed 293 | 0 / 2 | 1 |
| 1,024 tokens · ParticleGAN · Seed 293 | 0 / 2 | 1 |
| Odd points · Compressed | 0 / 2 | 1 |
| Signed presence · Measured | 0 / 2 | 1 |
| Signed presence · Measured · Mean vector | 0 / 2 | 1 |
| Signed presence · Measured · Seed 127 | 0 / 2 | 1 |
| Signed presence · Measured · Seed 61 | 0 / 2 | 1 |

### Longer responses · Additional placebo comparisons · CellGemma and molecule

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Retrospective comparison on known outcomes with frozen daily and primary panels. Do not combine panels. [Source](research/treatment/current_v17/FULL_DECODER_PLAN.md) · [Registered lists](research/rounds/2026-12-21-decoder-primary/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| 1,024 tokens · Compressed | 0 / 1 | 0 |
| 1,024 tokens · Compressed · Mean vector | 0 / 1 | 0 |
| 1,024 tokens · Compressed · Seed 127 | 0 / 1 | 0 |
| 1,024 tokens · Compressed · Seed 293 | 0 / 1 | 0 |
| 1,024 tokens · Compressed · Seed 61 | 0 / 1 | 0 |
| 1,024 tokens · Measured | 0 / 1 | 0 |
| 1,024 tokens · Measured · Mean vector | 0 / 1 | 0 |
| 1,024 tokens · Measured · Seed 127 | 0 / 1 | 0 |
| 1,024 tokens · Measured · Seed 293 | 0 / 1 | 0 |
| 1,024 tokens · Measured · Seed 61 | 0 / 1 | 0 |
| 1,024 tokens · ParticleGAN | 0 / 1 | 0 |
| 1,024 tokens · ParticleGAN · Mean vector | 0 / 1 | 0 |
| 1,024 tokens · ParticleGAN · Seed 127 | 0 / 1 | 0 |
| 1,024 tokens · ParticleGAN · Seed 293 | 0 / 1 | 0 |
| 1,024 tokens · ParticleGAN · Seed 61 | 0 / 1 | 0 |
| 8,192 tokens · Compressed | 0 / 1 | 0 |
| 8,192 tokens · Compressed · Mean vector | 0 / 1 | 0 |
| 8,192 tokens · Compressed · Seed 127 | 0 / 1 | 0 |
| 8,192 tokens · Compressed · Seed 293 | 0 / 1 | 0 |
| 8,192 tokens · Compressed · Seed 61 | 0 / 1 | 0 |
| 8,192 tokens · Measured | 0 / 1 | 0 |
| 8,192 tokens · Measured · Mean vector | 0 / 1 | 0 |
| 8,192 tokens · Measured · Seed 127 | 0 / 1 | 0 |
| 8,192 tokens · Measured · Seed 293 | 0 / 1 | 0 |
| 8,192 tokens · Measured · Seed 61 | 0 / 1 | 0 |
| 8,192 tokens · ParticleGAN | 0 / 1 | 0 |
| 8,192 tokens · ParticleGAN · Mean vector | 0 / 1 | 0 |
| 8,192 tokens · ParticleGAN · Seed 127 | 0 / 1 | 0 |
| 8,192 tokens · ParticleGAN · Seed 293 | 0 / 1 | 0 |
| 8,192 tokens · ParticleGAN · Seed 61 | 0 / 1 | 0 |
| Both signs · Compressed | 0 / 1 | 0 |
| Both signs · Measured | 0 / 1 | 0 |
| Both signs · ParticleGAN | 0 / 1 | 0 |
| CellGemma change with Compressed change | 0 / 1 | 0 |
| CellGemma change with Measured change | 0 / 1 | 0 |
| CellGemma change with ParticleGAN v21 | 0 / 1 | 0 |
| CellGemma reversal with Compressed change | 0 / 1 | 0 |
| CellGemma reversal with Measured change | 0 / 1 | 0 |
| CellGemma reversal with ParticleGAN v21 | 0 / 1 | 0 |
| Compressed change | 0 / 1 | 0 |
| Enrollment | 0 / 1 | 0 |
| Even points · Compressed | 0 / 1 | 0 |
| Even points · Measured | 0 / 1 | 0 |
| Even points · ParticleGAN | 0 / 1 | 0 |
| First gene replay · Compressed | 0 / 1 | 0 |
| First gene replay · Measured | 0 / 1 | 0 |
| First gene replay · ParticleGAN | 0 / 1 | 0 |
| Joint v17 | 0 / 1 | 0 |
| Measured change | 0 / 1 | 0 |
| Negative only · Compressed | 0 / 1 | 0 |
| Negative only · Measured | 0 / 1 | 0 |
| Negative only · ParticleGAN | 0 / 1 | 0 |
| Number of drugs | 0 / 1 | 0 |
| Odd points · Compressed | 0 / 1 | 0 |
| Odd points · Measured | 0 / 1 | 0 |
| Odd points · ParticleGAN | 0 / 1 | 0 |
| Other indications | 0 / 1 | 0 |
| ParticleGAN v21 | 0 / 1 | 0 |
| Positive only · Compressed | 0 / 1 | 0 |
| Positive only · Measured | 0 / 1 | 0 |
| Positive only · ParticleGAN | 0 / 1 | 0 |
| Reference abundance | 0 / 1 | 0 |
| Separate v17 | 0 / 1 | 0 |
| Signed presence · Compressed | 0 / 1 | 0 |
| Signed presence · Compressed · Mean vector | 0 / 1 | 0 |
| Signed presence · Compressed · Seed 127 | 0 / 1 | 0 |
| Signed presence · Compressed · Seed 293 | 0 / 1 | 0 |
| Signed presence · Compressed · Seed 61 | 0 / 1 | 0 |
| Signed presence · Measured | 0 / 1 | 0 |
| Signed presence · Measured · Mean vector | 0 / 1 | 0 |
| Signed presence · Measured · Seed 127 | 0 / 1 | 0 |
| Signed presence · Measured · Seed 293 | 0 / 1 | 0 |
| Signed presence · Measured · Seed 61 | 0 / 1 | 0 |
| Signed presence · ParticleGAN | 0 / 1 | 0 |
| Signed presence · ParticleGAN · Mean vector | 0 / 1 | 0 |
| Signed presence · ParticleGAN · Seed 127 | 0 / 1 | 0 |
| Signed presence · ParticleGAN · Seed 293 | 0 / 1 | 0 |
| Signed presence · ParticleGAN · Seed 61 | 0 / 1 | 0 |
| Subtract reference · Compressed | 0 / 1 | 0 |
| Subtract reference · Measured | 0 / 1 | 0 |
| Subtract reference · ParticleGAN | 0 / 1 | 0 |

### Can four inputs help ParticleGAN choose what to measure?

Active Shn3 response with both checks clear. We proposed combinations in four directions learned inside the training set. Each control had the same budget. Each method chose five compounds in each group of held-out families. [Source](research/treatment/current_v17/DIRECTIONS_PLAN.md) · [Registered lists](research/rounds/2026-12-21-directions/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Minimum Full forest | 9 / 20 | 0 |
| First four-direction round | 6 / 20 | 0 |
| Fixed examples | 6 / 20 | 0 |
| Four directions | 6 / 20 | 0 |
| Fresh | 6 / 20 | 0 |
| Local directions | 6 / 20 | 0 |
| ParticleGAN | 6 / 20 | 0 |
| ParticleGAN 0.19.1 | 6 / 20 | 0 |
| Previous component search | 6 / 20 | 0 |
| Round 1 | 6 / 20 | 0 |
| Starting winner | 6 / 20 | 0 |
| Untrained directions | 6 / 20 | 0 |
| Covariance | 5 / 20 | 0 |
| Local | 5 / 20 | 0 |
| Gaussian directions | 4 / 20 | 0 |
| Earlier ParticleGAN | 3 / 20 | 0 |
| Product Full forest | 3 / 20 | 0 |
| Shuffled directions | 3 / 20 | 0 |
| Forest | 2 / 20 | 0 |
| Joint Full forest | 2 / 20 | 0 |
| Shuffled | 2 / 20 | 0 |
| First logistic | 1 / 20 | 0 |
| Stack logistic | 1 / 20 | 0 |

### Osteoporosis · extending the search · all compounds

Day 14 upper formation reading no more than 70% of control Retrospective. Hold out whole chemical families. Compare five picks on exactly the same drugs. [Source](research/treatment/current_v17/EXPANDED_PLAN.md) · [Registered lists](research/rounds/2026-12-21-expanded-all/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Opposite | 1 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Chemistry estimates only | 0 / 5 | 0 |
| Chemistry fill | 0 / 5 | 1 |
| Estimates only | 0 / 5 | 1 |
| Forward | 0 / 5 | 0 |
| Forward + chemistry estimates only | 0 / 5 | 0 |
| Forward + chemistry fill | 0 / 5 | 0 |
| Forward + estimates only | 0 / 5 | 0 |
| Forward + first layer | 0 / 5 | 0 |
| Forward + hidden | 0 / 5 | 0 |
| Forward + hidden · compressed tissue | 0 / 5 | 0 |
| Forward + hidden · measured tissue | 0 / 5 | 0 |
| Forward + landmarks | 0 / 5 | 0 |
| Forward + opposite | 0 / 5 | 0 |
| Forward + output | 0 / 5 | 0 |
| Forward + shuffled | 0 / 5 | 0 |
| Hidden | 0 / 5 | 1 |
| Three neighbors | 0 / 5 | 0 |

### Osteoporosis · extending the search · compounds with measured RNA

Day 14 upper formation reading no more than 70% of control Retrospective. Hold out whole chemical families. Compare five picks on exactly the same drugs. [Source](research/treatment/current_v17/EXPANDED_PLAN.md) · [Registered lists](research/rounds/2026-12-21-expanded-near/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Chemistry estimates only | 1 / 5 | 1 |
| Opposite | 1 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Earlier combination | 0 / 5 | 0 |
| Estimates only | 0 / 5 | 1 |
| Forward | 0 / 5 | 0 |
| Forward + chemistry estimates only | 0 / 5 | 0 |
| Forward + estimates only | 0 / 5 | 0 |
| Forward + first layer | 0 / 5 | 0 |
| Forward + hidden | 0 / 5 | 0 |
| Forward + hidden · compressed tissue | 0 / 5 | 0 |
| Forward + hidden · measured tissue | 0 / 5 | 0 |
| Forward + landmarks | 0 / 5 | 0 |
| Forward + opposite | 0 / 5 | 0 |
| Forward + output | 0 / 5 | 0 |
| Forward + shuffled | 0 / 5 | 0 |
| Hidden | 0 / 5 | 1 |
| Three neighbors | 0 / 5 | 0 |

### Which inhaled steroid merits a closer look at bone loss?

An additional total hip density loss of at least 0.5 percentage points per year by point estimate in the specified trial. Retrospective safety screen. One choice from three inhaled steroids. A match flags a follow-up question. It does not establish fracture risk. [Source](research/treatment/current_v17/INHALER_BONE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-inhaler-bone/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Compressed · Both | 1 / 1 | 0 |
| Compressed · Breakdown | 1 / 1 | 0 |
| Compressed · Negative position | 1 / 1 | 0 |
| Compressed · Odd samples | 1 / 1 | 0 |
| Compressed · Original first position | 1 / 1 | 0 |
| Compressed · Positive position | 1 / 1 | 0 |
| Compressed · Reference subtracted | 1 / 1 | 0 |
| Measured · Both | 1 / 1 | 0 |
| Measured · Breakdown | 1 / 1 | 0 |
| Measured · Even samples | 1 / 1 | 0 |
| Measured · Formation | 1 / 1 | 0 |
| Measured · Negative position | 1 / 1 | 0 |
| Measured · Odd samples | 1 / 1 | 0 |
| Measured · Original first position | 1 / 1 | 0 |
| Measured · Positive position | 1 / 1 | 0 |
| Measured · Reference subtracted | 1 / 1 | 0 |
| ParticleGAN · Both | 1 / 1 | 0 |
| ParticleGAN · Breakdown | 1 / 1 | 0 |
| ParticleGAN · Even samples | 1 / 1 | 0 |
| ParticleGAN · Negative position | 1 / 1 | 0 |
| ParticleGAN · Odd samples | 1 / 1 | 0 |
| ParticleGAN · Original first position | 1 / 1 | 0 |
| ParticleGAN · Positive position | 1 / 1 | 0 |
| ParticleGAN · Reference subtracted | 1 / 1 | 0 |
| Compressed · Even samples | 0 / 1 | 0 |
| Compressed · Formation | 0 / 1 | 0 |
| ParticleGAN · Formation | 0 / 1 | 0 |

### Osteoporosis · reverse drug search · lab

Day 14 upper formation reading no more than 70% of control Retrospective. Same compounds and slots for each ranking, frozen before grading. [Source](research/treatment/current_v17/INVERSE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-inverse-lab/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Blank | 0 / 5 | 1 |
| Breakdown | 0 / 5 | 0 |
| Chemistry | 0 / 5 | 0 |
| Combined | 0 / 5 | 1 |
| Combined breakdown | 0 / 5 | 0 |
| Combined unscaled | 0 / 5 | 1 |
| Combined · measured | 0 / 5 | 1 |
| Combined · projected average | 0 / 5 | 1 |
| Difference | 0 / 5 | 1 |
| Forward | 0 / 5 | 0 |
| Forward · measured | 0 / 5 | 0 |
| Forward · projected average | 0 / 5 | 0 |
| Opposite | 0 / 5 | 1 |
| Reverse | 0 / 5 | 1 |
| Reverse · measured | 0 / 5 | 1 |
| Reverse · projected average | 0 / 5 | 1 |
| Three neighbors | 0 / 5 | 0 |
| Unscaled | 0 / 5 | 1 |

### Osteoporosis · reverse drug search · rna

Myeloid RNA clears the noise, plate and cell share checks in all three donors. Retrospective. Same compounds and slots for each ranking, frozen before grading. [Source](research/treatment/current_v17/INVERSE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-inverse-rna/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Blank | 0 / 10 | 0 |
| Chemistry | 0 / 10 | 0 |
| Combined | 0 / 10 | 0 |
| Combined · measured | 0 / 10 | 0 |
| Combined · projected average | 0 / 10 | 0 |
| Difference | 0 / 10 | 0 |
| Forward | 0 / 10 | 0 |
| Forward · measured | 0 / 10 | 0 |
| Forward · projected average | 0 / 10 | 0 |
| Opposite | 0 / 10 | 0 |
| Reverse | 0 / 10 | 0 |
| Reverse · measured | 0 / 10 | 0 |
| Reverse · projected average | 0 / 10 | 0 |
| Three neighbors | 0 / 10 | 0 |

### Which three of nine small molecules merit a closer look at serious event reports?

Fewer serious reports coded “Hip fracture” in at least two informative trials, with a pooled upper 95% odds ratio limit below one. Retrospective. Trials for other conditions. Unknown includes absent or inconclusive reports. A flag only merits review. Target ties use alphabetical order. [Source](research/treatment/current_v17/METABOLIC_PLAN.md) · [Registered lists](research/rounds/2026-12-21-metabolic-molecule/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 0 / 3 | 2 |
| Compressed target | 0 / 3 | 3 |
| Compressed · Both signs | 0 / 3 | 3 |
| Compressed · Even points | 0 / 3 | 3 |
| Compressed · First gene replay | 0 / 3 | 2 |
| Compressed · Negative only | 0 / 3 | 3 |
| Compressed · Odd points | 0 / 3 | 2 |
| Compressed · Positive only | 0 / 3 | 2 |
| Compressed · Subtract reference | 0 / 3 | 3 |
| Measured target | 0 / 3 | 3 |
| Measured · Both signs | 0 / 3 | 2 |
| Measured · Even points | 0 / 3 | 3 |
| Measured · First gene replay | 0 / 3 | 2 |
| Measured · Negative only | 0 / 3 | 3 |
| Measured · Odd points | 0 / 3 | 2 |
| Measured · Positive only | 0 / 3 | 2 |
| Measured · Subtract reference | 0 / 3 | 2 |
| Number of drugs | 0 / 3 | 3 |
| Other indications | 0 / 3 | 3 |
| ParticleGAN target | 0 / 3 | 3 |
| ParticleGAN · Both signs | 0 / 3 | 3 |
| ParticleGAN · Even points | 0 / 3 | 3 |
| ParticleGAN · First gene replay | 0 / 3 | 2 |
| ParticleGAN · Negative only | 0 / 3 | 3 |
| ParticleGAN · Odd points | 0 / 3 | 2 |
| ParticleGAN · Positive only | 0 / 3 | 2 |
| ParticleGAN · Subtract reference | 0 / 3 | 2 |
| Reference target activity | 0 / 3 | 2 |
| Study size | 0 / 3 | 2 |

### Which three of all 15 medicines merit a closer look at serious event reports?

Fewer serious reports coded “Hip fracture” in at least two informative trials, with a pooled upper 95% odds ratio limit below one. Retrospective. Trials for other conditions. Unknown includes absent or inconclusive reports. A flag only merits review. Target ties use alphabetical order. [Source](research/treatment/current_v17/METABOLIC_PLAN.md) · [Registered lists](research/rounds/2026-12-21-metabolic-target/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Alphabetical | 0 / 3 | 2 |
| Compressed target | 0 / 3 | 3 |
| Measured target | 0 / 3 | 3 |
| Number of drugs | 0 / 3 | 3 |
| Other indications | 0 / 3 | 1 |
| ParticleGAN target | 0 / 3 | 3 |
| Reference target activity | 0 / 3 | 2 |
| Study size | 0 / 3 | 1 |

### Equivalent notation · New fractures · molecule ranking

Nominal superiority in new fractures. A test of ranking only. Larger effects, harms and replication are separate. Sensitivity on existing outcomes. Same parents and budget. Three input strings are still one drug. The mean combines prediction vectors before scoring. [Source](research/treatment/current_v17/NOTATION_PLAN.md) · [Registered lists](research/rounds/2026-12-21-notation-daily/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Compressed · Subtract reference · A and B | 2 / 2 | 0 |
| Compressed · Subtract reference · Canonical and B | 2 / 2 | 0 |
| Compressed · Subtract reference · Mean of three | 2 / 2 | 0 |
| Compressed · Subtract reference · Rewrite B | 2 / 2 | 0 |
| Compressed · Subtract reference · Worst rank | 2 / 2 | 0 |
| Measured · Both signs · Rewrite A | 2 / 2 | 0 |
| Measured · Both signs · Worst rank | 2 / 2 | 0 |
| Measured · Negative only · Canonical and A | 2 / 2 | 0 |
| Measured · Negative only · Worst rank | 2 / 2 | 0 |
| Measured · Subtract reference · A and B | 2 / 2 | 0 |
| Measured · Subtract reference · Rewrite A | 2 / 2 | 0 |
| Measured · Subtract reference · Rewrite B | 2 / 2 | 0 |
| Measured · Subtract reference · Worst rank | 2 / 2 | 0 |
| ParticleGAN · Both signs · Rewrite A | 2 / 2 | 0 |
| ParticleGAN · Negative only · A and B | 2 / 2 | 0 |
| ParticleGAN · Negative only · Canonical and A | 2 / 2 | 0 |
| ParticleGAN · Negative only · Mean of three | 2 / 2 | 0 |
| ParticleGAN · Negative only · Rewrite A | 2 / 2 | 0 |
| ParticleGAN · Subtract reference · A and B | 2 / 2 | 0 |
| ParticleGAN · Subtract reference · Rewrite A | 2 / 2 | 0 |
| ParticleGAN · Subtract reference · Rewrite B | 2 / 2 | 0 |
| Study size | 2 / 2 | 0 |
| Compressed · Both signs · A and B | 1 / 2 | 1 |
| Compressed · Both signs · Canonical | 1 / 2 | 1 |
| Compressed · Both signs · Canonical and A | 1 / 2 | 1 |
| Compressed · Both signs · Canonical and B | 1 / 2 | 1 |
| Compressed · Both signs · Mean of three | 1 / 2 | 1 |
| Compressed · Both signs · Rewrite A | 1 / 2 | 1 |
| Compressed · Both signs · Rewrite B | 1 / 2 | 1 |
| Compressed · Both signs · Worst rank | 1 / 2 | 1 |
| Compressed · Negative only · A and B | 1 / 2 | 1 |
| Compressed · Negative only · Canonical | 1 / 2 | 1 |
| Compressed · Negative only · Canonical and A | 1 / 2 | 0 |
| Compressed · Negative only · Canonical and B | 1 / 2 | 1 |
| Compressed · Negative only · Mean of three | 1 / 2 | 1 |
| Compressed · Negative only · Rewrite A | 1 / 2 | 0 |
| Compressed · Negative only · Rewrite B | 1 / 2 | 1 |
| Compressed · Negative only · Worst rank | 1 / 2 | 1 |
| Compressed · Positive only · A and B | 1 / 2 | 1 |
| Compressed · Positive only · Canonical | 1 / 2 | 1 |
| Compressed · Positive only · Canonical and A | 1 / 2 | 1 |
| Compressed · Positive only · Canonical and B | 1 / 2 | 0 |
| Compressed · Positive only · Mean of three | 1 / 2 | 1 |
| Compressed · Positive only · Rewrite A | 1 / 2 | 1 |
| Compressed · Positive only · Rewrite B | 1 / 2 | 0 |
| Compressed · Positive only · Worst rank | 1 / 2 | 0 |
| Compressed · Subtract reference · Canonical | 1 / 2 | 0 |
| Compressed · Subtract reference · Canonical and A | 1 / 2 | 0 |
| Compressed · Subtract reference · Rewrite A | 1 / 2 | 0 |
| Measured · Both signs · A and B | 1 / 2 | 1 |
| Measured · Both signs · Canonical | 1 / 2 | 1 |
| Measured · Both signs · Canonical and A | 1 / 2 | 1 |
| Measured · Both signs · Canonical and B | 1 / 2 | 1 |
| Measured · Both signs · Mean of three | 1 / 2 | 1 |
| Measured · Both signs · Rewrite B | 1 / 2 | 1 |
| Measured · Negative only · A and B | 1 / 2 | 1 |
| Measured · Negative only · Canonical | 1 / 2 | 1 |
| Measured · Negative only · Canonical and B | 1 / 2 | 1 |
| Measured · Negative only · Mean of three | 1 / 2 | 1 |
| Measured · Negative only · Rewrite A | 1 / 2 | 0 |
| Measured · Negative only · Rewrite B | 1 / 2 | 1 |
| Measured · Positive only · A and B | 1 / 2 | 1 |
| Measured · Positive only · Canonical | 1 / 2 | 1 |
| Measured · Positive only · Canonical and A | 1 / 2 | 1 |
| Measured · Positive only · Canonical and B | 1 / 2 | 0 |
| Measured · Positive only · Mean of three | 1 / 2 | 1 |
| Measured · Positive only · Rewrite A | 1 / 2 | 1 |
| Measured · Positive only · Rewrite B | 1 / 2 | 0 |
| Measured · Positive only · Worst rank | 1 / 2 | 0 |
| Measured · Subtract reference · Canonical | 1 / 2 | 0 |
| Measured · Subtract reference · Canonical and A | 1 / 2 | 0 |
| Measured · Subtract reference · Canonical and B | 1 / 2 | 0 |
| Measured · Subtract reference · Mean of three | 1 / 2 | 0 |
| ParticleGAN · Both signs · A and B | 1 / 2 | 0 |
| ParticleGAN · Both signs · Canonical | 1 / 2 | 1 |
| ParticleGAN · Both signs · Canonical and A | 1 / 2 | 1 |
| ParticleGAN · Both signs · Canonical and B | 1 / 2 | 1 |
| ParticleGAN · Both signs · Mean of three | 1 / 2 | 1 |
| ParticleGAN · Both signs · Rewrite B | 1 / 2 | 1 |
| ParticleGAN · Both signs · Worst rank | 1 / 2 | 1 |
| ParticleGAN · Negative only · Canonical | 1 / 2 | 1 |
| ParticleGAN · Negative only · Canonical and B | 1 / 2 | 1 |
| ParticleGAN · Negative only · Rewrite B | 1 / 2 | 1 |
| ParticleGAN · Negative only · Worst rank | 1 / 2 | 1 |
| ParticleGAN · Positive only · Canonical | 1 / 2 | 1 |
| ParticleGAN · Positive only · Canonical and A | 1 / 2 | 1 |
| ParticleGAN · Positive only · Canonical and B | 1 / 2 | 0 |
| ParticleGAN · Positive only · Mean of three | 1 / 2 | 1 |
| ParticleGAN · Positive only · Rewrite A | 1 / 2 | 1 |
| ParticleGAN · Positive only · Rewrite B | 1 / 2 | 0 |
| ParticleGAN · Positive only · Worst rank | 1 / 2 | 0 |
| ParticleGAN · Subtract reference · Canonical | 1 / 2 | 0 |
| ParticleGAN · Subtract reference · Canonical and A | 1 / 2 | 0 |
| ParticleGAN · Subtract reference · Canonical and B | 1 / 2 | 0 |
| ParticleGAN · Subtract reference · Mean of three | 1 / 2 | 0 |
| ParticleGAN · Subtract reference · Worst rank | 1 / 2 | 1 |
| ParticleGAN · Positive only · A and B | 0 / 2 | 1 |

### Equivalent notation · Additional placebo comparisons · CellGemma and molecule

Favorable estimate on one specified primary measure with a two-sided P below 0.05 or a 95% interval excluding no effect. Sensitivity on existing outcomes. Same parents and budget. Three input strings are still one drug. The mean combines prediction vectors before scoring. [Source](research/treatment/current_v17/NOTATION_PLAN.md) · [Registered lists](research/rounds/2026-12-21-notation-primary/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Compressed · Both signs · A and B | 0 / 1 | 0 |
| Compressed · Both signs · Canonical | 0 / 1 | 0 |
| Compressed · Both signs · Canonical and A | 0 / 1 | 0 |
| Compressed · Both signs · Canonical and B | 0 / 1 | 0 |
| Compressed · Both signs · Mean of three | 0 / 1 | 0 |
| Compressed · Both signs · Rewrite A | 0 / 1 | 0 |
| Compressed · Both signs · Rewrite B | 0 / 1 | 0 |
| Compressed · Both signs · Worst rank | 0 / 1 | 0 |
| Compressed · Negative only · A and B | 0 / 1 | 0 |
| Compressed · Negative only · Canonical | 0 / 1 | 0 |
| Compressed · Negative only · Canonical and A | 0 / 1 | 0 |
| Compressed · Negative only · Canonical and B | 0 / 1 | 0 |
| Compressed · Negative only · Mean of three | 0 / 1 | 0 |
| Compressed · Negative only · Rewrite A | 0 / 1 | 0 |
| Compressed · Negative only · Rewrite B | 0 / 1 | 0 |
| Compressed · Negative only · Worst rank | 0 / 1 | 0 |
| Compressed · Positive only · A and B | 0 / 1 | 0 |
| Compressed · Positive only · Canonical | 0 / 1 | 0 |
| Compressed · Positive only · Canonical and A | 0 / 1 | 0 |
| Compressed · Positive only · Canonical and B | 0 / 1 | 0 |
| Compressed · Positive only · Mean of three | 0 / 1 | 0 |
| Compressed · Positive only · Rewrite A | 0 / 1 | 0 |
| Compressed · Positive only · Rewrite B | 0 / 1 | 0 |
| Compressed · Positive only · Worst rank | 0 / 1 | 0 |
| Compressed · Subtract reference · A and B | 0 / 1 | 0 |
| Compressed · Subtract reference · Canonical | 0 / 1 | 0 |
| Compressed · Subtract reference · Canonical and A | 0 / 1 | 0 |
| Compressed · Subtract reference · Canonical and B | 0 / 1 | 0 |
| Compressed · Subtract reference · Mean of three | 0 / 1 | 0 |
| Compressed · Subtract reference · Rewrite A | 0 / 1 | 0 |
| Compressed · Subtract reference · Rewrite B | 0 / 1 | 0 |
| Compressed · Subtract reference · Worst rank | 0 / 1 | 0 |
| Measured · Both signs · A and B | 0 / 1 | 0 |
| Measured · Both signs · Canonical | 0 / 1 | 0 |
| Measured · Both signs · Canonical and A | 0 / 1 | 0 |
| Measured · Both signs · Canonical and B | 0 / 1 | 0 |
| Measured · Both signs · Mean of three | 0 / 1 | 0 |
| Measured · Both signs · Rewrite A | 0 / 1 | 0 |
| Measured · Both signs · Rewrite B | 0 / 1 | 0 |
| Measured · Both signs · Worst rank | 0 / 1 | 0 |
| Measured · Negative only · A and B | 0 / 1 | 0 |
| Measured · Negative only · Canonical | 0 / 1 | 0 |
| Measured · Negative only · Canonical and A | 0 / 1 | 0 |
| Measured · Negative only · Canonical and B | 0 / 1 | 0 |
| Measured · Negative only · Mean of three | 0 / 1 | 0 |
| Measured · Negative only · Rewrite A | 0 / 1 | 0 |
| Measured · Negative only · Rewrite B | 0 / 1 | 0 |
| Measured · Negative only · Worst rank | 0 / 1 | 0 |
| Measured · Positive only · A and B | 0 / 1 | 0 |
| Measured · Positive only · Canonical | 0 / 1 | 0 |
| Measured · Positive only · Canonical and A | 0 / 1 | 0 |
| Measured · Positive only · Canonical and B | 0 / 1 | 0 |
| Measured · Positive only · Mean of three | 0 / 1 | 0 |
| Measured · Positive only · Rewrite A | 0 / 1 | 0 |
| Measured · Positive only · Rewrite B | 0 / 1 | 0 |
| Measured · Positive only · Worst rank | 0 / 1 | 0 |
| Measured · Subtract reference · A and B | 0 / 1 | 0 |
| Measured · Subtract reference · Canonical | 0 / 1 | 0 |
| Measured · Subtract reference · Canonical and A | 0 / 1 | 0 |
| Measured · Subtract reference · Canonical and B | 0 / 1 | 0 |
| Measured · Subtract reference · Mean of three | 0 / 1 | 0 |
| Measured · Subtract reference · Rewrite A | 0 / 1 | 0 |
| Measured · Subtract reference · Rewrite B | 0 / 1 | 0 |
| Measured · Subtract reference · Worst rank | 0 / 1 | 0 |
| ParticleGAN · Both signs · A and B | 0 / 1 | 0 |
| ParticleGAN · Both signs · Canonical | 0 / 1 | 0 |
| ParticleGAN · Both signs · Canonical and A | 0 / 1 | 0 |
| ParticleGAN · Both signs · Canonical and B | 0 / 1 | 0 |
| ParticleGAN · Both signs · Mean of three | 0 / 1 | 0 |
| ParticleGAN · Both signs · Rewrite A | 0 / 1 | 0 |
| ParticleGAN · Both signs · Rewrite B | 0 / 1 | 0 |
| ParticleGAN · Both signs · Worst rank | 0 / 1 | 0 |
| ParticleGAN · Negative only · A and B | 0 / 1 | 0 |
| ParticleGAN · Negative only · Canonical | 0 / 1 | 0 |
| ParticleGAN · Negative only · Canonical and A | 0 / 1 | 0 |
| ParticleGAN · Negative only · Canonical and B | 0 / 1 | 0 |
| ParticleGAN · Negative only · Mean of three | 0 / 1 | 0 |
| ParticleGAN · Negative only · Rewrite A | 0 / 1 | 0 |
| ParticleGAN · Negative only · Rewrite B | 0 / 1 | 0 |
| ParticleGAN · Negative only · Worst rank | 0 / 1 | 0 |
| ParticleGAN · Positive only · A and B | 0 / 1 | 0 |
| ParticleGAN · Positive only · Canonical | 0 / 1 | 0 |
| ParticleGAN · Positive only · Canonical and A | 0 / 1 | 0 |
| ParticleGAN · Positive only · Canonical and B | 0 / 1 | 0 |
| ParticleGAN · Positive only · Mean of three | 0 / 1 | 0 |
| ParticleGAN · Positive only · Rewrite A | 0 / 1 | 0 |
| ParticleGAN · Positive only · Rewrite B | 0 / 1 | 0 |
| ParticleGAN · Positive only · Worst rank | 0 / 1 | 0 |
| ParticleGAN · Subtract reference · A and B | 0 / 1 | 0 |
| ParticleGAN · Subtract reference · Canonical | 0 / 1 | 0 |
| ParticleGAN · Subtract reference · Canonical and A | 0 / 1 | 0 |
| ParticleGAN · Subtract reference · Canonical and B | 0 / 1 | 0 |
| ParticleGAN · Subtract reference · Mean of three | 0 / 1 | 0 |
| ParticleGAN · Subtract reference · Rewrite A | 0 / 1 | 0 |
| ParticleGAN · Subtract reference · Rewrite B | 0 / 1 | 0 |
| ParticleGAN · Subtract reference · Worst rank | 0 / 1 | 0 |
| Study size | 0 / 1 | 0 |

### Which addition to benazepril would we check for fewer hip fractures?

Fewer people with serious hip fracture reports in the same trial and an exact 95% odds interval excluding one. Retrospective. One prespecified pair. Count an unclear difference as unresolved for both arms. Other benefits and harms affect any decision. [Source](research/treatment/current_v17/PRESSURE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-pressure/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Compressed · Both | 0 / 1 | 1 |
| Compressed · Breakdown | 0 / 1 | 1 |
| Compressed · Even samples | 0 / 1 | 1 |
| Compressed · Formation | 0 / 1 | 1 |
| Compressed · Negative position | 0 / 1 | 1 |
| Compressed · Odd samples | 0 / 1 | 1 |
| Compressed · Original first position | 0 / 1 | 1 |
| Compressed · Positive position | 0 / 1 | 1 |
| Compressed · Reference subtracted | 0 / 1 | 1 |
| Measured · Both | 0 / 1 | 1 |
| Measured · Breakdown | 0 / 1 | 1 |
| Measured · Even samples | 0 / 1 | 1 |
| Measured · Formation | 0 / 1 | 1 |
| Measured · Negative position | 0 / 1 | 1 |
| Measured · Odd samples | 0 / 1 | 1 |
| Measured · Original first position | 0 / 1 | 1 |
| Measured · Positive position | 0 / 1 | 1 |
| Measured · Reference subtracted | 0 / 1 | 1 |
| ParticleGAN · Both | 0 / 1 | 1 |
| ParticleGAN · Breakdown | 0 / 1 | 1 |
| ParticleGAN · Even samples | 0 / 1 | 1 |
| ParticleGAN · Formation | 0 / 1 | 1 |
| ParticleGAN · Negative position | 0 / 1 | 1 |
| ParticleGAN · Odd samples | 0 / 1 | 1 |
| ParticleGAN · Original first position | 0 / 1 | 1 |
| ParticleGAN · Positive position | 0 / 1 | 1 |
| ParticleGAN · Reference subtracted | 0 / 1 | 1 |
| Thiazide prior | 0 / 1 | 1 |

### Which five compounds would we pick if medicines had their own slots?

Active Shn3 response with both checks clear. Retrospective. We reserved every candidate family across all groups and compared five choices per rule. Clinical and historical database matches can include experimental or withdrawn compounds. The smaller product subset and earlier search are reported separately. [Source](research/treatment/current_v17/PRIOR_USE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-prior-use/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Covariance | 1 / 5 | 0 |
| Equal vote | 1 / 5 | 0 |
| Example mean | 1 / 5 | 0 |
| Joint First boosting | 1 / 5 | 0 |
| Joint Full forest | 1 / 5 | 0 |
| Joint Full logistic | 1 / 5 | 0 |
| Minimum First logistic | 1 / 5 | 0 |
| Minimum Full logistic | 1 / 5 | 0 |
| Product First logistic | 1 / 5 | 0 |
| Product Full forest | 1 / 5 | 0 |
| Product Full logistic | 1 / 5 | 0 |
| Product consensus | 1 / 5 | 0 |
| Raw Average First logistic | 1 / 5 | 0 |
| Raw Average Full forest | 1 / 5 | 0 |
| Raw Average Full logistic | 1 / 5 | 0 |
| Raw Joint First boosting | 1 / 5 | 0 |
| Raw Joint Full forest | 1 / 5 | 0 |
| Raw Joint Full logistic | 1 / 5 | 0 |
| Raw Minimum First logistic | 1 / 5 | 0 |
| Raw Minimum Full logistic | 1 / 5 | 0 |
| Raw Product First logistic | 1 / 5 | 0 |
| Raw Product Full forest | 1 / 5 | 0 |
| Raw Product Full logistic | 1 / 5 | 0 |
| Raw Product consensus | 1 / 5 | 0 |
| Shuffled | 1 / 5 | 0 |
| Deposited score | 0 / 5 | 0 |
| Fixed examples | 0 / 5 | 0 |
| Fresh | 0 / 5 | 0 |
| Joint First forest | 0 / 5 | 0 |
| Joint First logistic | 0 / 5 | 0 |
| Local | 0 / 5 | 0 |
| Minimum First boosting | 0 / 5 | 0 |
| Minimum First forest | 0 / 5 | 0 |
| Minimum Full forest | 0 / 5 | 0 |
| ParticleGAN | 0 / 5 | 0 |
| Product First boosting | 0 / 5 | 0 |
| Product First forest | 0 / 5 | 0 |
| Raw Average First boosting | 0 / 5 | 0 |
| Raw Average First forest | 0 / 5 | 0 |
| Raw Joint First forest | 0 / 5 | 0 |
| Raw Joint First logistic | 0 / 5 | 0 |
| Raw Minimum First boosting | 0 / 5 | 0 |
| Raw Minimum First forest | 0 / 5 | 0 |
| Raw Minimum Full forest | 0 / 5 | 0 |
| Raw Product First boosting | 0 / 5 | 0 |
| Raw Product First forest | 0 / 5 | 0 |
| Round 1 | 0 / 5 | 0 |
| Starting winner | 0 / 5 | 0 |

### Does ParticleGAN 0.19.1 change which compounds we would test?

Active Shn3 response with both checks clear. We repeated the same four-round search and varied when the calculation switched precision. Shuffled controls break the training association. The same measurements are reused. [Source](research/treatment/current_v17/RIDGE_PLAN.md) · [Registered lists](research/rounds/2026-12-21-ridge/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Minimum Full forest | 9 / 20 | 0 |
| Earlier precision switch | 6 / 20 | 0 |
| ParticleGAN | 6 / 20 | 0 |
| ParticleGAN 0.19.1 | 6 / 20 | 0 |
| Precision fixed examples | 6 / 20 | 0 |
| Precision repair | 6 / 20 | 0 |
| Starting winner | 6 / 20 | 0 |
| Earlier precision switch shuffled | 2 / 20 | 0 |
| Forest | 2 / 20 | 0 |
| Joint Full forest | 2 / 20 | 0 |
| ParticleGAN 0.19.1 shuffled | 2 / 20 | 0 |
| First logistic | 1 / 20 | 0 |
| Stack logistic | 1 / 20 | 0 |

### Can other diseases help us rank drugs for fractures in osteoporosis?

A reported favorable statistical comparison for fractures in osteoporosis in the first eligible study. Larger benefits, repeat evidence and harms are separate checks. Retrospective. We chose 16 weights on the other two diseases. ParticleGAN tried to improve on 64 starting rules in 1,200 updates. The distance and precision changes are separate software checks. [Source](research/treatment/current_v17/RANK_TRANSFER_PLAN.md) · [Registered lists](research/rounds/2026-12-22-ranking-transfer/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Ridge regression | 2 / 2 | 0 |
| Trial size | 2 / 2 | 0 |
| 1,024 tokens · compressed tissue | 1 / 2 | 0 |
| 1,024 tokens · generated tissue | 1 / 2 | 0 |
| 8,192 tokens · compressed tissue | 1 / 2 | 0 |
| 8,192 tokens · generated tissue | 1 / 2 | 0 |
| 8,192 tokens · measured tissue | 1 / 2 | 0 |
| Average difference | 1 / 2 | 1 |
| Average of the top 24 | 1 / 2 | 0 |
| Best starting rule | 1 / 2 | 0 |
| Both changes | 1 / 2 | 0 |
| Both directions · compressed tissue | 1 / 2 | 1 |
| Both directions · generated tissue | 1 / 2 | 1 |
| Both directions · measured tissue | 1 / 2 | 1 |
| Equal weights | 1 / 2 | 0 |
| First position minus reference on generated tissue | 1 / 2 | 0 |
| First position · compressed tissue | 1 / 2 | 1 |
| First position · generated tissue | 1 / 2 | 1 |
| First position · measured tissue | 1 / 2 | 1 |
| Initial distance change | 1 / 2 | 0 |
| ParticleGAN 0.19.1 | 1 / 2 | 0 |
| Precision change | 1 / 2 | 0 |
| Random proposals | 1 / 2 | 0 |
| Small changes to the best 24 | 1 / 2 | 0 |
| Target · compressed tissue | 1 / 2 | 0 |
| Target · generated tissue | 1 / 2 | 0 |
| Target · measured tissue | 1 / 2 | 0 |
| 1,024 tokens · measured tissue | 0 / 2 | 1 |

### Can a wider search improve our picks for fractures in osteoporosis?

A favorable statistical comparison for fractures in osteoporosis in the largest eligible study after the updated review. We check repeat results and harms separately. Retrospective. We gave ParticleGAN the same 24 examples under four settings. Only complete pairs at 1,200 updates on the published release appear here. The effect size and software checks are separate. [Source](research/treatment/current_v17/PREFERENCE_PLAN.md) · [Registered lists](research/rounds/2026-12-22-search-diversity/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| Ridge regression | 2 / 2 | 0 |
| Trial size | 2 / 2 | 0 |
| 1,024 tokens · compressed tissue | 1 / 2 | 0 |
| 1,024 tokens · generated tissue | 1 / 2 | 0 |
| 8,192 tokens · compressed tissue | 1 / 2 | 0 |
| 8,192 tokens · generated tissue | 1 / 2 | 0 |
| 8,192 tokens · measured tissue | 1 / 2 | 0 |
| Alzheimer’s settings | 1 / 2 | 0 |
| Alzheimer’s settings with bounded outputs | 1 / 2 | 0 |
| Average difference | 1 / 2 | 1 |
| Average of the top 24 | 1 / 2 | 0 |
| Best starting rule | 1 / 2 | 0 |
| Both directions · compressed tissue | 1 / 2 | 1 |
| Both directions · generated tissue | 1 / 2 | 1 |
| Both directions · measured tissue | 1 / 2 | 1 |
| Controller | 1 / 2 | 0 |
| Controller with linear outputs | 1 / 2 | 0 |
| Equal weights | 1 / 2 | 0 |
| First position minus reference on generated tissue | 1 / 2 | 0 |
| First position · compressed tissue | 1 / 2 | 1 |
| First position · generated tissue | 1 / 2 | 1 |
| First position · measured tissue | 1 / 2 | 1 |
| Random proposals | 1 / 2 | 0 |
| Small changes to the best 24 | 1 / 2 | 0 |
| Target · compressed tissue | 1 / 2 | 0 |
| Target · generated tissue | 1 / 2 | 0 |
| Target · measured tissue | 1 / 2 | 0 |
| 1,024 tokens · measured tissue | 0 / 2 | 1 |

### Did population simulation identify more lab results for osteoporosis? Blood peak subset

Membership in the reported follow-up list from a mouse bone formation screen at 10 µM. Unlisted drugs lack individual activity measurements. Retrospective comparison of 12 listed medicines. The first lists used predicted RNA. The diagnostic lists used recorded drug RNA. The exposure subset uses an estimated blood peak. Tissue levels remain unknown. [Source](research/treatment/simulation/PLAN.md) · [Registered lists](research/rounds/2026-12-24-simulation-peak/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN · predicted RNA | 0 / 3 | 0 |
| Observed mean · predicted RNA | 0 / 3 | 0 |
| Observed population · predicted RNA | 0 / 3 | 0 |
| Projected population · predicted RNA | 0 / 3 | 0 |
| ParticleGAN mean · predicted RNA | 0 / 3 | 0 |
| Three neighbors and observed mean · predicted RNA | 0 / 3 | 0 |
| Opposite step in ParticleGAN · predicted RNA | 0 / 3 | 0 |
| ParticleGAN · measured RNA | 0 / 3 | 0 |
| Observed mean · measured RNA | 0 / 3 | 0 |
| Observed population · measured RNA | 0 / 3 | 0 |
| Projected population · measured RNA | 0 / 3 | 0 |
| ParticleGAN mean · measured RNA | 0 / 3 | 0 |
| Opposite step in ParticleGAN · measured RNA | 0 / 3 | 0 |

### Did population simulation identify more lab results for osteoporosis?

Membership in the reported follow-up list from a mouse bone formation screen at 10 µM. Unlisted drugs lack individual activity measurements. Retrospective comparison of 76 listed medicines. The first lists used predicted RNA. The diagnostic lists used recorded drug RNA. [Source](research/treatment/simulation/PLAN.md) · [Registered lists](research/rounds/2026-12-24-simulation-screen/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN · measured RNA | 1 / 5 | 0 |
| Observed mean · measured RNA | 1 / 5 | 0 |
| Observed population · measured RNA | 1 / 5 | 0 |
| Projected population · measured RNA | 1 / 5 | 0 |
| ParticleGAN mean · measured RNA | 1 / 5 | 0 |
| ParticleGAN · predicted RNA | 0 / 5 | 0 |
| Observed mean · predicted RNA | 0 / 5 | 0 |
| Observed population · predicted RNA | 0 / 5 | 0 |
| Projected population · predicted RNA | 0 / 5 | 0 |
| ParticleGAN mean · predicted RNA | 0 / 5 | 0 |
| Three neighbors and observed mean · predicted RNA | 0 / 5 | 0 |
| Opposite step in ParticleGAN · predicted RNA | 0 / 5 | 0 |
| Opposite step in ParticleGAN · measured RNA | 0 / 5 | 0 |

### Did gene activity point the same way at two concentrations for osteoporosis?

Agreement of the two drug responses with each other and with the external tissue reference. Retrospective. Pick three from 161 medicines using only the higher concentration. The other concentration and growth warnings were checked separately. [Source](research/treatment/simulation/LEVEL_PLAN.md) · [Registered lists](research/rounds/2026-12-24-simulation-two-levels/picks.json)

| Ranking method | Passed / picks | Unresolved |
| --- | ---: | ---: |
| ParticleGAN | 0 / 3 | 0 |
| Observed mean | 0 / 3 | 0 |
| Projected population | 0 / 3 | 0 |
| Opposite step in ParticleGAN | 0 / 3 | 0 |

<!-- end follow-ups -->

## Evidence and reproduction

### Can low-cost medicines prevent another fracture?

**About four to five fewer people per 100 had a new clinical fracture** in two high-risk groups. One trial tested oral alendronate after a spine fracture. The other tested infused zoledronic acid after hip fracture repair. Each compared treatment with placebo.

[Compare the two high-risk groups](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html) · [View the chart](docs/clinical-fractures.svg) · [Sources and limitations](research/treatment/evidence_update/README.md)

Run `python3 -B research/build.py --check` from the repository root to verify the scored round and report. The JSON includes each selected identity, outcome and input hash. [Machine-readable leaderboard](docs/leaderboard.json) · [Round adapter](research/round.py) · [How to score the next round](research/PROTOCOL.md#replay-or-open-a-round)

[Full catalogue study](results/catalog_screen/REPORT.md) · [Trained networks](STATUS.md#trained-networks) · [Reproduce the underlying screens](STUDY_GUIDE.md#searching-approved-drugs)
