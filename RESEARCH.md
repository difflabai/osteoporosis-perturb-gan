# Osteoporosis treatment research

Among 296 older hip-fracture patients without a recorded bisphosphonate or denosumab through discharge, four had a repeat fracture admission within 180 days. With 72 early review places, ParticleGAN, logistic regression and oldest-first each reached the same two. Requiring a recorded bone density measurement would have excluded three of the four from consideration. [Individual forecasts and access to secondary fracture prevention](https://github.com/difflabai/osteoporosis-perturb-gan/tree/research/hip-fracture-discharge-v17/research/hip_fracture_discharge)

In Taiwan, 7 of 101 dialysis patients developed severe hypocalcemia within 30 days of starting denosumab. A forecast frozen on Japanese data expected fewer than one. Among people with advanced kidney disease including dialysis, severe events fell from 9/132 to 1/119 after coordinated care began. Changes in selection and monitoring limit what can be attributed to the program. [Frozen forecasts and care-program results](https://github.com/difflabai/osteoporosis-perturb-gan/tree/research/denosumab-calcium-care-v17/research/denosumab_calcium_care)

Among 20 hemodialysis patients with PTH between 130 and 600 pg/mL, iliac biopsy showed low bone turnover in nine, normal in one and high in ten. For six review places among 24 held patients with PTH at or above 130, ParticleGAN and ordinary logistic regression selected the same six and found three of four recorded low-turnover cases. Two sources disagree at the PTH extremes. [Frozen predictions, biopsy audit and relevance to denosumab decisions](https://github.com/difflabai/osteoporosis-perturb-gan/tree/research/dialysis-turnover-v17/research/dialysis_turnover)

In 178 dialysis patients assessed at six months, three-year fracture risk was estimated at 5.9% after denosumab initiation versus 16.3% with deferral. The interval for the difference included no benefit. Frozen ParticleGAN forecasts missed the group-rate benchmark, and four of 22 treated held patients ended follow-up early. An independent US study found severe hypocalcemia in 41.1% of older women on dialysis starting denosumab versus 2.0% starting oral bisphosphonates. [Timed fracture comparisons, held forecasts and calcium safety](research/dialysis_fracture/README.md)

After surgery for primary hyperparathyroidism in Basrah, a published PTH cutoff above 45 pmol/L identified 20 of 23 cases of hungry bone syndrome. With 19 monitoring slots, PTH alone found 10 of 11 held cases and ParticleGAN found seven. In separate randomized trials, a preoperative course of calcitriol reduced symptomatic hypocalcemia (11/40 vs 28/40), while zoledronic acid showed no clear preventive benefit for prolonged hungry bone syndrome (6/22 vs 6/23). [Frozen patient forecasts, threshold validation and randomized treatment outcomes](research/parathyroid_recovery/README.md)

In 58 older adults with displaced wrist fractures, above-elbow casting increased two-week arm disability by 18.4 points. A model trained in Finland identified a higher-risk group in Brazil, where 5/15 assigned above-elbow and 2/14 assigned below-elbow casts had residual dorsal tilt over 10°. [Randomized comparison and external inference](research/wrist_cast_length/README.md)

Among 764 older adults with a minor fragility fracture near Glasgow’s −2.0 T-score cutoff, the local change in bisphosphonate recommendations was +9.6 per 100 (95% interval −4.9 to +23.4). The cutoff could not establish a reduction in repeat fractures. Frozen ParticleGAN adjustment narrowed the fracture interval by less than 1%. In a separate randomized service trial, 48% started treatment with nurse case management versus 28% with primary-care notification. [Held fracture forecasts, the historical cutoff and a tested care pathway](research/fracture_threshold/README.md)

After fixation of 50 low-energy pertrochanteric fractures, teriparatide shortened mean X-ray union time by 3.1 weeks. At 12 weeks, hip function averaged 69.8 versus 68.6 on placebo (difference +1.2 points, 95% CI −7.8 to +10.2). ParticleGAN selected 11 of 20 held patients for treatment and estimated assigned-arm scores less accurately than the training means. The evidence leaves a mobility-guided adjunct unresolved. [Frozen patient forecasts, measured recovery and fracture prevention](research/hip_healing/README.md)

Among eight marrow donor cultures tested for bone formation in mice, ParticleGAN chose the three weakest. Day-7 alkaline phosphatase found two of the three strongest, with mean bone area of 9.55% versus 0.54% for the model. ITGA11 found all three among seven measured donors, but at a second site it found only one of the top three for dish mineralization. [Frozen donor predictions and comparison with measured outcomes](research/stromal_potency/README.md)

A preoperative PENG block reduced severe positioning pain after hip fracture. In the 60-person trial, 28/30 with the block reported no or mild pain, versus 19/30 controls in the patient file and 14/30 in the published figure. The model did not improve on random allocation of 15 blocks among 30 held patients. In a separate trial with a mean age of 73, median positioning pain was 3/10 with PENG versus 5/10 with IV fentanyl. [Frozen offers, source reconciliation and older-patient outcomes](research/hip_positioning/README.md)

In a released DXA workbook, ParticleGAN using bone density and strain reached 14 of 31 positive fracture labels in 22 early reviews, versus 12 with density alone and ten with age-and-density logistic regression. The workbook has 69 events in 174 records. The paper on repeat spinal fractures reports 93 in 172, while a second paper with no baseline vertebral fracture matches the workbook counts. Its value for secondary prevention remains unresolved. [Frozen individual forecasts, source comparison and randomized treatment evidence](research/vertebral_refracture/README.md)

After an unstable wrist fracture, the 84 held-out surgical patients with six-week hand scores averaged 52.1 points after a volar plate, 42.1 after external fixation and 44.6 after pinning. ParticleGAN chose pinning over a plate for seven of 89 people. Its largest predicted gain from switching was 4.1 points against an eight-point benchmark. At one year the three observed means were within 2.2 points. [Randomized hand recovery, individual forecasts and complications](research/wrist_fixation/README.md)

During long-term systemic glucocorticoid treatment, new vertebral fractures occurred in 1/171 people assessed on teriparatide versus 10/165 on alendronate at 18 months. Fractures elsewhere occurred in 12/214 versus 8/214, and predose calcium elevations in 38/211 versus 12/209. ParticleGAN forecast 5.03 fewer people with spine fractures per 100, close to the 5.48 observed. Direct source rates forecast 5.05 fewer. [Frozen fracture forecasts, measured outcomes and safety](research/glucocorticoid_fractures/README.md)

Among 2,538 older French women, a pre-scan score using age, BMI and walking speed reached 48.8 of 98 future hip fractures with 634 early appointments. ParticleGAN reached 48.0 whether trained on US bone density or French fracture outcomes. In an independent US sample, 16 women without a timed walk had confirmed low density. Keeping the original 130 offers and adding the 18 women prioritized by a gait-optional rule reached three more confirmed cases, with 13 scan results unknown. [Scan timing, missing walks and randomized prevention outcomes](research/gait_before_dxa/README.md)

At the published clinical cutoff, unadjusted total calcium flagged 20 of 101 low ionized calcium results in 3,109 older survey participants. Albumin adjustment flagged ten. Two small hospital samples showed the same pattern. With 777 direct tests, linear regression found about 63 low results and ParticleGAN found 62. Only one of 11 initially low survey participants with a second measurement remained low. [Frozen patient forecasts and independent hospital checks](research/ionized_calcium/README.md)

Specialist spine readings found 22 older women with moderate or severe vertebral deformities, including ten above the femoral-neck density cutoff and below both numerical FRAX thresholds. Age reached 12 of 22 in 118 imaging slots and ParticleGAN reached ten. In a separate group of older men, reaching 20 of 25 cases took 293 slots with the transferred model and 288 with the measured development profiles. [Individual imaging forecasts, measured findings and fracture-prevention evidence](research/vertebral_imaging/README.md)

An age-and-weight cutoff selected in one US survey reached 51 of 62 measured cases of low femoral-neck density in an independent survey using 329 of 609 scan slots. At a tighter budget of 152 scans, age and weight reached about 34 cases, logistic regression 34 and ParticleGAN trained on measured density 28. Eleven confirmed cases fell outside the broader cutoff. [Independent scan forecasts, workload and missing measurements](research/femoral_neck_screen/README.md)

In women starting oral bisphosphonates, 151 early reviews ordered by age reached about 24 of 52 recorded first fractures within five years. ParticleGAN tied all 604 women and reached 13 in expectation. In an independent US sample, age and weight reached about 34 of 59 measured low-density femoral necks in 151 scan slots. [Patient forecasts, DXA findings and randomized treatment evidence](research/first_fracture_review/README.md)

Across 566 care-home review decisions, Poisson regression used 139 early slots to reach residents accounting for 539 of 882 subsequent falls. Recent fall count reached about 514 and ParticleGAN reached 501. Residents with no fall in the preceding year went on to have 215 falls. A separate randomized trial found that a facility-wide prevention programme reduced falls during months four to six. [Resident-level forecasts, review priorities and randomized outcomes](research/care_home_falls/README.md)

In 14 care homes, the fraction of fallers who ever wore hip protectors estimated coverage during falls more accurately than ParticleGAN (7.0 versus 11.2 percentage points of error). Both approaches missed a home where only 43% of falls were protected. In a German trial’s control arm the model predicted 63% coverage against 11% recorded. Use fall reports to check actual wearing. [Held-out home forecasts, randomized offers and fracture targeting](research/hip_protectors/README.md)

When care homes could prioritize one-quarter of residents for review, the existing fracture score reached about 50 of 124 future hip fractures in British Columbia and 38 of 92 in Manitoba. The Ontario-trained ParticleGAN reached about 47 and 36. A residential trial found fewer fractures when homes with low calcium and protein intake improved their menus across the facility. [Provincial forecasts, review coverage and randomized treatment outcomes](research/care_home_review/README.md)

After denosumab withdrawal, ParticleGAN selected two time windows for bone-density monitoring. All three held-out repeat infusions recorded for density loss alone fell outside them. In a separate randomized trial, nine patients qualified for retreatment at month 24 on density loss alone. [Zoledronate timing, held-out predictions and randomized outcomes](research/zoledronate_timing/README.md)

In a Swiss cohort of 104 women after denosumab, the 26 highest CTX readings identified 18 of 52 lumbar-spine bone losses. An Italian-trained ParticleGAN identified an expected 17.3. Finding 47 of the 52 losses required 80 scans in descending CTX order. [Cross-cohort predictions, scan workload and randomized treatment evidence](research/denosumab_ctx_dxa/README.md)

Separate treatment-arm models offered projected targets to 26 of 70 hip-fracture participants. The estimated gain in documented walking independence was +3.1 points versus ordinary treadmill for everyone (95% interval −14.6 to +20.7). [Individual offers and randomized comparison](research/hip_fracture_treadmill/separate/README.md)

After fall-related hip fracture, independent walking was documented in 15/24 assigned projected stepping targets, 16/23 on ordinary treadmill and 14/23 with usual physiotherapy. Held-out ParticleGAN forecasts selected ordinary treadmill for every participant at a ten-point benefit threshold. A larger trial in community recurrent fallers found fewer total falls with virtual reality. [Participant forecasts, missing visits and randomized comparisons](research/hip_fracture_treadmill/README.md)

The zoledronate model would have stopped at 1 µM for 26 of 46 donor cultures and missed four of the five higher resorption midpoints. At 10 µM, a curve extrapolated from low concentrations predicted 1.67% eroded surface for one donor whose cells actually eroded 5.80%. Keep the higher concentrations in the positive-control series. [Held-out donor inference and measured dose responses](research/zoledronate_donor_sensitivity/README.md)

After femur fracture, the Barcelona digital liaison group entered 10.0 Barthel points ahead and finished 18.9 ahead among those measured. All eight deaths occurred in that group. In an independent Spanish hospital, the shared ParticleGAN and linear regression predicted one-year daily function with similar error. Norwegian rollout data more directly support organized follow-up to prevent a second hip fracture. [Daily function, survival, treatment coverage and repeat fractures](research/fracture_liaison_outcomes/README.md)

Transferred ParticleGAN recommended standard physiotherapy for all 90 acute hip-fracture patients at a ten-point minimum benefit. The trial could not establish a subgroup advantage for extra strengthening. A separate 397-person trial improved mobility with comprehensive geriatric ward care despite a higher initial admission cost. [Randomized offer comparison and service costs](research/replication_priorities/rehabilitation_offers/README.md)

In the acute ward, 89/90 patients needed assistance at inclusion, and 15 still did at follow-up. With 30 review places the transferred ParticleGAN reached about five of those 15. An exploratory ranking using mobility before the fracture reached eight. [External rehabilitation trial](research/replication_priorities/functional_checkpoint/README.md)

Among women aged 50–60, new radiographic vertebral fracture was documented over ten years in 23/351 assigned one infusion and 22/352 assigned two. In years 5–10, after the schedules diverged, both groups recorded 13 fractures. A model fit to the older HORIZON extension predicted too much additional risk from omitting the second infusion. The simpler forecast was also closest during the five years after the second infusion. [Reduced-course evidence and forecasts](research/replication_priorities/shorter_course/README.md)

The HORIZON Pivotal Fracture Trial curves imply about four additional hip-fracture-free days per participant over three years. The original trial reported 1.4% versus 2.5% hip fracture risk. A second rendering of the trial gave 3.6 days. A simple forecast using the recent early intervals beat both ParticleGAN settings and the transferred model. [Trial curves and forecast results](research/replication_priorities/time_before_event/README.md) [Uncertainty and timing of the gain](research/replication_priorities/time_before_event/README.md#how-much-gain-is-supported)

Which interventions merit testing for fracture prevention while preserving mobility? Six model-selected drugs outranked six controls on average in RNA confirmation. None qualified for the proposed bone-resorption assay.

After hip fracture, HORIZON measured subsequent clinical fractures directly. For romosozumab, ARCH and BRIDGE provide separate cardiovascular safety comparisons. Earlier trial rates gave little precision about the absolute excess in men. [Treatment decisions and cross-trial forecasts](research/replication_priorities/treatment_forecasts/README.md)

In ARCH, a random sample of 25 romosozumab recipients had a 60% chance of containing no major cardiovascular events. The full trial recorded 41 among 2,040 treated women. [Local outcomes and forecasts](research/replication_priorities/local_outcomes/README.md)

The first-year ARCH counts identify separate fracture and cardiovascular risks. The possible difference in women avoiding both recorded events ranges from −0.88 to +4.20 per 100 after reconciling safety populations. [Joint treatment outcomes](research/replication_priorities/joint_outcomes/README.md)

During hip-fracture admission, 32/45 patients on added strength training and 34/45 on usual physiotherapy regained basic mobility with no or light pain on a follow-up walking test. Six-month home rehabilitation addresses a different stage of recovery. [Paired rehabilitation outcomes](research/replication_priorities/paired_rehabilitation/README.md)

## Research approach

Reconcile active US Orange Book ingredients with ChEMBL phase-4 records and keep the exact structures, formulations and routes. CellGemma scored 2,265 distinct structures against two human osteoclast input profiles and two maturation signatures. We took the six highest-ranked US-listed candidates and six score-independent controls into 256 longer responses, including untreated prompts. The experiment measured model repeatability on a bone-cell RNA task. The patient outcomes are fragility fractures, mobility and harms. [Catalogue and coverage](results/catalog_screen/REPORT.md) · [Frozen protocol](protocols/catalog_screen.md)

Use a marketed antifracture drug to anchor the clinical endpoint. Search bone-cell studies for a peptide with a measured functional effect and supplement trials for a defined formulation and population. Osteoclast resorption and osteoblast formation need different controls. [Shared candidate search and ranking protocol](research/PROTOCOL.md)

## Candidate leaderboard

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
