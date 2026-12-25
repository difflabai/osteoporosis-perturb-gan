# Osteoporosis research status

**Osteoporosis · Which existing medicines might prevent fractures and keep people mobile?**

Our machine learning models simulate gene activity in cells that break down bone.

**Simulation results · 24 December 2026**

Our [161-medicine simulation](research/treatment/simulation/README.md) found six shifts at both concentrations. None survived a larger assumed shift. The [formation comparison](research/treatment/simulation/comparison/assay.csv) gave leflunomide the same second place as an average when we used measured drug RNA.

**What’s next?** Measure bone loss, formation and cell survival together. [Explore the results](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html)

**Separate clinical review · 24 December 2026**

**About 4 to 5 fewer people in 100 had another fracture.** In separate trials, alendronate after a spine fracture and zoledronic acid after hip surgery beat placebo. [Trial counts](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html#how-we-counted-fractures)

**Why no direct comparison?** [The groups and study lengths differed.](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html#oral-alendronate-after-a-spine-fracture)

**What’s next?** Compare tablets and infusions over the same period. Track safety, completion, fractures and mobility.

**22 December 2026** · **Zoledronic acid helped in all three trials we matched.** About 3 to 6 fewer people in 100 had a new spine fracture on X-ray over two years compared with placebo. Our first ranking of four drugs missed zoledronic acid. Giving more weight to the size of the benefit put it first. We matched results in men, women and a mostly female group in Japan. One trial found more serious heart rhythm problems. A simple estimate beat ParticleGAN. [Check the scans, harms and forecasts](research/treatment/current_v17/MATCHED_EVIDENCE.md)

We recovered zoledronic acid by counting how many fractures a treatment prevented. For 6 of 9 medicines, hip density alone predicted benefit more closely than our combined **ParticleGAN and Google CellGemma** model. [See where the model missed](research/treatment/current_v17/MOLECULE_FORECAST.md)

[Current treatment questions](https://difflabai.github.io/osteoporosis-perturb-gan/#treatment-guide) · [Trial comparisons](RESEARCH.md) · [ParticleGAN release check](research/treatment/current_v17/RELEASE.md)

<details>
<summary>Earlier results and decisions</summary>

**22 December 2026** · **More people on teriparatide left both trials because of adverse events.** Chance could explain either gap. We also checked two other fracture trials. With abaloparatide, about **four more people in 100** left for this reason than on placebo. [Compare benefits and reasons for leaving](research/treatment/current_v17/COMPLETION.md).

**22 December 2026** · **No. It ranked third for two places.** In a separate test of four drugs, ParticleGAN kept both starting picks. Odanacatib reduced fractures but increased strokes. Risedronate’s result was uncertain. We also checked a vitamin K1 trial. A single unreported first fracture could erase the smallest apparent benefit. [Compare all four and check the vitamin K1 counts](research/treatment/current_v17/RANK_TRANSFER.md). [Counting the size of the benefit](research/treatment/current_v17/PREFERENCES.md) moved zoledronic acid to first and dropped odanacatib. The change came from the starting rule.

**21 December 2026** · **We couldn’t tell.** We checked fracture counts behind the scan results. More women gained spine density on weekly risedronate after breakfast than on the daily tablet before breakfast. The gap was uncertain. **Two women in each group** had a new spine fracture at one year. ParticleGAN got the direction right on nine density comparisons, but a simple curve came closer on size. [Check the schedules and fractures](research/treatment/current_v17/RESPONDERS.md).

**21 December 2026** · **Yes, in one more trial.** We kept denosumab out of training. Given the hip result and the placebo fracture rate, ParticleGAN predicted **1.62%** with denosumab. Similar trials suggested **1.59%**. [X-rays showed 1.47%](research/treatment/current_v17/OUTSIDE.md) in men on hormone therapy for prostate cancer. Both estimates came close. This is an established use.

**21 December 2026** · **We couldn’t show an increase.** In a large COPD trial, **2.1%** of people in each group had a fracture over one year. ParticleGAN and CellGemma flagged budesonide. [Rewriting the same number](research/treatment/current_v17/INHALER_PLASMA.md) moved the flag to another inhaler. [Why the hip scans still matter](research/treatment/current_v17/INHALER_BONE.md)

**21 December 2026** · **We then tested seven other drugs against placebo.** All seven estimates pointed to fewer new spine fractures, as ParticleGAN predicted. It underestimated the difference for abaloparatide. A simple comparison using real trials was slightly more accurate overall. [Compare forecasts with scans](research/treatment/current_v17/OTHER_TRIALS.md)

**21 December 2026** · **We recovered both fracture choices using hip density.** A rounding error had left ParticleGAN predicting two near ties. After we fixed it, the model favored teriparatide over both alternatives, as did a simple calculation. About six fewer people per 100 with follow-up scans had a new spine fracture in each study. [See the results and missing scans](research/treatment/current_v17/LINKED.md)

**21 December 2026** · **We couldn’t confirm a fall benefit.** Our model and a simple rule both chose linagliptin over glimepiride. In other trials, drugs like linagliptin had fewer serious reports of low blood sugar. Falls went the other way, with only ten people affected. [Check the injury results](research/treatment/current_v17/METABOLIC.md)

**21 December 2026** · **Same drug, different pick.** Rewriting the chemical structures moved vitamin K1 from first to fourth and put zoledronic acid on our two-drug list. Standardizing the text removed the variation. It didn’t improve the original choices. [See which drugs moved](research/treatment/current_v17/NOTATION.md)

**21 December 2026** · **A bone scan can’t answer the fracture question.** Our model picked amlodipine over hydrochlorothiazide for people who also needed blood pressure treatment. A trial recorded serious hip fractures in 22 and 20 people, respectively. The difference was too small to call. [See how the trial and two US surveys compare](research/treatment/current_v17/PRESSURE.md)

**21 December 2026** · **Training on the two control tests found fewer lab passes.** Our new ParticleGAN search found three full passes in 20 picks. A simple rule found nine. Among 12 compounds with prior human use or development records, the only pass rose from eighth to fourth. It was cortisone acetate, which carries a fracture warning. [What changed in the comparison](research/treatment/current_v17/CONTROL_FILTER.md)

**21 December 2026** · **Changing cells switched both fracture picks.** When we used cells that build bone, ParticleGAN and a simple average both picked teriparatide. We knew the results. A six-gene score picked up the denosumab difference in 209 of 225 biopsy pairs (30 women), against 207 for direct weights. The estradiol result was inconclusive and the score failed a further test in another disease. Keep it out of drug selection. [See every test](research/treatment/current_v17/FORMATION.md)

**21 December 2026** · **Both times, we missed teriparatide.** The model picked the drug with the higher rate of new spine fractures in both trials. The tests shared two targets and both used cells that break down bone. [Additional trials](research/treatment/current_v17/COMPARATORS.md)

**No clear treatment lead.** Of 329 medicines, 160 fell short and 168 still lack data. [Azacitidine](research/treatment/growth_panels/README.md) depended on the study. Other growth tests raised concerns.

**20 December 2026** · **We recovered 41 more drug comparisons. Pralatrexate was still the only repeat.** Across 161 drugs it alone passed the gene check at two amounts. The growth tests raised warnings. [See why we’d set it aside](research/treatment/current_v17/PLATES.md)

**21 December 2026** · **ParticleGAN went from six to eight complete lab passes in 20.** A simpler model got nine. A vote on one pick per group cut our count to five. The only extra medicine to pass was cortisone acetate, which carries a fracture warning. [See the new choices](research/treatment/current_v17/SIGNED.md)

**20 December 2026** · **Four rounds still gave six complete bone test results in 20.** ParticleGAN kept the same 20 compounds. A simpler rule that ranked each compound by its least promising test found nine passes. No medicine on our lists made the 20. [See which checks failed](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/ITERATION.md) [What limited the search?](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/CHOICE.md)

**20 December 2026** · **The bone panel helped tell drugs apart in blood.** In a test on 128 drugs, ParticleGAN’s search matched the right drug over a rival 55.8% of the time. A simpler rule got 57%. The two labs disagreed on which drugs moved the blood pattern away from low bone density. [Compare the labs](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/SPIN.md)

**20 December 2026** · **We missed a drug that prevented fractures.** ParticleGAN and the measured tissue model both put zoledronic acid last of four. It reduced new spine fractures in a trial in men. Both lists picked odanacatib, which raised stroke risk. Vitamin K1 still needs a clear repeat. [See what the trial results changed](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/EVERYDAY.md)

**20 December 2026** · **We missed denosumab.** It was the only drug to pass in both trials. Both rankings based on drug targets put it fifth of eight. [Compare the four pairs](research/treatment/current_v17/RECOVERY.md)

**21 December 2026** · **Zoledronic acid moved up one place. We still missed it.** The same two drugs made both shortlists. Splitting the calculation in half changed one of those choices. [Compare both directions](research/treatment/current_v17/SECOND_GENE.md)

**20 December 2026** · **Five drugs passed the blood RNA check twice. All five missed in the third person.** No drug cleared the full test among 121. The results can’t tell us which drug prevents fractures. [Compare the 121 drugs](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/BLOOD_DRUGS.md)

**20 December 2026** · **The scan date predicted low bone density about as well as the blood model.** Both got about 86% of pairs right in the original study. ParticleGAN fell to 53% in another group. We need samples processed together before this score can guide a drug search. [Check which samples can be fairly compared](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/BLOOD.md)

**20 December 2026** · **We doubled the number of bone results that passed all three follow-ups, from three to six in 20.** The starting rule picked the same six. A simpler rule that focused on the weakest test got nine. Just three of the model’s six passed the first screen too. [Compare the three checks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/COMPONENT.md)

**20 December 2026** · **Low bone cell activity often came with a second warning.** Of 17 compounds that triggered a warning in bone cells, 13 also lowered energy in neurons. In 20 picks, ParticleGAN caught five bone warnings. A simple cell count caught seven. [See which results overlap](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/THREE.md)

**20 December 2026** · **We recovered 73 results that passed the first bone screen and all three follow-ups.** Only three of ParticleGAN’s 20 picks passed the follow-ups. Two registered drug forms passed the full sequence, but exposure or harm makes both poor leads. [Check the two medicines](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/RECHECK.md)

**20 December 2026** · **We found no clear hip fracture advantage for dabigatran.** We checked four blood thinners against warfarin in 71,442 people. None showed a clear difference in serious hip fracture reports. Our lab screen used the precursor of dabigatran. [Check the drug forms and trial counts](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/ANTICOAGULANTS.md)

**20 December 2026** · **The first reading caught six of ten warnings by day 14. ParticleGAN caught three.** Eight warnings appeared only later. Keep the later check, even when a marker of bone formation looks good. [See which compounds changed by day 14](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/FIRST.md)

**20 December 2026** · **The first reading found 16 repeat signals in 20 picks. ParticleGAN found 15.** Thirteen of those 15 came with low growth in another test. Faster screening would still leave us with that problem. [See where the 733 compounds fell short](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/RETEST.md)

**20 December 2026** · **The new model caught four of 13 low readings in its first 20 picks.** A simple model caught five. Our earlier ParticleGAN search caught seven. We’d keep the earlier rule for comparison. [Compare 20 picks](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/PAIRED.md)

**20 December 2026** · **We spotted a warning in 16 of our first 20 picks.** Using RNA, we picked compounds that lowered a bone cell activity reading. ParticleGAN caught seven. We’d check cell health before trusting an apparent improvement in a bone marker. [Compare the results on 1,139 compounds](research/treatment/current_v17/OSTEOBLASTS.md)

**20 December 2026** · **A dose choice changed the answer in one bone trial.** ParticleGAN and CellGemma picked odanacatib. The first dose missed the bone density test and three higher doses passed. A larger trial found more strokes. We would keep it off the shortlist. [Compare density with fracture results](research/treatment/current_v17/TRIALS.md)

**20 December 2026** · **ParticleGAN caught seven of 13 low bone cell readings.** Small random changes to the starting rules caught seven too. These 20 checks used the original split of 79 compounds. [Compare the two searches](research/treatment/current_v17/CONTROLLERS.md)

**20 December 2026** · **ParticleGAN caught about five of 13 warnings in 20 checks.** We regrouped the same 79 compounds 12 ways. Keeping the original cell profile in CellGemma caught six. We still need to measure how many cells survived. [See which inputs helped](research/treatment/current_v17/REPEATS.md)

**20 December 2026** · **ParticleGAN caught seven of 13 warnings for low cell activity in 20 checks.** The best starting rule caught six and regression caught three. Four of the seven also showed a high marker of bone formation. We’d check both readings together. [See the seven warnings](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/WARNINGS.md)

**20 December 2026** · **Removing one gene reversed the small-panel bone score.** Even 18,593 genes gave an uncertain result in 30 women. Separate checks of bone breakdown and formation picked up changes that the broad score missed. [See what changed](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/TREATED.md)

**20 December 2026** · **The model missed two warnings for cells that build bone.** The first ten choices missed both. ParticleGAN and a simple average gave CellGemma different inputs but led to the same first five choices. The two warnings ranked 30th and 32nd of 37. [See where the signals ranked](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/CONTEXT.md)

**19 December 2026** · **We checked 183 more compounds. None repeated the gene change at both amounts.** The lab agreed on the order just 52% of the time. Two ParticleGAN runs picked the stronger response 51% and 48% of the time. Guessing averages 50%. [Compare the tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#batches) · [Which compounds counted?](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/measurement_plan/OUTSIDE.md)

**17 December 2026** · **Seven first readings could test whether ParticleGAN finds more repeat gene signals.** The methods disagreed on 15 medicines. Eight pairs already have a miss. [See the seven tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=first&disease=osteo)

**We recovered 100 of 143 missing gene tests.** Nine drugs met our target. Only linezolid and probenecid also fit the blood estimates. Both missed at every lower level tested. A second level for secnidazole missed. [See the independent gene comparison](research/treatment/reframe/README.md).

**Earlier work · 12 December 2026**

[Test the six-variant result in a new cohort](research/treatment/pharmacogenetics/share.md). It concerns selected spine density changes during treatment. Across [randomized trials of 11 drugs](research/treatment/fractures/share.md), differences in total hip density predicted vertebral fracture effects better than a simple average. Including refitting widened the interval to include a tie. [Verify the TUG-891 concentration](research/treatment/ffar4/clarification.md) before translation. [Decisions and evidence](research/treatment/README.md) · [Earlier PRs](research/treatment/previous.csv)

[Current treatment report and leaderboards](RESEARCH.md)

</details>

## Drug selection

**Earlier catalogue decision.** No compound qualified. In 256 longer CellGemma predictions, the six catalogue-selected drugs averaged rank 4.96 of 12 and the six score-independent comparison drugs averaged 8.04. Technetium Tc-99m medronate ranked first three times and sixth once. The model’s RNA signal has not been tested against osteoclast resorption. The first-gene catalogue readout also failed calibration on the archived 14-drug full responses. [Full study and figure](results/catalog_screen/REPORT.md) · [Confirmation ranks](results/catalog_screen/confirmation_ranking.csv)

**Catalogue coverage.** The expanded search includes 2,265 distinct structures. Of these, 1,520 map to active US Orange Book listings. The library covers 1,653 of 1,730 active US ingredient labels and records the disposition of all 4,225 ChEMBL phase-4 records. All six leaders and six comparison drugs received 512-token-capped generation under the same protocol. [Catalogue report](results/catalog_screen/REPORT.md) · [Eligible structures](results/catalog_screen/library.csv) · [Selection rule](protocols/catalog_screen.md)

**Original 14-drug inference result.** We ran CellGemma on all 14 marketed drugs and two identical untreated prompts, using eight new seeds for each of two osteoclast profiles. No compound met the frozen assay-shortlist rule across both measured maturation signatures. Losartan ranked first, second, third and ninth, and ranked first and second against the project's trained maturation networks. It had a negative MMP9 prediction in 14/16 draws versus 1/32 untreated draws. In one source/signature combination every drug, including losartan, averaged below the untreated predictions. Telmisartan ranked seventh to twelfth. These results support a testable losartan RNA hypothesis. The drug's effect on bone resorption remains unmeasured. [Inference report and all 14 ranks](results/inference_drug_panel/REPORT.md) · [Frozen rule](protocols/inference_drug_panel.md) · [Decision](results/inference_drug_panel/decision.json)

### Earlier screens

**The 14-drug screen missed its repeatability threshold.** Google CellGemma ranked losartan first in both draws, and the three established treatments all placed in the upper half by mean score. Across all 14 compounds the Spearman rank correlation was 0.20. The rule written before inference required 0.50. This screen supplies a hypothesis about losartan and does not qualify a drug shortlist for a functional retest. [Frozen protocol](protocols/pilot.md) · [Decision record](results/screen_decision.json)

**Losartan's first-place result did not transfer.** In a second human osteoclast cohort, CellGemma ranked it second, second, fourth and third among four drugs. Telmisartan, a same-class comparator, scored higher in all four draws. Both the input profile and the scoring signature changed between studies, so the result cannot identify which change caused the reversal. We are withholding a model-selected nomination. [Follow-up protocol](protocols/losartan_check.md) · [Four-drug results](results/losartan_check/draws.csv)

![Drug ranks in the original two draws and the second-cohort challenge](results/drug_ranks.png)

| Drug | Rank by mean score | Ranks in the two draws | Evidence relevant to the decision |
| --- | ---: | --- | --- |
| Losartan | 1 | 1, 1 | Mouse experiments report reduced osteoclast formation. An orchiectomized-rat study found little effect on bone density, structure or mechanical properties. A human study protocol in osteogenesis imperfecta addresses a different disease and a bone-turnover marker. The osteoporosis question remains open. [Mouse study](https://pubmed.ncbi.nlm.nih.gov/25779879/) · [Rat study](https://pubmed.ncbi.nlm.nih.gov/23876892/) · [Human trial protocol](https://pmc.ncbi.nlm.nih.gov/articles/PMC12684106/) |
| Omeprazole | 2 | 2, 4 | Its high rank illustrates the limits of the cellular proxy. The prescribing information describes an observational association between PPI use and hip, wrist or spine fractures, especially with high doses or prolonged use. [Omeprazole prescribing information, section 5.4](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=61eab342-61fd-471f-8f70-95f9cbca0097) |
| Zoledronic acid | 3 | 5, 3 | Established positive comparator with randomized human evidence for reductions in vertebral and hip fractures. [HORIZON trial](https://www.nejm.org/doi/10.1056/NEJMoa067312) |
| Alendronic acid | 4 | 3, 6 | Established positive comparator. The Fracture Intervention Trial tested alendronate in women with low bone mass and existing vertebral fractures. [FIT trial](https://pubmed.ncbi.nlm.nih.gov/8950879/) |
| Raloxifene | 5 | 4, 9 | Established comparator with randomized evidence of reduced vertebral fracture risk. [MORE trial](https://pubmed.ncbi.nlm.nih.gov/10517716/) |

The model predicted a shift opposing osteoclast maturation for all 14 drugs on average, including pioglitazone, which ranked ninth. Pioglitazone increased fracture incidence in the randomized IRIS trial. Each of the 28 responses reached the 256-token limit. The scores cover the leading signed residual genes, with at least 118 genes matched per draw. They give no estimate of drug potency or fracture-risk reduction. The screen contains no measured bone-cell drug response, no available osteoclast drug-response prior and no bone exposure measurement. [All 14 drugs and both draws](results/drug_ranking.csv) · [Draw coverage](results/drug_draws.csv) · [IRIS fracture analysis](https://academic.oup.com/jcem/article/102/3/914/3061916)

### Clinical evidence reviewed separately

**For fracture prevention today**, oral alendronate and IV zoledronic acid are the clearest established options in our panel. In the three-year HORIZON trial in postmenopausal women with osteoporosis, zoledronic acid reduced hip fractures from 2.5% to 1.4% and new radiographic vertebral fractures from 10.9% to 3.3%. Raloxifene reduced vertebral fractures in MORE and increased venous clot risk. [Alendronate fracture trial](https://pubmed.ncbi.nlm.nih.gov/8950879/) · [HORIZON](https://pubmed.ncbi.nlm.nih.gov/17476007/) · [MORE](https://pubmed.ncbi.nlm.nih.gov/10517716/)

**The literature review identified telmisartan for a possible comparison with losartan.** A Taiwanese study of people aged 51–80 with hypertension found fewer first osteoporotic fractures among new telmisartan users than among matched users of other angiotensin receptor blockers (adjusted hazard ratio 0.71, 95% CI 0.57–0.90). The fracture-only endpoint was secondary, treatment was observational, and the comparator pooled several drugs. A 12-week study of 42 people found no clear difference in bone-turnover markers between telmisartan and losartan. CellGemma ranked telmisartan 13th of 14 initially, then above losartan in all four follow-up draws. This clinical observation motivated the earlier suggestion of a head-to-head resorption test. The matched inference screen determines the project’s model-derived shortlist. They do not establish a reason to prescribe or switch a blood pressure drug for osteoporosis. [Taiwan fracture study](https://doi.org/10.1007/s00223-026-01630-7) · [Human biomarker study](https://pubmed.ncbi.nlm.nih.gov/31328615/) · [Original rankings](results/drug_ranking.csv) · [Follow-up draws](results/losartan_check/draws.csv)

**Thiazides provide a clinical comparator when hypertension also needs treatment.** Hydrochlorothiazide ranked 11th of 14. Its randomized data show modest preservation of hip bone density in healthy older adults, with no clear vertebral density benefit in a separate kidney-stone population. The stronger fracture signal concerns a different drug, chlorthalidone. During ALLHAT, older hypertensive adults assigned to chlorthalidone had fewer hip or pelvic fracture hospitalizations than those assigned to lisinopril or amlodipine pooled (HR 0.79, 95% CI 0.63–0.98). Fractures were a secondary analysis, and the interval for the combined trial and post-trial follow-up included no difference. This supports studying the choice between otherwise suitable antihypertensives in patients at fracture risk. [Hydrochlorothiazide BMD trial](https://pubmed.ncbi.nlm.nih.gov/11015164/) · [NOSTONE BMD analysis](https://pubmed.ncbi.nlm.nih.gov/40063114/) · [ALLHAT fracture analysis](https://pubmed.ncbi.nlm.nih.gov/27893045/)

## Trained networks

The [ParticleGAN application audit](results/particlegan_usage/REPORT.md) is the current BMD generator benchmark. Eight new 40,000-update fits tested a bounded decoder and a shared, explicitly BMD-conditioned model with 512 learned particles. The shared bounded generator met the prespecified replacement rule and produced valid probe ranks. The earlier [extended comparison](results/long_training/REPORT.md) supplies the supervised results and the frozen generative comparators.

| Question | Result | Decision |
| --- | --- | --- |
| Can a network predict osteoclast expression from culture day in a new donor? | After 20,000 updates across eight donor folds, the hidden-layer network reached 0.08718 MSE and the trained linear network reached 0.08717. | The additional hidden layer gave little improvement in this four-day task. |
| Does the observed maturation signature transfer? | Across 16,724 shared genes, the discovery and external contrasts had Spearman correlation 0.396. Of the 512 shared genes with the largest absolute discovery changes, 425 agreed in direction (83.0%). The external contrast includes a change from mixed PBMCs to OC-like cultures. | The signature describes maturation and differences in cell composition. Direct resorption measurements remain necessary. |
| Can blood monocytes identify low BMD in a second population? | The shallow and deep neural networks reached 0.792 and 0.777 AUROC during development. Both reached 0.536 externally. Both solvers converged within 91 iterations. | Increasing the iteration limit did not resolve transfer across these cohorts. |
| Which trained generator best models BMD-group profiles? | The corrected ParticleGAN reduced raw development/external energy from 6.514/9.569 to 4.176/8.194. The energy MLP scored 4.090/8.303. With matched late mixing and calibration, ParticleGAN scored 4.036/8.101, the MLP 4.082/8.135 and the VAE 4.037/8.123. | Use the shared bounded ParticleGAN for profile generation. The MLP and VAE remain informative neural comparators. The calibrated ParticleGAN–VAE ordering varied with the evaluation draws. |

[Extended training results](results/long_training/REPORT.md) · [Original supervised pilot](results/training.json) · [Historical 300-update generator scores](results/generators/summary.json)

## What evidence would change the decision?

A useful benchmark would predict how much bone human osteoclasts resorb after exposure to a drug, alongside cell viability and osteoblast function in independent donors. Freeze the compound ranking and its simple evidence-based comparator before reading the assay outcomes. Octreotide offers a published example for calibrating that endpoint. In human osteoclast cultures it reduced resorptive activity without an observed change in the number of mature cells. It was outside the 14-drug model panel. [Hansen et al., Figure 6](https://www.nature.com/articles/s41413-023-00312-6)

For losartan, the model used a nominal concentration of 1 µM for the parent molecule. Its prescribing information reports plasma free fractions of 1.3% for losartan and 0.2% for its active metabolite. Bone-site exposure and the metabolite's effect in this assay remain unknown. A useful exposure experiment would measure unbound drug in the assay and compare it with exposures achievable at tolerated doses, taking hypotension, renal effects and hyperkalemia into account. Clinical benefit would require evidence on fractures and function. [Losartan prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9949448f-c3b9-44ee-94ed-c1aca8c90f39)
