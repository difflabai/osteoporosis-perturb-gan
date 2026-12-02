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
