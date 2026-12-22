# Which drug prevented more fractures?

**Zoledronic acid helped in all three trials we matched.** About 3 to 6 fewer people in 100 had a new spine fracture on X-ray over two years compared with placebo. Our first ranking of four drugs missed zoledronic acid. Giving more weight to the size of the benefit put it first. We matched results in men, women and a mostly female group in Japan. One trial found more serious heart rhythm problems. A simple estimate beat ParticleGAN. [Check the scans, harms and forecasts](MATCHED_EVIDENCE.md)

[What changed when we used drug targets?](TARGET_FORECAST.md) Hip density alone did just as well for teriparatide and denosumab.

[What changed when we compared 30 diabetes trials?](MATCHED_REPORTS.md) Our strongest reason to study linagliptin is fewer serious reports of low blood sugar. The hip fracture results conflict.

[See the current candidates](https://difflabai.github.io/osteoporosis-perturb-gan/#treatment-guide) · [Compare predictions with patient outcomes](MOLECULE_FORECAST.md) · [Compare blood pressure drugs](BLOOD_PRESSURE.md) · [Compare diabetes treatments](DIABETES_CHOICE.md) · [Compare the two settings](FORMULATION_CHECK.md) · [Check the latest release used](RELEASE.md)

**Both times, we missed teriparatide.** The model picked the drug with the higher rate of new spine fractures in both trials. The tests shared two targets and both used cells that break down bone. [Compare the trials and harms](COMPARATORS.md)

Changing to cells that form bone switched both picks to teriparatide. We knew the outcomes and a simple average did the same. The new model also failed to recognize drug responses consistently in human biopsies. [See what changed](FORMATION.md)

**More people on teriparatide left both trials because of adverse events.** Chance could explain either gap. We also checked two other fracture trials. With abaloparatide, about **four more people in 100** left for this reason than on placebo. [Compare benefits and reasons for leaving](COMPLETION.md).

**No. It ranked third for two places.** In a separate test of four drugs, ParticleGAN kept both starting picks. Odanacatib reduced fractures but increased strokes. Risedronate’s result was uncertain. We also checked a vitamin K1 trial. A single unreported first fracture could erase the smallest apparent benefit. [Compare all four and check the vitamin K1 counts](RANK_TRANSFER.md). [Counting the size of the benefit](PREFERENCES.md) moved zoledronic acid to first and dropped odanacatib. The change came from the starting rule.

**We couldn’t tell.** We checked fracture counts behind the scan results. More women gained spine density on weekly risedronate after breakfast than on the daily tablet before breakfast. The gap was uncertain. **Two women in each group** had a new spine fracture at one year. ParticleGAN got the direction right on nine density comparisons, but a simple curve came closer on size. [Check the schedules and fractures](RESPONDERS.md).

**Yes, in one more trial.** We kept denosumab out of training. Given the hip result and the placebo fracture rate, ParticleGAN predicted **1.62%** with denosumab. Similar trials suggested **1.59%**. [X-rays showed 1.47%](OUTSIDE.md) in men on hormone therapy for prostate cancer. Both estimates came close. This is an established use.

**Adding the cell model made fracture forecasts worse for 8 of 9 drugs.** Once we had the change in hip density, using CellGemma and ParticleGAN to model bone formation and breakdown raised average error by 10%. [Which forecasts changed?](HIP_FORECAST.md)

**Zoledronic acid went from third to first** when we read more of CellGemma’s answer. It reduced spine fractures in a trial in men. Removing genes that the model said both rose and fell knocked it out of the top two. [Compare all four drugs](FULL_DECODER.md)

**We couldn’t show an increase.** In a large COPD trial, **2.1%** of people in each group had a fracture over one year. ParticleGAN and CellGemma flagged budesonide. [Rewriting the same number](INHALER_PLASMA.md) moved the flag to another inhaler. [Why the hip scans still matter](INHALER_BONE.md)

**We couldn’t confirm a fall benefit.** Our model and a simple rule both chose linagliptin over glimepiride. In other trials, drugs like linagliptin had fewer serious reports of low blood sugar. Falls went the other way, with only ten people affected. [Check the injury results](METABOLIC.md)

**ParticleGAN 0.19.1 reproduced all 22 current fits.** Measured cells still gave the more accurate prediction for new donors. [See the errors and run the comparison](RELEASE.md) The tissue profiles from ParticleGAN 0.19.0 matched exactly.

**The latest release fixed the crash and kept all 20 picks.** With every training family available, 6 passed all three bone lab tests. A simpler rule found 9. [Check the ParticleGAN 0.19.1 replay](RIDGE.md)

## Did real measurements help the model?

**The model learned something about the drugs, but couldn’t pick a winner.** Training on more blood measurements improved drug matching from 52% to 60%. Chemical structure alone reached 63%. None of 121 drugs passed all the checks in three donors. This test can’t tell us which drug would prevent a fracture. [What we learned from the repeats](CALIBRATION.md)

**The reverse search could never have found the three warnings.** It could rank 31 of 79 drugs. All three that lowered the bone formation marker fell outside that list. Two have measured RNA we can still use. [Which drugs dropped out?](INVERSE.md)

**Comparing drug RNA with bone formation moved AGK2 from 34th to first.** It showed a warning in a lab test for slower bone formation. Measured cells found the same warning. Changing which cells we fed CellGemma left our five picks unchanged and missed both warnings. [What made the difference?](FORMATION_BRIDGE.md)

**We could finally score all three bone warnings. We still missed them.** A new way to compare RNA expanded the search from 31 drugs to all 79. The first warning ranked 24th. Matching against bone formation directly had put AGK2 first among the 37 with RNA. [Which comparisons did we recover?](EXPANDED.md)

## Did more measurements give us a bone treatment lead?

**No. We found enough repeat measurements for 161 drugs, up from 120.** Only pralatrexate consistently changed gene activity at two plausible concentrations. Other tests showed much less cell growth. We wouldn’t move it forward. [See every comparison](PLATES.md)

## Did a wider search find a way to prevent fractures?

**ParticleGAN went from six to eight complete lab passes in 20.** A simpler model got nine. A vote on one pick per group cut our count to five. The only extra medicine to pass was cortisone acetate, which carries a fracture warning. [See the new choices](SIGNED.md)

**Our original scoring rule could never pick cortisone acetate.** It was the only one of seven familiar compounds to pass the later checks. At least five competitors would always rank higher. Its fracture warning still rules it out as a lead here. [What our search could reach](ATTAINABLE.md)

**All five picks failed the comparison test.** ParticleGAN missed the only complete pass in 12 candidates. All 12 changed the bone signal, but only one left both the comparison signal and cell health checks clear. [See where the five fell short](PRIOR_USE.md)

**Training on the two control tests found fewer lab passes.** Our new ParticleGAN search found three full passes in 20 picks. A simple rule found nine. Among 12 compounds with prior human use or development records, the only pass rose from eighth to fourth. It was cortisone acetate, which carries a fracture warning. [What changed in the comparison](CONTROL_FILTER.md)

**A bone scan can’t answer the fracture question.** Our model picked amlodipine over hydrochlorothiazide for people who also needed blood pressure treatment. A trial recorded serious hip fractures in 22 and 20 people, respectively. The difference was too small to call. [See how the trial and two US surveys compare](PRESSURE.md)

**Same drug, different pick.** Rewriting the chemical structures moved vitamin K1 from first to fourth and put zoledronic acid on our two-drug list. Standardizing the text removed the variation. It didn’t improve the original choices. [See which drugs moved](NOTATION.md) · [Our rounding check](PRECISION.md)

**We recovered both fracture choices using hip density.** A rounding error had left ParticleGAN predicting two near ties. After we fixed it, the model favored teriparatide over both alternatives, as did a simple calculation. About six fewer people per 100 with follow-up scans had a new spine fracture in each study. [See the results and missing scans](LINKED.md)

**We then tested seven other drugs against placebo.** All seven estimates pointed to fewer new spine fractures, as ParticleGAN predicted. It underestimated the difference for abaloparatide. A simple comparison using real trials was slightly more accurate overall. [Compare forecasts with scans](OTHER_TRIALS.md)

## Did repeating the search help?

**Four rounds still gave six complete bone test results in 20.** ParticleGAN kept the same 20 compounds. A simpler rule that ranked each compound by its least promising test found nine passes. No medicine on our lists made the 20. [See which checks failed](ITERATION.md) [What limited the search?](CHOICE.md)

## Can we recognize a drug in a second lab?

**The bone panel helped tell drugs apart in blood.** In a test on 128 drugs, ParticleGAN’s search matched the right drug over a rival 55.8% of the time. A simpler rule got 57%. The two labs disagreed on which drugs moved the blood pattern away from low bone density. [Compare the labs](SPIN.md)

## Did the picks prevent fractures?

**We missed a drug that prevented fractures.** ParticleGAN and the measured tissue model both put zoledronic acid last of four. It reduced new spine fractures in a trial in men. Both lists picked odanacatib, which raised stroke risk. Vitamin K1 still needs a clear repeat. [See what the trial results changed](EVERYDAY.md)

## Did we pick the drug that prevented fractures twice?

**We missed denosumab.** It was the only drug to pass in both trials. Both rankings based on drug targets put it fifth of eight. [Compare the four pairs](RECOVERY.md)

**Zoledronic acid moved up one place. We still missed it.** The same two drugs made both shortlists. Splitting the calculation in half changed one of those choices. [Compare both directions](SECOND_GENE.md)

## Did a drug pass the blood test in all three people?

**Five drugs passed the blood RNA check twice. All five missed in the third person.** No drug cleared the full test among 121. The results can’t tell us which drug prevents fractures. [Compare the 121 drugs](BLOOD_DRUGS.md)

## Can lab timing explain an encouraging result?

**The scan date predicted low bone density about as well as the blood model.** Both got about 86% of pairs right in the original study. ParticleGAN fell to 53% in another group. We need samples processed together before this score can guide a drug search. [Check which samples can be fairly compared](BLOOD.md)

## Which bone signals also cleared the controls?

**We doubled the number of bone results that passed all three follow-ups, from three to six in 20.** The starting rule picked the same six. A simpler rule that focused on the weakest test got nine. Just three of the model’s six passed the first screen too. [Compare the three checks](COMPONENT.md)

## Could a bone signal reflect a wider problem?

**Low bone cell activity often came with a second warning.** Of 17 compounds that triggered a warning in bone cells, 13 also lowered energy in neurons. In 20 picks, ParticleGAN caught five bone warnings. A simple cell count caught seven. [See which results overlap](THREE.md)

## When does a bone signal survive the controls?

**We recovered 73 results that passed the first bone screen and all three follow-ups.** Only three of ParticleGAN’s 20 picks passed the follow-ups. Two registered drug forms passed the full sequence, but exposure or harm makes both poor leads. [Check the two medicines](RECHECK.md)

## Does dabigatran look promising for bone protection?

**We found no clear hip fracture advantage for dabigatran.** We checked four blood thinners against warfarin in 71,442 people. None showed a clear difference in serious hip fracture reports. Our lab screen used the precursor of dabigatran. [Check the drug forms and trial counts](ANTICOAGULANTS.md)

## Can we catch later drops in bone cell activity?

**The first reading caught six of ten warnings by day 14. ParticleGAN caught three.** Eight warnings appeared only later. Keep the later check, even when a marker of bone formation looks good. [See which compounds changed by day 14](FIRST.md)

## Which bone signals would we check again?

**The first reading found 16 repeat signals in 20 picks. ParticleGAN found 15.** Thirteen of those 15 came with low growth in another test. Faster screening would still leave us with that problem. [See where the 733 compounds fell short](RETEST.md)

## Would predicting two readings have caught more bone cell warnings?

**The new model caught four of 13 low readings in its first 20 picks.** A simple model caught five. Our earlier ParticleGAN search caught seven. We’d keep the earlier rule for comparison. [Compare the model with simpler options](PAIRED.md)

## Which bone cell results need a second look?

In a larger bone cell test, RNA regression caught 16 low readings in 20 picks. ParticleGAN got seven. These are warnings to check cell health. [See what held up](OSTEOBLASTS.md)

## What did the extra bone trials change?

The same drug missed at the first dose and passed at three others on bone density. Its later stroke signal keeps it off our shortlist. Only one drug here repeated a benefit on vertebral fractures. [Read the trial comparison](TRIALS.md)

## Did we get better at spotting low bone cell activity?

**Seven warnings in 20 checks, the same number as before.** The new ParticleGAN rule caught seven of 13. Making small random changes to the starting rules caught seven too. We can’t yet tell which method would work in another lab. [Compare all the rules](CONTROLLERS.md)

## Which measurements help flag low cell activity?

**[The original cell profile with CellGemma caught six warnings in 20 checks.](REPEATS.md)** Including all four profiles caught about five. These are averages over 12 ways of grouping the same 79 compounds. [See the first split](WARNINGS.md).

## Can a new osteoclast model recover the resorption controls?

[Run the current model](RELEASE.md#run-the-current-training-comparison) · [What fixed the shared model?](LABELS.md) · [What changed with the release defaults?](DEFAULTS.md) · [ParticleGAN 0.19.0 refit](RELEASE.md) · [Did the new recipe help?](UPGRADE.md) · [Full RNA reconstruction](FULL_RNA.md) · [Held-donor errors outside the fitted genes](recon_summary.csv)

**The score still misses both controls.** Apply the [same two measured references and thresholds](../exposure/design.md) to the short CellGemma responses and swap only the third reference. Raloxifene and zoledronic acid fail whether that reference comes from the original networks, direct donor averages or the new conditional generator. The change in model cannot support using this score to select compounds for resorption testing. Keep losartan and EXP3174 deprioritized. [Measured density comparison](../bone_exposure/README.md)

[Fitting the two stages separately](SEPARATE.md) recovered the training difference but made squared error on actual bone erosion 70% worse than using the training mean. Neither method justifies changing the treatment list.

## The difference between identifying and ranking a drug

The numbers below count batches positive on all three references, followed by batches also exceeding all three blank gaps. The rule requires 6/6 and at least 4/6 respectively, including on both controls. There are two mature osteoclast profiles and three seeds. The six model draws per drug are repeated computations.

| Nominal exposure | Original network | Donor average in the training projection | Unified v17 | Exact exposure retrieved out of six |
| --- | ---: | ---: | ---: | ---: |
| EXP3174, 1 nM | 6 and 4 | 6 and 4 | 3 and 2 | 0 |
| EXP3174, 7 nM | 5 and 3 | 5 and 4 | 3 and 2 | 2 |
| Losartan, 1 nM | 4 and 3 | 3 and 1 | 2 and 1 | 3 |
| Losartan, 7 nM | 4 and 3 | 4 and 3 | 3 and 1 | 2 |
| Raloxifene, 29 nM | 3 and 1 | 3 and 1 | 2 and 0 | 6 |
| Zoledronic acid, 173 nM | 2 and 2 | 2 and 2 | 1 and 0 | 6 |

Both resorption controls were identifiable in every repeat, yet neither scored correctly. For EXP3174, the crude maturation score looked favorable at 1 nM, yet the model never identified that exact concentration. The v17 reference substantially changed the result. [All selections](decision.csv) · [Paired scores](drug_pairs.csv) · [Identity](retrieval.csv)

## Check the learned change before normalizing it

The [specified split](PROTOCOL.md) contains eight people with a day 9 sample and five with a day 0 sample. The model can learn a stage association, which can include unpaired donor differences. In the external set we count eight PBMC and eight osteoclast-like samples and make no pairing claim. We held out whole donors from all stages for fold-local preprocessing and fitting. The following averages weight each fold equally and each of the two model seeds equally.

| Reference | Held-out energy score | External energy score | Cosine with held-out difference | Estimated length of stage difference |
| --- | ---: | ---: | ---: | ---: |
| Pool both stages with equal weights | 2.152 | 3.253 | Undefined | 0 |
| Measured training samples by stage | 1.919 | 3.527 | 0.647 | 2.977 |
| Unified v17 after 3,000 updates | 2.113 | 3.259 | −0.203 | 0.00016 |

The energy score is mean distance to an observation minus half the mean distance between two independent draws from the prediction. Lower is better. The stage-specific measured means agreed with the held-out direction in all folds, with less agreement in the external set. The pooled baseline beat both alternatives in that set. The conditional model's differences were between 0.0023% and 0.0100% of the corresponding training differences. Jittered inputs gave similar values. Unit normalization can turn a very small difference into a full-strength drug-ranking direction. [All checkpoints](learning.csv) · [Lengths](separation.csv) · [Seed agreement](agreement.csv) · [Sample counts](coverage.csv)

## Replay

Use [the pinned environment](../requirements-0.19.0.txt) and the two GEO expression sets in the project data directory. The reference file records the historical release. All six new fits and checks use ParticleGAN 0.19.0 with the same primary [ALZ Unified v17 settings](../formulation.json), one stage per batch and explicit labels passed to the critic and its penalty. The tests verify label delivery, donor weighting and predictions at identical latent inputs.

```sh
python -B -m unittest test_condition
python -B diagnose.py /path/to/data
python -B separation.py /path/to/data
python -B drugs.py
```

To refit in a clean copy move the [fit directory](fit/) aside, run `python -B v17.py /path/to/data`, then verify with these commands. No expression or model output here measures resorption area, osteoclast viability, local exposure or fracture risk.
