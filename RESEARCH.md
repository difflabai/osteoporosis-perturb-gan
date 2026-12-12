# Osteoporosis treatment research

**Treatment decision · 12 December 2026**

Keep [GIP as a short-term turnover comparator](research/treatment/gip/README.md). Ask the trial team to [clarify the radius data](research/treatment/senolytics/clarification.md) before pursuing a p16 subgroup. Deprioritize losartan and EXP3174 after [the longer RNA test](research/treatment/length/README.md) and [the human survey comparison](research/treatment/bone_exposure/README.md). Neither the marker nor a bone density association establishes fracture prevention. [Treatment decisions and model results](research/treatment/README.md) · [Earlier research PRs](research/treatment/previous.csv)

## Research approach

Reconcile active US Orange Book ingredients with ChEMBL phase-4 records and keep the exact structures, formulations and routes. CellGemma scored 2,265 distinct structures against two human osteoclast input profiles and two maturation signatures. We took the six highest-ranked US-listed candidates and six score-independent controls into 256 longer responses, including untreated prompts. The experiment measured model repeatability on a bone-cell RNA task. The patient outcomes are fragility fractures, mobility and harms. [Catalogue and coverage](results/catalog_screen/REPORT.md) · [Frozen protocol](protocols/catalog_screen.md)

Use a marketed antifracture drug to anchor the clinical endpoint. Search bone-cell studies for a peptide with a measured functional effect and supplement trials for a defined formulation and population. Osteoclast resorption and osteoblast formation need different controls. [Shared candidate search and ranking protocol](research/PROTOCOL.md)

## Candidate leaderboard

**Earlier screens.** The tables preserve the original rankings and their endpoints. See the [Treatment decisions and model results](research/treatment/README.md) for which compounds merit follow-up now.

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

Verify the response of human osteoclasts to zoledronic acid and raloxifene by measuring resorbed area and viable cells. Compare losartan with EXP3174 only where measured exposure and functional data are available. The RNA result alone earns neither an assay slot nor a claim about fracture prevention. [Treatment decisions and model results](research/treatment/README.md)

## Evidence and reproduction

Run `python3 -B research/build.py --check` from the repository root to verify the scored round and report. The JSON includes each selected identity, outcome and input hash. [Machine-readable leaderboard](docs/leaderboard.json) · [Round adapter](research/round.py) · [How to score the next round](research/PROTOCOL.md#replay-or-open-a-round)

[Full catalogue study](results/catalog_screen/REPORT.md) · [Trained networks](STATUS.md#trained-networks) · [Reproduce the underlying screens](README.md#searching-approved-drugs)
