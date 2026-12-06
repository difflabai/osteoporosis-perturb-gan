# Screening 2,265 approved-drug structures for osteoporosis research

**No drug met the prespecified rule for advancing to a bone-resorption assay.** We scored 2,265 distinct drug structures, including 1,520 linked to active US listings. We then generated 256 longer CellGemma responses for six US-listed leaders, six comparison drugs selected independently of score, and matched untreated controls. The evidence concerns predicted RNA shifts in human osteoclast profiles. Bone resorption and fractures remain unmeasured. [Frozen decision rule](../../protocols/catalog_screen.md) · [Decision and checks](decision.json)

**Identity correction.** The structure entered under sodium gluconate, ChEMBL2068884, has two fewer hydrogen atoms and a different full InChIKey from registered sodium gluconate. The reported ranks apply only to the encoded structure. The marketed ingredient needs a new structure-specific prediction before it can be considered a screen lead. [Molecular audit and registry records](../../research/molecular_counterscreen/README.md)

**Technetium Tc-99m medronate produced the most consistent RNA signal.** It ranked first of twelve in three settings and sixth in the fourth. It beat the matched untreated score in at least six of eight draws in every setting, including eight of eight in two. The protocol required a top-three rank in every setting. Its FDA label identifies it as a diagnostic bone-imaging agent. Alpelisib ranked third in three settings and tenth in the fourth. Butoconazole, the catalogue leader, ranked fourth to ninth in the longer test. [Per-drug results](confirmation_by_context.csv) · [FDA medronate label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2025/018107s017lbl.pdf)

The six leaders averaged rank **4.96 of 12**, compared with **8.04** for the six comparison drugs, and the leaders had a better mean rank in each of the four settings. Rankings from the first four versus last four seeds correlated 0.66–0.84. This gives some evidence that the fast screen enriched this small panel for the model’s predicted response. It also shows why the top catalogue name alone is a poor basis for choosing a drug. Each response matched at least 130 measured genes, and 252 of 256 reached the 512-token cap. [Group results](confirmation_groups.csv) · [Repeatability](confirmation_repeatability.csv) · [Generated responses](confirmation/)

![Rank of each of the twelve drugs across both osteoclast profiles and both maturation signatures](confirmation_ranks.png)

## Catalogue inference

CellGemma scored 2,265 structures on both osteoclast profiles, yielding 9,060 scores across the four profile/signature combinations. In 305 structures the score exceeded the matched untreated prompt in all four. The six highest US-listed structures were butoconazole (global rank 1), alpelisib (2), cobimetinib (4), carboplatin (6), technetium Tc-99m medronate (7) and sodium gluconate (8). The model used no therapeutic indication to make these selections. [All scores](first_pass_scores.csv) · [Global ordering](ranking.csv) · [Selection and calibration](first_pass_decision.json)

The fast readout failed its calibration against the earlier full responses on all four comparisons. Across the same 14 drug identities, correlations ranged from −0.62 to 0.31. Thirteen of 14 names were identical between panels, and all 14 SMILES strings differed as text. With the exact original name and structure strings restored, correlations ranged from 0.17 to 0.40. The choice of prompt and the use of a first-gene readout therefore limit interpretation of the ranking. A low catalogue rank gives weak grounds for ruling a drug out. [Calibration by setting](pilot_calibration.csv)

The US listing for butoconazole is vaginal. Sodium gluconate appears in injectable and irrigation products. The PubChem SMILES used for carboplatin and technetium Tc-99m medronate encode disconnected fragments. The model sees those text representations of the compounds, and its RNA score contains no measurement of systemic or bone exposure. [Structures used for the 12 drugs](confirmation_panel.csv) · [US listings and routes](us_listings.csv)

## How the fast screen compared with full generation

| Input profile and signature | Correlation with archived full-response ranking of 14 drugs, catalogue prompts | Same comparison, original prompts | Fresh full responses, first four vs last four seeds | Mean full-response rank of six leads | Mean full-response rank of six comparison drugs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Day 9 / paired | 0.31 | 0.40 | 0.82 | 6.33 | 6.67 |
| Day 9 / independent | -0.62 | 0.17 | 0.66 | 4.33 | 8.67 |
| OC-like / paired | -0.28 | 0.23 | 0.84 | 5.17 | 7.83 |
| OC-like / independent | 0.11 | 0.33 | 0.78 | 4.00 | 9.00 |

The two calibration columns use Spearman rank correlation across 14 drugs. The prespecified minimum was 0.50 in all four settings. The third column of correlations measures repeatability in the separate 12-drug confirmation. Rank 1 is best. [Calibration](pilot_calibration.csv) · [Repeatability](confirmation_repeatability.csv) · [Group comparison](confirmation_groups.csv)

## The 12 drugs with full responses

| Drug | Selection | Catalogue rank of 2,265 | Day 9 / paired | Day 9 / independent | OC-like / paired | OC-like / independent | Fewest wins over untreated in any setting, of 8 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| butoconazole | lead | 1 | 6 | 9 | 4 | 8 | 1 |
| alpelisib | lead | 2 | 10 | 3 | 3 | 3 | 5 |
| cobimetinib | lead | 4 | 12 | 2 | 12 | 6 | 0 |
| carboplatin | lead | 6 | 7 | 4 | 5 | 2 | 3 |
| technetium Tc-99m medronate | lead | 7 | 1 | 1 | 6 | 1 | 6 |
| sodium gluconate | lead | 8 | 2 | 7 | 1 | 4 | 2 |
| tipiracil | comparison | 1112 | 8 | 10 | 9 | 9 | 0 |
| amcinonide | comparison | 65 | 3 | 8 | 2 | 7 | 0 |
| axitinib | comparison | 458 | 9 | 6 | 10 | 11 | 1 |
| trifluridine | comparison | 2043 | 5 | 11 | 7 | 10 | 1 |
| gadoteridol | comparison | 1004 | 11 | 12 | 8 | 12 | 0 |
| octocrylene | comparison | 230 | 4 | 5 | 11 | 5 | 1 |

Each of the four middle columns ranks the drug against the other eleven using its average predicted RNA score above the matched untreated controls. Each drug occupied all eight prompt positions over the eight seeds. [Individual draws and controls](confirmation_draws.csv) · [Scores by context](confirmation_by_context.csv) · [Decision](decision.json)

## Where the earlier panel landed

Losartan ranked 1,607 of 2,265. In the same ordering, telmisartan ranked 938, alendronic acid 132, zoledronic acid 712 and raloxifene 1,995. The ordering uses the fast RNA readout. [All 2,265 ranks and registry IDs](ranking.csv) · [Original 14-drug full responses](../inference_drug_panel/REPORT.md)

## Catalogue and representation

| Coverage question | Count |
| --- | ---: |
| Distinct structures eligible for CellGemma after reconciling both registries | 2,265 |
| Structures linked to an active US ingredient label | 1,520 |
| Other eligible structures from ChEMBL's worldwide phase-4 records | 745 |
| Active US ingredient labels fully mapped to one or more structures | 1,653 of 1,730 (95.5%) |
| ChEMBL phase-4 records represented after name and structure reconciliation | 3,315 of 4,225 (78.5%) |
| ChEMBL records lacking a usable named structure | 608 |
| ChEMBL records excluded for recorded withdrawal with no matching active US listing | 302 |

The worldwide input is ChEMBL release 37, filtered at maximum development phase 4. The US input is the 2026-12-02 openFDA Orange Book snapshot. It contains 25,660 active prescription and OTC product listings and 1,730 distinct active-ingredient labels. These registries overlap. Brand names, strengths, routes, multiple approvals and salt forms explain why product counts differ from the number of inputs to the model. Ingredients of identifiable combinations were considered individually. [ChEMBL drug data](https://chembl.gitbook.io/chembl-interface-documentation/frequently-asked-questions/drug-and-compound-questions) · [FDA Orange Book files and field definitions](https://www.fda.gov/drugs/drug-approvals-and-databases/orange-book-data-files)

The structural crosswalk prefers a named ChEMBL parent with a SMILES representation, retains a defined form where the parent structure is missing, and collapses identical full InChIKeys. Preferred names take precedence over synonyms. A unique PubChem exact-name structure can fill gaps. Some salts without curated parent links remain distinct structures. An active FDA label can retain a drug with a withdrawal elsewhere. A ChEMBL phase-4 record alone establishes historical development status. Current marketing across all countries and pharmacy stock are unknown. Registry structures for some mixtures and kits represent a component or reference form. Antibodies such as denosumab and romosozumab have no matching small-molecule representation here. [FDA ingredient crosswalk](fda_final.csv) · [ChEMBL record accounting](chembl_final.csv) · [PubChem lookup specification](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest) · [Frozen structure list](library.csv)

The US availability table records the active ingredient labels, routes and number of active product listings for each of the 1,520 US-linked structures. For a compound supplied in a combination, its listing count includes the combination product. The score uses the same nominal 1 µM concentration for every drug. A route such as ophthalmic or topical can therefore matter when interpreting a high score. [US labels and routes](us_listings.csv)

The 95.5% figure uses active Orange Book ingredient labels as its denominator. A census of US-available drugs would also need biologics licensed in the Purple Book and products marketed under OTC monographs. An ingredient from these groups can still enter our library through ChEMBL. Investigational compounds fall outside the approved-drug search. [FDA Purple Book](https://purplebooksearch.fda.gov/) · [FDA description of OTC monograph coverage](https://www.fda.gov/media/184573/download)

## What a model score measures

Every included name and structure is inserted into the full 1,000-source-gene CellGemma prompts from our previous experiments. The only added information in the first pass is a plus or a minus sign at the first predicted residual position. We compute the probability of the next gene for each sign, normalizing over the 17,524 model tokens that individually encode genes measured in both datasets. The two distributions give an expected expression change against each measured maturation signature. Higher values indicate that genes that rise during maturation are preferentially predicted down and those that fall are preferentially predicted up. The margin subtracts the score produced by the same prompt with no drug. Every structure gets both input profiles and both scoring signatures, yielding four marginal scores. Sorting by worst rank, then average rank, gives preference to consistency across these four views. [Frozen study design](../../protocols/catalog_screen.md) · [Source-resolution supplement](../../protocols/catalog_resolution.md) · [Individual model outputs](first_pass_scores.csv)

The first-pass computation uses direct forward evaluations on the full signed prompts. A test of a cache-reuse implementation disagreed with the direct evaluation by 0.036 score units on one pilot prompt and was discarded before ranking. The released first-pass files all use the direct implementation. The twelve-compound confirmation generates longer responses capped at 512 tokens with independent random seeds, then scores each response against the two expression signatures. Three leading compounds, three comparison drugs and two identical untreated prompts share each batch. The comparison group is selected by a fixed hash of structure IDs from the remaining US-listed pool. [Implementation](../../scripts/catalog_infer.py) · [Confirmation panel](confirmation_panel.csv)

After 1,456 structures, the remaining work moved to GPU 0 with a 12 GiB process budget. The highest observed process reading over the capped stages was 10,916 MiB (10.66 GiB). A model input scored one signed sequence at a time changed by as much as 0.081 compared with its original batch. We preserved the original batch shapes and staged weights from system RAM. On seven reference compounds, all 14 day-9 scores across the two maturation signatures matched the saved results exactly. The confirmation retains eight prompts per batch and processes the input in 128-token chunks before sampling. [Numerical checks](memory_parity.json) · [GPU memory measurements](gpu_usage.json)

All drug rankings are computed from the frozen model and untreated human expression profiles. Catalogue information establishes chemical identity and listing status. We supplied no published treatment effects or indication labels to the scoring or selection code. The pretrained model can carry prior drug information in its weights. A favorable RNA prediction can reflect cellular stress. This experiment measures neither bone resorption nor fractures.

Both model prompts represent averages of bulk human cultures. The paired signature measures day 9 against day 0 in five donors. The independent signature compares OC-like cultures with mixed peripheral blood mononuclear cells and includes a change in cell composition. Repeating a model draw tests sampling variability for the same input. It adds no new donors and no observed drug response. [Expression and prompt provenance](../inference_drug_panel/REPORT.md)

Google defines its model output relative to a dataset-wide perturbation response. We had no matched osteoclast drug-response dataset for estimating that response or fitting the expression decoder. The prompts therefore repeat the untreated profile in the mean-global field, and the scores use signed residual genes. The 512-token cap reads the leading portion of the response. These choices limit what the score can say about a drug’s effect size. [Google’s model card](https://huggingface.co/google/cellgemma-e4b) · [Prompt construction](../../scripts/screen.py)
