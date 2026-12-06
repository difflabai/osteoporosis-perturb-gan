# Osteoporosis treatment research

Which interventions merit testing for fracture prevention while preserving mobility? Six model-selected drugs outranked six controls on average in RNA confirmation. None qualified for the proposed bone-resorption assay.

## Research approach

Reconcile active US Orange Book ingredients with ChEMBL phase-4 records and keep the exact structures, formulations and routes. CellGemma scored 2,265 distinct structures against two human osteoclast input profiles and two maturation signatures. We took the six highest-ranked US-listed candidates and six score-independent controls into 256 longer responses, including untreated prompts. The experiment measured model repeatability on a bone-cell RNA task. The patient outcomes are fragility fractures, mobility and harms. [Catalogue and coverage](results/catalog_screen/REPORT.md) · [Frozen protocol](protocols/catalog_screen.md)

Use a marketed antifracture drug to anchor the clinical endpoint. Search bone-cell studies for a peptide with a measured functional effect and supplement trials for a defined formulation and population. Osteoclast resorption and osteoblast formation need different controls. [Shared candidate search and ranking protocol](research/PROTOCOL.md)

### How much independence did people regain with comparison care after hip fracture?

At three months, the home-exercise trial reported a 12-point Barthel gain with extra exercise and 7 points under comparison care. An external ParticleGAN forecast of about 4 control points would overstate the added gain. At six months the measured gains were 13 and 9 points, and the difference remained uncertain. [Trial evidence and historical-control test](research/historical_controls/README.md)

### Does adaptability treadmill training increase independent walking after hip fracture?

At ten weeks, 15/17 after adaptability treadmill training and 16/17 after conventional treadmill training could walk without another person’s help. Pretreatment walking categories overlapped with the independent source cohort at a single level, preventing useful external adjustment. In a separate trial, a weight-bearing robot improved the one-month three-minute walk by 5.8 metres. [Trial outcomes and forecast comparison](research/active_rehabilitation/README.md)

### Can baseline independence guide selection for robotic walking after hip fracture?

The available records cannot support that selection. Only one of ten SWalker recipients entered with a Barthel Index above 30. Each training fold had zero or one recipient above the cutoff. Both fits therefore pooled baseline groups. Allocation was nonrandomized. A separate in-hospital study found a 12.5-point larger Barthel improvement with a smart walker than with a conventional walker (95% CI 2.7 to 22.3). Patients chose the device. This supports a randomized test of early daily function and leaves device selection by baseline independence unresolved. [Held-out treatment choices and functional outcomes](research/conditioned_benefit/README.md)

### Does robot-assisted walking after hip fracture lead to independence from walking aids?

In the nonrandomized SWalker cohort, 9/10 people in robotic rehabilitation and 18/24 in conventional rehabilitation recovered some walking. None of the 10 SWalker participants and 2 of 24 controls recovered walking without a recorded aid. Adjusting for age and initial function left a 4.5-point Barthel Index difference with a wide 95% interval (−8.1 to 17.0). [Participant outcomes and forecast comparison](research/baseline_prognosis/README.md)

### How much does zoledronic acid reduce vertebral fractures in men?

In men with osteoporosis, 9 of 553 assigned zoledronic acid and 28 of 574 assigned placebo had a new radiographic vertebral fracture over two years. That is 3.3 fewer men per 100 (95% CI 1.2–5.5). For clinically apparent fractures the estimated reduction was 0.8 per 100 (95% CI −0.6 to 2.3). [Randomized outcomes and model comparison](research/program_transfer/README.md)

### What fracture risk can be ruled out during a bisphosphonate holiday?

After three annual zoledronic acid infusions, 30/486 women who stopped and 14/469 who continued had a new vertebral fracture on follow-up imaging. That is 3.2 more per 100 assessed over the next three years (95% CI 0.5 to 6.0). [Randomized outcomes and model comparison](research/withdrawal_margins/README.md)

### Can walking at six weeks rule out mobility restrictions a year after hip fracture?

Among 34 people assessed one year after hip-fracture rehabilitation, all could walk independently on level ground, but 17 still needed help or supervision on stairs or uneven surfaces. A six-week screen based only on level-ground walking would have missed 12 of those 17. Another 36 randomized people lacked the one-year assessment. [Screening results and treatment evidence](research/followup_screen/README.md)

### Does accelerating hip-fracture surgery reduce delirium or mortality?

In HIP ATTACK, surgery at a median of 6 hours after diagnosis versus 24 hours led to 2.9 fewer delirium cases per 100 by day seven (95% CI 0.7 to 5.1). Ninety-day mortality and major complications were similar between groups. [Trial evidence and forecast comparison](research/baseline_risk_transfer/README.md)

### Does extra knee-extension training improve recovery after hip fracture?

Adding knee-extension training to usual physiotherapy produced a larger average gain in the fractured-to-other-leg strength ratio. Independent mobility by day seven occurred in 33 of 45 people in each group. [Trial evidence and model comparison](research/prognostic_adjustment/README.md)

### Does lighter sedation during hip-fracture repair prevent delirium?

In STRIDE, delirium occurred in **34/100** people assigned lighter propofol sedation and **39/100** assigned heavier sedation. The difference was five fewer cases per 100, compared with 21 fewer in the pilot. One-year mortality was 14/100 in each arm. [Trial evidence and model comparison](research/replication_intervals/README.md)

### Can resting pain identify who will hurt during rehabilitation after hip fracture?

At the final strength-training session, **10 of 32 people reporting no pain at rest** had moderate or worse pain while exercising. The follow-up laboratory strength test detected a different burden from the actual training session. [Trial results and model comparison](research/symptom_assessment/README.md)

### Does offering hip protectors prevent fractures in residential care?

An early Finnish study reported fewer hip fractures with protectors. In an independently randomized Australian trial, **eight hip fractures occurred among 86 women offered protectors and seven among 88 controls**. A 72-week facility-wide offer in Belfast also showed little difference. Whether residents wear the protector during a fall matters to the implementation decision. [Study and forecast evaluation](research/forecast_support/README.md)

### Can intermittent high-dose vitamin D prevent recurrent falls?

High-dose vitamin D increased falls in two high-risk settings. Annual 500,000 IU produced **83.4 versus 72.7 falls per 100 person-years** in older women. In a separate long-term care trial, monthly 100,000 IU produced **147 versus 63**. The larger community D-Health study found a less precise rate ratio of 1.13 (95% CI 0.89–1.43) in its fall diaries. [Independent trials and model comparison](research/vitamin_d_transfer/README.md)

### Does a faster mobility test after hip fracture identify independent walking?

Only **7/51** assessed people reduced their Timed Up and Go time by more than 31% from week six to week ten. Three of those seven still needed supervision or physical assistance to walk on level ground. Of the 44 below the improvement threshold, 41 walked independently on level ground. [Clinical outcomes and model comparison](research/meaningful_change/README.md)

### Can an early mobility test identify who needs reassessment after hip-fracture rehabilitation?

When 35 of 70 hip-fracture rehabilitation participants could be reassessed, the original ParticleGAN forecast found **19 of 27 documented shortfalls**. Prioritizing worse earlier function found 19. The most accurate simple score forecast had a mean absolute error of 4.8 seconds, compared with 5.5 for ParticleGAN. [External validation and treatment outcomes](research/functional_transport/README.md)

### How much fracture-free time does zoledronic acid add after hip-fracture repair?

Over 24 months, the published HORIZON curves give **14.5 additional days before a first new clinical fracture** with annual zoledronic acid compared with placebo. The separate mortality curve gives about 5.1 additional days alive. The fracture result and survival result overlap in time and cannot be added. [Trial curves and forecast results](research/event_free_time/README.md)

### Do statins prevent fractures in cardiovascular trial populations?

Rosuvastatin reduced cardiovascular events in JUPITER, but first fractures occurred in 221 of 8,901 participants versus 210 of 8,901 on placebo. The trial excluded a 20% reduction in fracture hazard. [Trial results, harms and forecast performance](research/statin_repurposing/README.md)

### Does vertebroplasty give lasting pain relief beyond the sham procedure?

VAPOUR found earlier pain relief in a selected severe-fracture population. In VERTOS IV the six-month advantage over sham was 0.39/10 (95% CI −0.37 to +1.15), below the 1.5-point planning target even at the upper confidence limit. [Trial contrasts, functional outcomes and forecast checks](research/symptom_relief/README.md)

### Can nutrition prevent hip fractures in residential care?

In a randomized food-service trial in residential care, facilities that increased dairy foods recorded 42 hip fractures versus 93 under usual menus. The cluster-adjusted hip-fracture hazard ratio was 0.54 (95% CI 0.35–0.83). A separate tablet trial estimated 4.2 fewer hip fractures per 100 women, with uncertainty spanning no difference. In community-dwelling women, WHI recorded 1.4 fewer hip fractures and 3.7 more women reporting urinary stones per 1,000 assigned calcium plus vitamin D over seven years. [Trial evidence and forecasts](research/nutrition_outcomes/README.md)

### What does home rehabilitation add after a hip fracture?

Functional exercise delivered at home improved physical performance by 0.8 points versus nutrition education. Against active home physical therapy, a different, more intensive package gave a −0.3-point difference and an uncertain increase in the chance of regaining a 300 m walk. [Trial comparisons and model forecasts](research/home_program/README.md)

### How often do matched bone-lineage screens disagree on cell abundance?

At 2.5 µM, eight of 193 proposed omissions showed low osteosarcoma abundance in the primary screen and six in the matched-line secondary screen. Only one crossed in both. With 47 retests, direct ranking found 13 later losses and ParticleGAN found seven. [Matched measurements and functional evidence](research/assay_confirmation/README.md)

### Which concentrations can a bone-cell screen omit before testing resorption?

On 741 additional compounds, calibrated linear interpolation would have skipped 1,459 of 2,223 intermediate bone-cell abundance measurements and overlooked five losses. The calibrated ParticleGAN supported no omissions. Keep the direct abundance measurement when it determines entry into a primary human bone-function assay. [Dose decisions and independent functional measurements](research/assay_clearance/README.md)

### How large is the vertebral fracture benefit of raloxifene when vascular risk is high?

In RUTH, raloxifene was associated with 6.5 fewer clinical vertebral fractures and 6.4 more venous thromboembolic events per 1,000 randomized women over median follow-up of 5.6 years. Invasive breast cancer and fatal stroke also changed in opposite directions. [Clinical evidence and forecast results](research/absolute_benefit/README.md)

### Does starting with teriparatide prevent further vertebral fractures?

Starting once-weekly teriparatide and then switching to alendronate reduced the rate of new vertebral fractures on imaging over 120 weeks versus continuous alendronate. JOINT-05 had more discontinuations and fewer evaluable radiographs with teriparatide. ParticleGAN overestimated the reduction in the fraction of people with a fracture. [Trials and forecast comparison](research/confirmation_drift/README.md)

### Who regains basic mobility and goes home after hip-fracture surgery?

In the 90-person trial, 9/45 with extra knee extensions and 4/45 with usual therapy recovered basic mobility and returned home by day seven. By discharge the counts were 36/45 and 33/45. Both differences were uncertain. Two separate randomized trials suggest a more promising approach for early recovery through more frequent supervised practice of functional tasks. [Clinical analysis and model comparison](research/recovery_targets/README.md)

### Does extra strength training restore independent mobility sooner after hip fracture?

After hip-fracture surgery, 33 of 45 patients in each randomized arm achieved documented mobility independence by day seven. Adding knee-extension training to standard physiotherapy had an uncertain effect in patients who began dependent. Targeting the extra sessions by predicted risk showed no clear advantage. [Participant analysis and sources](research/activity_outcomes/README.md)

### How much does zoledronic acid reduce the burden of fracture?

After hip-fracture repair, 92 of 1,065 patients assigned zoledronic acid and 139 of 1,062 assigned placebo had another clinical fracture during follow-up. The two-year time-to-event estimates were 8.6% and 13.9%. Preventing further fracture has stronger support here than any claim of recovering lost mobility. [Ordered outcomes and external validation](research/ordinal_benefit/README.md)

### How often did hip-fracture prevention replicate for the same bisphosphonate?

Hip fractures were uncommon in several trials. None of the four bisphosphonate programs met the two-trial hip-specific test after adjustment across drugs. Direct randomized evidence supports clinically important fracture prevention in particular settings, including zoledronic acid after a recent hip fracture. [Replication evidence and forecast accuracy](research/replicated_benefit/README.md)

### Does monthly risedronate help more women finish two years of follow-up?

In the trial of a single 150 mg monthly dose, 137/650 women left before two years, compared with 144/642 on 5 mg daily. The difference was −1.35 per 100 women (95% CI −5.85 to +3.15). Monthly dosing may suit a patient’s preferences, but these trials leave its effect on persistence uncertain. [Trial completion and model predictions](research/trial_completion/README.md)

### What does switching oral risedronate from daily to monthly dosing change?

Monthly and daily risedronate produced similar lumbar-spine bone density gains. In the single-day monthly trial, 28/650 versus 25/642 women reported a nonvertebral fracture. Both monthly schedules had more patients with serious adverse events. Fracture equivalence and the cause of the safety difference remain uncertain. [Randomized outcomes and model forecasts](research/regimen_delivery/README.md)

### How well does preventing clinical fractures predict a second hip fracture?

After hip-fracture repair, annual zoledronic acid reduced the estimated two-year risk of any new clinical fracture from 13.9% to 8.6%. The hip-specific hazard ratio was 0.70 (95% CI 0.41 to 1.19). This trial supports secondary fracture prevention and leaves the size of protection against another hip fracture uncertain. [Trial outcomes and external forecasts](research/severe_outcomes/README.md)

### Did intermittent vitamin D prevent a first fracture across community trials?

The UK four-monthly vitamin D trial reported fewer first fractures. The larger Australian D-Health trial found little absolute difference over five years with monthly supplementation. Its crude 95% interval included both a small benefit and a small harm. [Randomized outcomes and rare-event forecasts](research/event_enrichment/README.md)

### Did calcium and vitamin D change hip-fracture risk during hormone therapy?

In the Women’s Health Initiative, 31/4,039 women assigned both hormone therapy and supplements had a hip fracture, compared with 52/4,078 assigned hormone therapy alone. The adjusted hazard ratio for adding supplements was 0.59 (95% CI 0.38–0.93). The interaction was sensitive to when follow-up ended. [Randomized outcomes and held-out forecasts](research/calibrated_combination/README.md)

### Do calcium and vitamin D together prevent another low-trauma fracture?

Adding vitamin D to calcium changed documented low-trauma fractures by −0.03 (95% CI −2.6 to +2.5) per 100. A second trial in primary care also found little difference in confirmed fractures when both supplements were offered. [Four-arm trial and held-out predictions](research/combination/README.md)

### How much fracture protection did 20 micrograms of teriparatide retain?

On follow-up spine films, 22/444 women on 20 micrograms and 19/434 on 40 micrograms had a new vertebral fracture. Calcium elevations were much less frequent at 20 micrograms. The retained fraction was estimated at 94%, with substantial uncertainty. [Trial evidence and held-out dose forecasts](research/dose_retention/README.md)

### Does a treadmill with projected obstacles improve daily activity after hip fracture?

At ten weeks, the baseline-adjusted daily-activity difference for adaptability versus conventional treadmill training was −5.4 points (95% CI −16.5 to +5.7). Only 34 of 47 people in these two groups supplied the outcome. [Patient records and model comparison](research/everyday_function/README.md)

### How much fracture prevention with alendronate transfers across baseline fracture risk?

Alendronate prevented about seven people per 100 from having a new radiographic vertebral fracture in women with a baseline vertebral fracture and about two per 100 in women without one. Preventing repeat fractures accounted for much of the burden reduction in the higher-risk cohort. The two ParticleGAN settings produced identical fitted tensors at each seed, and a simple method predicted the treated rate more accurately in each direction. [Clinical evidence and replication test](research/clinical_response_replication/README.md)

### Does teriparatide help people regain walking after femoral neck fracture fixation?

Prefracture walking returned in 49/73 versus 43/74 assessed at one year. Exactly 46 participants in each arm met the four-part healing endpoint. The walking difference remains uncertain after sampling error. [Treatment evidence and held-out test](research/outcome_overlap/README.md)

### How many people recovered independent walking one year after hip-fracture rehabilitation?

At one year, walking recovery was documented in 11/22 conventional treadmill, 6/21 adaptability treadmill and 11/18 usual-therapy participants with baseline dependence. Missing assessments and four deaths limit the comparison. [Treatment evidence and arm-specific forecasts](research/arm_specific_response/README.md)

### Did people walk independently at both rehabilitation follow-ups?

After hip fracture, 16/23 people assigned treadmill rehabilitation and 11/23 assigned usual physical therapy walked independently at both visits. The documented difference was +21.7 percentage points (95% CI −6.3 to +45.5). [Linked outcomes and held-out model results](research/paired_response/README.md)

### Can a four-dose bone-cell screen identify sustained loss of abundance?

Alpelisib stayed above half of vehicle abundance in five osteosarcoma lines across seven concentrations, while separate human bone assays showed impaired mineralization and osteoclast formation. The tumor assay cannot clear this drug for osteoporosis. [Study and reproduction](research/dose_window/README.md)

### Does the RNA shortlist suppress osteosarcoma cell abundance?

The structure ranked under sodium gluconate differs from the registered drug. On 358 held-out compounds, ALZ v17 detected 3 of 11 large osteosarcoma abundance drops. The direct other-tissue median detected 10. [Study and reproduction](research/molecular_counterscreen/README.md)

### How much fracture protection persists when zoledronate replaces denosumab?

After a zoledronate switch, three of 76 had a documented vertebral fracture versus none of 25 continuing denosumab. The trial could not exclude 10 additional fractures per 100. A duration-only follow-up rule would miss five of 11 substantial lumbar BMD losses. [Study and reproduction](research/medication_reduction/README.md)

### Can community fall forecasts identify effective exercise programs in osteoporosis?

A short program reduced recurrent falls in an osteoporosis trial. At a lower comparator rate, the primary model predicted the wrong direction in another trial. Neither study establishes the size of a fracture benefit. [Study and reproduction](research/falls/README.md)

### Does hip-fracture prevention with calcium and vitamin D transfer from residential care to the community?

Hip-fracture counts with calcium plus vitamin D were 27/393 versus 21/190 in Decalyos II and 175/18,176 versus 199/18,106 in WHI. Community trial estimates were substantially smaller in absolute terms. A separate residential food-service trial reduced all fractures. [Study and reproduction](research/treatment_setting/README.md)

### Does telmisartan prevent hip fractures?

PRoFESS recorded 26 serious hip fractures among 10,013 telmisartan recipients and 27 among 10,047 controls. Across 12 fracture terms, equal risks forecast the external trial slightly better than Unified v17. Chlorthalidone provides a blood-pressure comparator with separate randomized fracture evidence. [Telmisartan study](research/telmisartan/README.md)

### Does alpelisib have a bone-selective effect at plausible exposure?

At 5 µM, alpelisib reduced resorbed dentine area by 8.6 percentage points in selected regions. Bone formation and cell viability also declined in the source experiments. The nominal dentine concentration was eight times the estimated unbound human plasma peak. [Assay and exposure comparison](research/assay_exposure/README.md)

### Can total hip BMD predict vertebral fracture protection for a new drug?

Hip bone density anticipated the direction of vertebral fracture prevention in FRAME, ARCH and ACTIVE. ParticleGAN underpredicted the magnitude for abaloparatide. At the observed ACTIVE placebo risk its forecast corresponds to 23 fewer fractures per 1,000 versus 36 fewer observed. A regression through zero had the lowest drug-weighted error. [Held-out trial evidence](research/clinical_surrogates/README.md)

### Did inviting older women to fracture-risk screening prevent hip fractures?

In the Danish ROSE trial, 534 women assigned to screening and 532 assigned to usual care had a hip fracture over five years. The zero-effect forecast was closest. Differences among women who attended a scan cannot establish the benefit of mailing the offer. [Trial counts and model comparisons](research/prevention_offers/README.md)

### Did oral clodronate prevent hip fractures in older community-dwelling women?

In a three-year community trial, 56 women on clodronate and 58 on placebo sustained a hip fracture. ParticleGAN forecast a 41% relative reduction. The trial found a lower incidence of any clinical fracture, while its hip-specific estimate remained uncertain. [External drug-program test](research/external_program/README.md)

### Who is still walking independently after hip-fracture rehabilitation?

Ten weeks after starting rehabilitation, 16 of 23 people assigned conventional treadmill training and 14 of 23 assigned usual physical therapy had documented independent walking on level ground. Six in each arm lacked that assessment. The resulting 9-percentage-point difference is too uncertain to establish which program preserves independence better. [Participant outcomes and forecasts](research/functional_followup/README.md)

### Does teriparatide prevent more vertebral fractures than risedronate?

Daily teriparatide reduced new radiographic vertebral fractures relative to weekly risedronate in two trials of postmenopausal women with established vertebral fractures. The observed absolute differences were 50 and 66 fewer per 1,000 over 18 and 24 months. A simple model fitted to placebo trials predicted the relative effects more accurately than ParticleGAN. [Head-to-head trials and forecasts](research/head_to_head/README.md)

### What fracture benefit can a patient on an aromatase inhibitor expect?

ABCSG-18 estimated 5.0% versus 9.6% three-year clinical fracture risk on denosumab versus placebo. The fracture advantage of immediate over delayed zoledronic acid remained uncertain. The calibrated ParticleGAN estimated the wrong direction for the Z-FAST source contrast. [Treatment benefit and model readout](research/event_readout/README.md)

### Does starting zoledronic acid with letrozole prevent more fractures?

Starting zoledronic acid with letrozole preserved more bone density than waiting for a treatment trigger. Across Z-FAST and N03CC, the estimated five-year fracture risk ratio was 0.90 (95% CI 0.63 to 1.29). These trials leave the additional fracture benefit of immediate treatment unresolved. [Treatment timing study](research/treatment_timing/README.md)

### What fracture benefit transfers to men starting or continuing androgen deprivation?

In men receiving androgen-deprivation therapy, there were 24 fewer new radiographic vertebral fractures per 1,000 on denosumab. The empirical forecast predicted treated risk more accurately than ParticleGAN. Evidence on symptomatic fractures was less precise. [Local control risks and clinical outcomes](research/local_risk/README.md)

### How well does vertebral fracture protection with denosumab transfer?

In DIRECT, denosumab reduced new radiographic vertebral fractures by 58 per 1,000 over two years. Clinical vertebral fractures were also fewer. The study examines where fracture forecasts transfer and how advanced kidney disease or delayed injections change the decision. [Independent trials and forecasts](research/arm_transport/README.md)

### How much fracture prevention does a second zoledronate infusion add?

An independent ten-year trial found 80 fewer women with a fragility fracture per 1,000 assigned two infusions versus placebo. The incremental estimate for a second infusion was 21 fewer per 1,000, with an interval from 40 more to 81 fewer. [Randomized treatment decisions](research/clinical_decision_transfer/README.md)

### Fracture prevention and cardiovascular risk with romosozumab

Against alendronate, ARCH recorded 15 fewer clinical fractures and 9 additional major cardiovascular events per 1,000 in year one. The earlier placebo-controlled result did not capture the cardiovascular difference. [Trial evidence and forecasts](research/benefit_harm_transfer/README.md)

### Selecting treadmill rehabilitation after hip fracture

None of the learned rules showed a reliable improvement over both uniform treatment choices in both halves of the trial. The test used 46 randomized participants and also assessed independent walking four weeks after rehabilitation ended. [Selecting treadmill rehabilitation after hip fracture](research/treatment_policy/README.md)

### Walking recovery after hip fracture

After six weeks, 16 of 16 reassessed participants who initially needed help walking regained independence with conventional treadmill training, compared with 10 of 16 receiving usual care. Attrition and the small sample leave substantial uncertainty. [Randomized functional outcomes and model comparison](research/functional_response/README.md)

### Fracture prevention by baseline risk

A model trained on MORE predicted essentially no raloxifene benefit in a separate three-year trial. Untreated fracture risk differed substantially, especially among women with an existing vertebral fracture. [External subgroup comparison](research/subgroup_transfer/README.md)

### Treatment decisions across all six studies

During the first year of ARCH, romosozumab was associated with about 15 fewer women with clinical fractures and 9 more with adjudicated major cardiovascular events per 1,000 compared with alendronate. [Clinical comparisons, model results and reproducible analysis](research/treatment_decisions/README.md)

### Randomized treatment outcomes

On eight supported held-out trials, primary v17 had mean absolute log-risk-ratio error of 0.485, compared with 0.425 for the pooled median. In VERO, 5.4% on teriparatide and 12.0% on risedronate had a new vertebral fracture among women with evaluable radiographs at 24 months. [Two external comparisons, harms and replay](research/patient_outcomes/README.md)

### Marketed candidates and clinical evidence

The leading catalog entry is a Tc-99m diagnostic tracer. Studies of therapeutic Tc-99 measured a different product. Zoledronic acid missed the functional potency cutoff yet reduced estimated 24-month fracture risk after hip fracture from 13.9% to 8.6%. [Candidate identities, comparative outcomes and replay](research/candidate_translation/README.md)

### Functional measurements in held-out compounds

ParticleGAN had lower mean error on four held-out compounds, with substantial uncertainty. Its 40 nM prediction for AAR494 missed the observed pit-area mean of 127 nM. Direct fracture trials establish the clinical benchmark for marketed comparators. [Experiments, treatment comparisons and replay](research/functional_transfer/README.md)

## Candidate leaderboard

The table shows the first three candidates in the longer confirmation, ordered by worst rank across the four settings, then mean rank and ID. Each rank compares the same 12 drugs. The advance rule also required a positive margin and at least six wins over untreated in eight draws in every setting. [All 12 confirmations](results/catalog_screen/confirmation_ranking.csv) · [All 2,265 first-pass ranks](results/catalog_screen/ranking.csv)

| Confirmation order | Candidate | What determines the next decision |
| --- | --- | --- |
| 1 | Technetium Tc-99m medronate | Ranked first in three settings and sixth in one. It is a diagnostic bone-imaging agent. Its registry representation includes disconnected fragments. The missed top-three criterion keeps it out of the assay shortlist. |
| 2 | Sodium gluconate | The historical rank used a structure with a different molecular formula from registered sodium gluconate. Withhold attribution to the marketed drug. [Structure audit](research/molecular_counterscreen/README.md) |
| 3 | Carboplatin | Worst rank 7 and as few as three wins over untreated. The structure representation and cell toxicity complicate the interpretation of an RNA shift. |

### Clinical references and other candidate classes

- **Available drug — zoledronic acid.** In HORIZON, three-year hip fracture incidence in postmenopausal women with osteoporosis was 1.4% with zoledronic acid and 2.5% with placebo. Use an antiresorptive with human evidence as a positive reference. Losartan and telmisartan remain a repurposing comparison, with unknown free bone exposure, inconsistent RNA rankings and observational human evidence for telmisartan. [HORIZON](https://pubmed.ncbi.nlm.nih.gov/17476007/) · [Repurposing evidence and harms](STATUS.md#drug-selection)
- **Custom peptide reference — OGP(10–14).** The synthetic active fragment of osteogenic growth peptide has been studied in primary human osteoblast cultures. Use the published material as the parent comparator for a formation assay. Measure mineralized matrix, viability, stability and exposure before prioritizing an analogue. Fracture benefit and tolerable human bone exposure are open questions. [Human osteoblast study](https://pubmed.ncbi.nlm.nih.gov/16795077/)
- **Supplement — calcium plus vitamin D3.** A randomized trial in elderly women found fewer hip fractures with the combination. VITAL found no reduction in total fractures with vitamin D3 alone in adults recruited without selection for deficiency, osteoporosis or low bone mass. Track baseline status, calcium intake, formulation and harms when choosing a population for a follow-up. [Combination trial](https://doi.org/10.1056/NEJM199212033272305) · [VITAL fracture study](https://pubmed.ncbi.nlm.nih.gov/35939577/)

## Benchmark leaderboard

A hit is a drug meeting the frozen full-response criteria across both profiles and both signatures. The table counts six slots in each arm. Eight stochastic draws per profile measure variation in the model output. Biological response to treatment remains unmeasured. [Compound decisions](results/catalog_screen/confirmation_ranking.csv)

<!-- begin scored round -->

| Ranking method | Confirmed hits / slots | Unresolved |
| --- | ---: | ---: |
| Catalogue leaders | 0 / 6 | 0 |
| Score-independent controls | 0 / 6 | 0 |

<!-- end scored round -->

The six leaders averaged rank 4.96 of 12, versus 8.04 for the six controls. The original first-gene readout missed the required correlation of 0.50 with full responses in all four calibration settings. Even restoring the original prompts gave correlations of only 0.17–0.40. Keep the empty shortlist and use the confirmation data as development evidence for the next ranking rule. [Group comparison](results/catalog_screen/confirmation_groups.csv) · [Calibration by setting](results/catalog_screen/pilot_calibration.csv)

<!-- begin follow-ups -->



<!-- end follow-ups -->

## Next experiment

Establish a functional benchmark before promoting another RNA leader. In independent human donors measure resorbed mineral area, viable mature osteoclasts and osteoblast formation. Use vehicle, zoledronic acid and octreotide, a peptide with published human osteoclast resorption data, to establish the assay range. Test OGP(10–14) in the formation arm. Use blinded controls to fix a minimum resorption change and acceptable cell loss. Once qualified, compare an exposure-supported evidence list and a revised model list at equal budget on held-out interventions. Advance candidates with replicated functional benefit at reachable, tolerated exposure. Fracture and mobility outcomes require follow-up in people. [Human resorption comparator](https://www.nature.com/articles/s41413-023-00312-6) · [Current functional and exposure questions](STATUS.md#what-evidence-would-change-the-decision)

## Evidence and reproduction

Run `python3 -B research/build.py --check` from the repository root to verify the scored round and report. The JSON includes each selected identity, outcome and input hash. [Machine-readable leaderboard](docs/leaderboard.json) · [Round adapter](research/round.py) · [How to score the next round](research/PROTOCOL.md#replay-or-open-a-round)

[Full catalogue study](results/catalog_screen/REPORT.md) · [Trained networks](STATUS.md#trained-networks) · [Reproduce the underlying screens](README.md#searching-approved-drugs)
