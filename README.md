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

<!-- end overview -->

24 December 2026 · [Simulation and code](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html) · [All three studies](https://difflabai.github.io/copd-perturb-gan/findings.html) · [Full report](https://difflabai.github.io/osteoporosis-perturb-gan/) · [Look up a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Study guide](STUDY_GUIDE.md)

<!-- treatment guide -->

## What else we checked

### A comparison with group averages

Five of the six medicines also moved closer with group averages. The exception was penicillin V. The only two ParticleGAN runs in which it moved closer at both levels used the same training samples. Duvelisib was the only one of the six to match the separate gene pattern check. [See the comparisons](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#checks)

### A separate test of 76 medicines

We also modeled cells that form bone. The first five picks missed leflunomide, the only medicine on an earlier mouse study’s follow-up list. Using measured gene responses moved it from 10th to 2nd. A simple average also placed it second. [See the first list](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#shortlist) · [Follow leflunomide](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#misses)

### What’s still open?

Would cells remove less bone while new bone still forms? We would measure breakdown and mineral deposits alongside survival. Fewer living cells could also explain a drop in breakdown. [What we would measure](research/treatment/simulation/README.md#next-test)

<!-- end treatment guide -->

<details>
<summary>Earlier drug comparisons and model results</summary>

[Previous comparison in patients](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html)

## Earlier clinical plan

### What we’d check next

Who can finish treatment? The **tablet** has rules about food and timing. An **infusion** requires a clinic visit. Both choices depend on kidney function. [Check the practical limits](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html#what-could-change-the-choice)

### What could change the decision?

We’d look for fewer fractures and better mobility with tolerable side effects among people eligible for both options. Lower cost alone cannot settle the choice. [See what the prices cover](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/ACCESS.md)

### Did the model help?

The fracture counts came from patients. In an earlier prediction test, hip bone density alone beat **ParticleGAN and Google’s CellGemma** for 6 of 9 drugs. [Check our predictions](research/treatment/current_v17/MOLECULE_FORECAST.md)

## Zoledronic acid helped in all three trials we matched.

**About 3 to 6 fewer people in 100 had a new spine fracture on X-ray** over two years compared with placebo. Our first ranking of four drugs missed zoledronic acid. Giving more weight to the size of the benefit put it first.

**We matched results in men, women and a mostly female group in Japan.** One trial found more serious heart rhythm problems. A simple estimate beat ParticleGAN. [Check the scans, harms and forecasts](research/treatment/current_v17/MATCHED_EVIDENCE.md)

![Over two years, about 3.3 fewer men per 100, 5.5 fewer women per 100 and 5.8 fewer people per 100 in Japan had a new spine fracture on X-ray with zoledronic acid. All three intervals favor treatment.](docs/same-question.svg)

## Could we predict the drop in spine fractures?

**We came close for teriparatide and denosumab.** Drug targets took us from 12 to all 14 comparisons. Hip density alone did just as well for these two and won overall after we removed one discontinued drug and trained again. [See the fracture rates and the failed retest](research/treatment/current_v17/TARGET_FORECAST.md)

![Lower spine fracture odds. Teriparatide forecast 70.9%, revised 69.7%, observed 71%. Denosumab forecast 71.5%, revised 70.3%, observed 69%.](docs/target-forecast.svg)

## Did a blood pressure medicine help prevent fractures?

**We couldn’t confirm fewer fractures.** Comparing people on the same other blood pressure medicines gave us nine usable comparisons, up from six. We saw higher hip density with hydrochlorothiazide and with valsartan than with amlodipine. Our model had picked amlodipine both times. People taking valsartan also reported less new trouble with stairs. We couldn’t confirm a difference in walking. [See the scans, fractures and mobility results](research/treatment/current_v17/BLOOD_PRESSURE.md)

![We could compare nine pairs for fractures and ten for hip density. Two density differences passed the checks. No fracture comparison did.](docs/blood-pressure.svg)

## We found more hip fractures under other names.

**We still can’t say which drug prevents more broken hips.** Looking for fractures at the neck of the thigh bone helped us compare eight trials, up from three. The largest comparison favored linagliptin over glimepiride. A smaller one went the other way. [Check the 30 trials](research/treatment/current_v17/MATCHED_REPORTS.md)

![Of 18 drug pairs, six had a lower rate of serious hip fracture reports on one drug. Changing one case could change all six results, one pair at a time.](docs/matched-reports.svg)

## Did the cell scores alone pick zoledronic acid?

The same ParticleGAN settings we used for Alzheimer’s moved zoledronic acid from third to fourth. The two biggest trials would have kept it. One of those trials also highlights a stroke concern with a different drug. [See all five rankings](research/treatment/current_v17/FORMULATION_CHECK.md)

## What happened in the two head-to-head trials?

**We missed the better drug in both fracture trials.** Our model picked **risedronate** in one trial and **alendronate** in another. In both, fewer people on **teriparatide** had a new spine fracture on scans. We found no new use for a drug.

**ParticleGAN** learned from cells that break down bone. We repeated the test with cells that build bone. **Both picks changed to teriparatide.** A simple average made the same switch. We already knew the trial results, so we can’t count these as new wins. [Compare the two trials](research/treatment/current_v17/COMPARATORS.md)

![ParticleGAN chose the drug with more new spine fractures in both trials. The rates were 12.0% with risedronate versus 5.4% with teriparatide and 7.7% with alendronate versus 1.7% with teriparatide.](docs/comparators.svg)

## Did adverse events lead more people to leave?

**Possibly with teriparatide.** More people left after an adverse event in both trials, but chance could explain either gap. We also checked two other fracture trials. With abaloparatide, about **four more people in 100** left for this reason than on placebo. [Compare benefits and reasons for leaving](research/treatment/current_v17/COMPLETION.md).

![Adverse-event exits per 100. For teriparatide we estimate 1.2 more than risedronate and 5.6 more than alendronate. Against placebo, abaloparatide had 4.35 more and romosozumab had virtually no difference.](docs/completion.svg)

## Did the new search pick zoledronic acid?

**No. It ranked third for two places.** In a separate test of four drugs, ParticleGAN kept both starting picks. Odanacatib reduced fractures but increased strokes. Risedronate’s result was uncertain. We also checked a vitamin K1 trial. A single unreported first fracture could erase the smallest apparent benefit. [Compare all four and check the vitamin K1 counts](research/treatment/current_v17/RANK_TRANSFER.md). [Counting the size of the benefit](research/treatment/current_v17/PREFERENCES.md) moved zoledronic acid to first and dropped odanacatib. The change came from the starting rule.

![Odanacatib and risedronate stayed first and second. Zoledronic acid, which reduced spine fractures, stayed third. Vitamin K1 stayed fourth and its result remains unclear.](docs/rank-transfer.svg)

## Did the weekly tablet prevent more fractures?

**We couldn’t tell.** We checked fracture counts behind the scan results. More women gained spine density on weekly risedronate after breakfast than on the daily tablet before breakfast. The gap was uncertain. **Two women in each group** had a new spine fracture at one year. ParticleGAN got the direction right on nine density comparisons, but a simple curve came closer on size. [Check the schedules and fractures](research/treatment/current_v17/RESPONDERS.md).

![For weekly versus daily risedronate, 87.4% versus 81.5% gained spine density at the one-year endpoint. New spine fractures affected two women in each group. The two-year counts were two versus five.](docs/response.svg)

## Did hip density predict fewer spine fractures?

**Yes, in one more trial.** We kept denosumab out of training. Given the hip result and the placebo fracture rate, ParticleGAN predicted **1.62%** with denosumab. Similar trials suggested **1.59%**. [X-rays showed 1.47%](research/treatment/current_v17/OUTSIDE.md) in men on hormone therapy for prostate cancer. Both estimates came close. This is an established use. **Could the cell model help?** We tested nine medicines by leaving out each drug class in turn. Combining ParticleGAN and CellGemma underestimated the benefit of zoledronic acid. [Hip density alone was more accurate](research/treatment/current_v17/MOLECULE_FORECAST.md).

![By year three, 3.86% on placebo had a new spine fracture. With denosumab, ParticleGAN predicted 1.62%, similar trials predicted 1.59% and X-rays showed 1.47%.](docs/outside.svg)

## Did the inhaler we flagged lead to more fractures?

**We couldn’t show an increase.** In a large COPD trial, **2.1%** of people in each group had a fracture over one year. ParticleGAN and CellGemma flagged budesonide. [Rewriting the same number](research/treatment/current_v17/INHALER_PLASMA.md) moved the flag to another inhaler. [Why the hip scans still matter](research/treatment/current_v17/INHALER_BONE.md)

![Budesonide was flagged in 39 of 343 ways of writing the same three drugs. In ETHOS, 46 of 2,144 people with budesonide and 44 of 2,125 without it had a fracture.](docs/inhaler-bone.svg)

## Can diabetes medicines prevent broken hips?

The direct trial of **empagliflozin** and sitagliptin gave no hip fracture count. A difference on stairs depended heavily on a few survey reports. [See the 11 trials and the stair check](research/treatment/current_v17/DIABETES_CHOICE.md) · [Check the earlier low blood sugar comparison](research/treatment/current_v17/METABOLIC.md)

![Only one trial listed hip fractures. One person on canagliflozin and none on sitagliptin had one. There was no hip fracture count for empagliflozin versus sitagliptin.](docs/diabetes-choice.svg)

## Can the model recognize a real drug response?

Only sometimes. In 30 women, a score using six genes picked up the expected difference between denosumab and placebo in **93% of comparisons**. A simple score got **92%**. The six genes gave no clear answer in a separate study of estradiol. [See both tests](research/treatment/current_v17/FORMATION.md)

**Adding the cell model made fracture forecasts worse for 8 of 9 drugs.** Once we had the change in hip density, using CellGemma and ParticleGAN to model bone formation and breakdown raised average error by 10%. [Which forecasts changed?](research/treatment/current_v17/HIP_FORECAST.md)

**Zoledronic acid went from third to first** when we read more of CellGemma’s answer. It reduced spine fractures in a trial in men. Removing genes that the model said both rose and fell knocked it out of the top two. [Compare all four drugs](research/treatment/current_v17/FULL_DECODER.md) Another pick, **odanacatib**, raised stroke risk. [Earlier choices](research/treatment/current_v17/SECOND_GENE.md) · [Safety](research/treatment/current_v17/EVERYDAY.md)

[Open the report](https://difflabai.github.io/osteoporosis-perturb-gan/) · [Look up 329 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Compare the three searches](https://difflabai.github.io/copd-perturb-gan/searches/)

</details>

## Did the lab screen find a lead?

**No reliable lab lead. The growth tests disagreed.** Of **329 medicines**, 160 fell short and 168 lacked enough data. **Azacitidine** looked promising in one test, but cells grew poorly in two others. We’d set it aside.

<details>
<summary>How we checked the lab results</summary>

![Osteoporosis. Of 329 medicines, 1 depends on the study, 160 fell short and 168 had too little data.](docs/decision.svg)

We also found enough repeat tests for 161 drugs, up from 120. Only pralatrexate changed gene activity consistently at both levels. Growth tests raised concerns. [Which bone tests repeated?](research/treatment/current_v17/PLATES.md) [Earlier bortezomib check](research/treatment/clinical_overlap/README.md)

<details>
<summary>What did the two lab checks measure?</summary>

1. **Gene activity.** Did the drug counter the changes in gene activity seen as cells that break down bone mature? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

We checked medicines listed in the US or Canada. We needed two reliable lab readings within the estimated blood range. The lower level had to be at most half the higher one. These lab tests can’t establish a benefit to patients. Drug levels in blood can differ from those in bone. [How we compared medicines](research/treatment/exposure_gaps/PLAN.md)


[Find missing tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=all&disease=osteo) · [Compare all three diseases](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 5 osteoporosis plans for missing tests](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits&disease=osteo)

</details>

**Atenolol fell short at both concentrations.** A separate trial of 420 women found an early advantage in hip density that was no longer clear at two years. [Compare our predictions with the measurements](research/treatment/missing_reports/README.md)

</details>

## What did ParticleGAN add?

**ParticleGAN 0.19.1 reproduced all 22 current fits.** For donors left out of training, the default model had 7.1% more error than a simple average when predicting the difference between bone cell groups. [What we fixed](research/treatment/current_v17/LABELS.md) · [See the errors and repeat the training](research/treatment/current_v17/RELEASE.md#run-the-current-training-comparison) The tissue profiles from ParticleGAN 0.19.0 matched exactly.

<details>
<summary>Compare the model tests and all earlier rankings</summary>

**The latest release fixed the crash and kept all 20 picks.** With every training family available, 6 passed all three bone lab tests. A simpler rule found 9. [Check the ParticleGAN 0.19.1 replay](research/treatment/current_v17/RIDGE.md)

**The type of cell changed both picks.** ParticleGAN and a simple average agreed in both cell types. We couldn’t test CellGemma on these two pairs because its small molecule list left out teriparatide. [Which drugs could we compare?](research/treatment/current_v17/COMPARATORS.md)

**The model learned something about the drugs, but couldn’t pick a winner.** Training on more blood measurements improved drug matching from 52% to 60%. Chemical structure alone reached 63%. None of 121 drugs passed all the checks in three donors. This test can’t tell us which drug would prevent a fracture. [What we learned from the repeats](research/treatment/current_v17/CALIBRATION.md)

**The reverse search could never have found the three warnings.** It could rank 31 of 79 drugs. All three that lowered the bone formation marker fell outside that list. Two have measured RNA we can still use. [Which drugs dropped out?](research/treatment/current_v17/INVERSE.md)

**Comparing drug RNA with bone formation moved AGK2 from 34th to first.** It showed a warning in a lab test for slower bone formation. Measured cells found the same warning. Changing which cells we fed CellGemma left our five picks unchanged and missed both warnings. [What made the difference?](research/treatment/current_v17/FORMATION_BRIDGE.md)

**We could finally score all three bone warnings. We still missed them.** A new way to compare RNA expanded the search from 31 drugs to all 79. The first warning ranked 24th. Matching against bone formation directly had put AGK2 first among the 37 with RNA. [Which comparisons did we recover?](research/treatment/current_v17/EXPANDED.md)

**ParticleGAN went from six to eight complete lab passes in 20.** A simpler model got nine. A vote on one pick per group cut our count to five. The only extra medicine to pass was cortisone acetate, which carries a fracture warning. [See the new choices](research/treatment/current_v17/SIGNED.md)

**Our original scoring rule could never pick cortisone acetate.** It was the only one of seven familiar compounds to pass the later checks. At least five competitors would always rank higher. Its fracture warning still rules it out as a lead here. [What our search could reach](research/treatment/current_v17/ATTAINABLE.md)

**All five picks failed the comparison test.** ParticleGAN missed the only complete pass in 12 candidates. All 12 changed the bone signal, but only one left both the comparison signal and cell health checks clear. [See where the five fell short](research/treatment/current_v17/PRIOR_USE.md)

**Training on the two control tests found fewer lab passes.** Our new ParticleGAN search found three full passes in 20 picks. A simple rule found nine. Among 12 compounds with prior human use or development records, the only pass rose from eighth to fourth. It was cortisone acetate, which carries a fracture warning. [What changed in the comparison](research/treatment/current_v17/CONTROL_FILTER.md)

**A bone scan can’t answer the fracture question.** Our model picked amlodipine over hydrochlorothiazide for people who also needed blood pressure treatment. A trial recorded serious hip fractures in 22 and 20 people, respectively. The difference was too small to call. [See how the trial and two US surveys compare](research/treatment/current_v17/PRESSURE.md)

**Same drug, different pick.** Rewriting the chemical structures moved vitamin K1 from first to fourth and put zoledronic acid on our two-drug list. Standardizing the text removed the variation. It didn’t improve the original choices. [See which drugs moved](research/treatment/current_v17/NOTATION.md) · [Our rounding check](research/treatment/current_v17/PRECISION.md)

**We recovered both fracture choices using hip density.** A rounding error had left ParticleGAN predicting two near ties. After we fixed it, the model favored teriparatide over both alternatives, as did a simple calculation. About six fewer people per 100 with follow-up scans had a new spine fracture in each study. [See the results and missing scans](research/treatment/current_v17/LINKED.md)

**We then tested seven other drugs against placebo.** All seven estimates pointed to fewer new spine fractures, as ParticleGAN predicted. It underestimated the difference for abaloparatide. A simple comparison using real trials was slightly more accurate overall. [Compare forecasts with scans](research/treatment/current_v17/OTHER_TRIALS.md)

[Did feedback help?](research/treatment/current_v17/ITERATION.md) · [What happened in a second lab?](research/treatment/current_v17/SPIN.md) · [More model tests](research/treatment/current_v17/README.md) · [Earlier results](HISTORY.md)

<details>
<summary>See the earlier lab and ranking charts</summary>

![At the same azacitidine level, median signals were 99% of control in the PRISM repeat, 31% in the first run and 31% in the NCI screen.](docs/search.svg)

![In ten picks each, both ParticleGAN runs and chemical similarity found one repeat. CellGemma drug features found three, and one other cell type found five, four with growth warnings.](docs/methods.svg)

![Lab repeats agreed on the order 68% of the time at the high level and 59% at lower levels. Regression matched the high-level order 58% of the time. ParticleGAN matched 53% and 55%.](docs/order.svg)

[Measurements and rankings](research/treatment/repurpose/README.md) · [Scoring protocol](research/PROTOCOL.md)

</details>

</details>

<details>
<summary>Explore the evidence and earlier studies</summary>

[When do bone scans predict fractures?](research/treatment/fractures/README.md) · [What happened with azacitidine?](research/treatment/growth_panels/README.md)

[All comparisons](RESEARCH.md) · [Treatment studies](research/treatment/README.md) · [Study guide](STUDY_GUIDE.md) · [Clinical evidence](STATUS.md#clinical-evidence-reviewed-separately)

</details>
