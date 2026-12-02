# Osteoporosis research status

## Drug selection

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

## Trained networks

| Question | Result | Decision |
| --- | --- | --- |
| Can a network predict osteoclast expression from culture day in a new donor? | Across eight held-out donors, the network's mean squared error was 0.08734 against 0.08717 for the day mean. The network won in two donors. | Use the observed day-specific mean as the reference. |
| Does the observed maturation signature transfer? | Across 16,724 shared genes, the discovery and external contrasts had Spearman correlation 0.396. Of the 512 shared genes with the largest absolute discovery changes, 425 agreed in direction (83.0%). The external contrast includes a change from mixed PBMCs to OC-like cultures. | The signature describes maturation and differences in cell composition. Direct resorption measurements remain necessary. |
| Can blood monocytes identify low BMD in a second population? | The neural ensemble and logistic regression reached AUROCs of 0.792 and 0.810 in 80 development subjects. Both scored 0.536 in 26 external subjects. The neural external 95% bootstrap interval was 0.310–0.774. | The external cohort provides little evidence of useful discrimination. |
| Do ParticleGAN profiles improve on empirical sampling? | All four fitted models scored worse on 16 held-out donors. Energy scores were 5.03 and 5.10 versus 4.42 for high BMD, and 4.11 and 4.31 versus 3.69 for low BMD. Lower is better. Across fits, 12.6–21.1% of generated coordinates fell outside the valid rank range. | Retain empirical profiles for this task. The 300-update generator pilot used one development split and two seeds per group. |

[Supervised training results](results/training.json) · [ParticleGAN comparison](results/generators/summary.json) · [Generated-coordinate check](results/generators/range_check.json)

## What evidence would change the decision?

A useful benchmark would predict how much bone human osteoclasts resorb after exposure to a drug, alongside cell viability and osteoblast function in independent donors. Freeze the compound ranking and its simple evidence-based comparator before reading the assay outcomes. Octreotide offers a published example for calibrating that endpoint. In human osteoclast cultures it reduced resorptive activity without an observed change in the number of mature cells. It was outside the 14-drug model panel. [Hansen et al., Figure 6](https://www.nature.com/articles/s41413-023-00312-6)

For losartan, the model used a nominal concentration of 1 µM for the parent molecule. Its prescribing information reports plasma free fractions of 1.3% for losartan and 0.2% for its active metabolite. Bone-site exposure and the metabolite's effect in this assay remain unknown. A useful exposure experiment would measure unbound drug in the assay and compare it with exposures achievable at tolerated doses, taking hypotension, renal effects and hyperkalemia into account. Clinical benefit would require evidence on fractures and function. [Losartan prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9949448f-c3b9-44ee-94ed-c1aca8c90f39)
