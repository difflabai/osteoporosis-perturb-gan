# What our osteoporosis search found

**No. The growth tests disagreed.** **Azacitidine** looked promising once. Two other tests found much less cell growth at the same drug level. We’d set it aside. We found no evidence here that it prevents fractures. [Growth comparison](../growth_panels/README.md) · [Original gene chart](../../../docs/gene-levels.svg)

[Search all 329 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Product IDs and routes](products.csv) · [Original measurements and ranks](assays.csv)

This page describes the original 186-medicine model test. The wider search includes 143 more medicines that lacked a result at the level needed for ranking.

## Two related drugs

Our target was the RNA change as human bone-removing cells mature. Eight people contributed day-nine samples and five contributed baseline samples. We looked for drugs pushing in the other direction in THP1 leukemia cells. Slowing normal cell maturation could also impair healthy bone remodeling.

Of 186 listed medicines, 22 passed at 10 µM. Both runs found the same two hits, **azacitidine** (ranks 4 and 5) and **crizotinib** (3 and 1). Both missed at the lower concentration. Decitabine ranked 42nd and 30th. In an exploratory look across concentrations in the LJP008 series, the first passing levels differed by ninefold. The tested concentrations alone cannot tell us the relative potency of the drugs.

| Nominal concentration | Decitabine RNA score | Azacitidine RNA score |
| --- | ---: | ---: |
| 0.04 µM | 0.025 | −0.004 |
| 0.12 µM | 0.043 | −0.029 |
| 0.37 µM | **0.090** | −0.009 |
| 1.11 µM | **0.096** | 0.057 |
| 3.33 µM | **0.142** | **0.097** |
| 10 µM | **0.097** | **0.143** |

Bold readings exceed the 0.07635 cutoff. One signature per drug and concentration contributes here. The signal at 10 µM for decitabine came with a growth warning. Its lower readings at 0.37 and 1.11 µM shared the same nearest growth measurement. They do not independently establish cell health. [Series and nearest measurements](series.csv.gz)

## Another view of maturation

We [rescored the same drug measurements](FOLLOWUP.md) against [GSE225974](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225974), eight blood mononuclear cell samples and eight osteoclast-like cell samples. We treated them as unpaired. Decitabine and azacitidine both opposed the second contrast at the main and lower concentrations. Crizotinib did not. This changes the reference cells, with no additional treated donors. [Results by compound](views.csv.gz)

Four drugs cleared the original RNA cutoff at both levels among 141 with a lower test. Colchicine, decitabine, pralatrexate and tirbanibulin all raised growth warnings at 10 µM. A separate scan of 1,235 adjacent concentration pairs in 178 drugs found six pairs from five medicines with both RNA and growth support. None had two levels documented within the original free plasma reference. [All concentrations](concentrations.csv)

Both medicines are annotated as blocking DNMT1 and DNMT3A, but they also belong to the same chemical family. This limits what their agreement tells us about the mechanism. We found target and action records for 152 of 186 medicines in [Open Targets](https://platform-docs.opentargets.org/drug). [All annotations](mechanisms.csv) · [Counts by target](target_counts.csv)

## Exposure and harm

- The [decitabine label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=358764ca-4c69-d516-af0c-bf8a348d26ca) reports a mean peak of 147 ng/mL in one intravenous regimen, about **0.64 µM** total using molecular weight 228.21. Binding was below 1%. That exceeds the 0.37 µM signal but falls short of 1.11 µM. The reported half-life was about half an hour. A 24-hour cell test is a very different exposure. Serious, sometimes fatal bone marrow suppression is a major concern.
- The [azacitidine label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3495a71a-cc04-4776-851f-f185956f32af) reports a mean peak of 750 ng/mL and a half-life of 41 minutes after subcutaneous administration. Anemia, low white blood cell counts and low platelets matter. Neither label supplies evidence of sustained active concentrations in bone for this purpose.
- **[Gemcitabine](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=dc02a23b-3ff9-4441-aa91-8e9e629a7315)** was the only drug to pass the two RNA tests within a prior free plasma estimate. Just 71 drugs had both readings. The median [secondary growth signal](https://depmap.org/repurposing/) was about 8% and 5% of control at the closest anchors. The comparison failed the 80% minimum. Growth in a panel of cancer cells cannot establish bone safety.

## Do lower readings hold up?

Of 428 tested concentrations in 93 medicines at or below our free plasma reference, 11 passed the RNA test. **Albendazole** at 0.123 µM and **acetazolamide** at 0.769 µM also had growth support. Neither had another series that close to the same concentration. At the next higher tested level, albendazole raised a growth warning and acetazolamide missed on RNA.

The ParticleGAN reconstruction of the maturation pattern retained those two readings and added **vorinostat** at 0.12 µM. Its score shifted from 0.07570 to 0.07662, barely crossing the 0.07635 cutoff. That is too little to change the decision.

We compared nearby concentrations across experiment series. We required at least two series, with every reading passing on RNA and growth. None qualified, using a factor of 1.10 or either sensitivity check at 1.05 and 1.20. A missing repeat leaves the result open. A conflicting repeat reduces confidence. These are exploratory checks.

[Every concentration within the reference](in_range.csv) · [Nearby readings](nearby.csv) · [Individual series](series.csv.gz) · [Comparison rules](FOLLOWUP.md)

## What about cells that form bone?

We linked the current screen to our [earlier analysis of bone-forming cells](../morphology/README.md) by matching full chemical structures. Four of the 186 listed drugs had a match among those 79 compounds. **Azacitidine and decitabine were the only two to pass both the main RNA test and the earlier marker and cell activity test.** They are related drugs and we had already seen these historical measurements.

| Drug | Main RNA test | Formation marker | Initial cell activity | Day 14 cell activity | Earlier test |
| --- | --- | ---: | ---: | ---: | --- |
| Azacitidine | Pass | 141% | 86% | 112% | Pass |
| Decitabine | Pass | 251% | 125% | 92% | Pass |
| Gemcitabine | Pass | 356% | 117% | 75% | Miss |
| Valproic acid | Miss | No reading | 55% | 75% | Miss |

We estimated percentages of control from the [published figures](https://pmc-oa-opendata.s3.amazonaws.com/PMC6215020.1/41598_2018_34511_MOESM1_ESM.pdf). We required a day-14 marker at least as high as control and metabolic activity at least 80% at both readings. The marker was alkaline phosphatase activity per unit of DNA. The metabolic test cannot rule out cell damage. Gemcitabine had the highest marker and missed on cell activity.

The [human stromal cell screen](https://doi.org/10.1038/s41598-018-34511-7) used 24 hours of pretreatment before differentiation. We [found the reported levels](../cell_checks/README.md) for decitabine (2.5 µM) and gemcitabine (0.07 µM). The supplement does not establish the concentrations for azacitidine or valproic acid. This comparison cannot show more mineral deposition, less bone removal or fewer fractures.

[All four matches](other_cells.csv) · [Figure readings](../morphology/readings.csv) · [Earlier decisions](../feedback/within/development.csv)

## What would change the decision?

Look for the same effect with a better safety margin and evidence of less bone removal by viable cells, together with preserved formation. A fracture claim needs measured outcomes in people.

## What ParticleGAN did

A model trained on responses in PC3 cells found **five of ten** RNA hits. ParticleGAN found **two of ten** in each list, with four names in common. Substituting measured profiles for generated ones preserved each list. The original repeat failed numerically. We [fixed a retry rule](PROTOCOL.md#numerical-amendment-before-opening-outcomes) before scoring. Reversing the training examples let it finish. Treat this as a sensitivity check.

We used [ParticleGAN 0.18.1](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.18.1) twice.

1. **Represent cells.** We trained on groups of donors and checked the generated profiles at three points in training. All 18 [comparisons](refits.csv) reproduced the profiles from our earlier study. That let us reuse [CellGemma](https://huggingface.co/google/cellgemma-e4b) outputs for those exact inputs. We also tried measured profiles and drug descriptions alone. Simulated cells add no donors.
2. **Combine evidence.** We gave our models 16 ways to score a drug using chemical structure, our assay networks, CellGemma and measured responses in two other cell lines. We kept the best 24 of 64 weight combinations on development drugs. ParticleGAN learned from those examples and proposed new combinations over 1,200 steps. We chose a rule on separate development families, then used it to rank the listed medicines.

We kept all 170 listed chemical families and all families with an earlier approval record out of response training. That left 212 development compounds. We saved [ten choices per method](../../rounds/2026-12-15-products/picks.json) before opening the comparison. Some compounds featured in earlier analyses or may have been seen in pretraining. This is a retrospective test.

[All 33 lists scored](performance.csv) · [Drug rankings](rankings.csv) · [Inputs](inputs.csv) · [Training history](search.csv) · [Weights](weights.csv) · [Full results](results.json)

## What the scores mean

- **Listed.** We matched 186 ingredients by name or parent compound to single-ingredient human products in [Canada](https://www.canada.ca/en/health-canada/services/drugs-health-products/drug-products/drug-product-database/extracts.html) or the [US](https://www.fda.gov/drugs/drug-approvals-and-databases/national-drug-code-directory) with comparable drug measurements. These December 2026 listings cannot establish local stock, exact formulation or suitability. Coverage outside these two countries is unknown.
- **RNA.** The score measures how closely [measured gene activity](https://pmc.ncbi.nlm.nih.gov/articles/PMC5990023/) points opposite the study pattern. The main test uses 10 µM for 24 hours. The cutoff here was about 0.07635. We required a score above both 0.05 and the 90th percentile on development drugs. This is a similarity score, with no direct interpretation as a percentage of recovery.
- **Exposure.** We checked two concentrations at or below the [estimated free plasma peak](https://www.nature.com/articles/s41467-023-40064-9), then looked for at least 80% of control in a separate [growth assay](https://depmap.org/repurposing/) at nearby levels. Concentrations reaching the relevant tissue could differ. Missing measurements remain unknown.

[Study rules](PROTOCOL.md) · [Exploratory checks](FOLLOWUP.md) · [How to reproduce this](REPLAY.md) · [Back to the report](../../../RESEARCH.md)
