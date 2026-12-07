# Who benefits from geriatric care after hip fracture?

Pre-fracture dementia identified people at higher risk of delirium in Boston and Oslo. It gave little guidance on who could safely forgo a geriatric service. In a third randomized trial in Umeå, patients with dementia spent an average of 3.2 days with postoperative delirium on the multidisciplinary ward and 12.8 days with usual orthopedic care. The decision also concerns mobility, complications during recovery and what support a patient needs on leaving hospital. [Boston trial](https://pubmed.ncbi.nlm.nih.gov/11380742/) · [Oslo trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC4022270/) · [Umeå primary report](https://www.diva-portal.org/smash/get/diva2%3A985561/FULLTEXT01.pdf#page=6)

## Delirium during the admission

| Trial and pre-fracture status | Usual care | Geriatric service | Absolute reduction, percentage points (95% CI) |
| --- | ---: | ---: | ---: |
| Boston, without dementia | 10/28 | 7/36 | +16.3 (−5.4 to +37.1) |
| Boston, with dementia | 20/29 | 13/21 | +7.1 (−18.1 to +32.2) |
| Oslo, without dementia | 26/83 | 21/83 | +6.0 (−7.6 to +19.4) |
| Oslo, with dementia | 60/79 | 59/80 | +2.2 (−11.2 to +15.5) |

The estimated benefit in people with dementia minus that in people without dementia was −9.2 points in Boston (approximate 95% CI −41.9 to +23.9) and −3.8 points in Oslo (−22.8 to +15.2). Both intervals include clinically meaningful effects in either direction. Positive absolute reductions in the table favor geriatric care. We calculated Newcombe score intervals for independent risk differences and combined their asymmetric limits for the interaction. These exploratory intervals have no multiplicity adjustment. [Boston, Table 4](https://onlinelibrary.wiley.com/doi/10.1046/j.1532-5415.2001.49108.x) · [Oslo, additional file 1b](https://pmc.ncbi.nlm.nih.gov/articles/PMC4022270/#S1) · [Calculations](results.json)

Boston randomized 126 patients. The published subgroup table classified 114, leaving five consultation patients (none with delirium) and seven controls (two with delirium) without pre-fracture classification. The four observed subgroup denominators are the unique integers consistent with the counts, rounded percentages and subgroup totals. Assigning each unclassified patient to either dementia group puts the Boston benefit in the dementia group between −3.1 and +21.0 points, before sampling uncertainty. Boston used a proxy rating of pre-fracture function to classify dementia. In Oslo two specialists assessed pre-fracture dementia. Of 332 randomized, 329 entered the reported analysis, and four controls lacked delirium assessments. Assigning all possible outcomes to the three missing controls with dementia puts that subgroup's benefit between −0.6 and +3.1 points, before sampling uncertainty. [Source checks](verify_sources.py) · [Published Oslo supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC4022270.1/1741-7015-12-63-S1.docx)

## What did the service change?

- **Boston offered proactive daily geriatric consultation.** Among all randomized patients, delirium occurred in 20/62 with consultation and 32/64 with usual care. Severe delirium occurred in 7/60 and 18/62. Median length of stay was five days in both arms. Clinicians saw 61% of consultation patients before surgery and all within 24 hours after surgery. The teams acted on 77% of recommendations. [Marcantonio et al.](https://pubmed.ncbi.nlm.nih.gov/11380742/)
- **Oslo compared two hospital wards.** Patients received comprehensive pre- and postoperative geriatric assessment with daily interdisciplinary meetings or local orthopedic care. Any delirium during admission included illness already present before surgery. At discharge, 22/80 versus 39/82 patients with dementia were recorded as still delirious. Median stays in this subgroup were 11 and seven days, respectively, so discharge provided extra time for recovery in the geriatric arm. Across all participants, the trial found little difference in its primary four-month cognitive outcome (mean difference 1.8 points, 95% CI −5.9 to +9.5), and four-month mortality was 17% versus 15%. [Watne et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4022270/)
- **Umeå tested a postoperative multidisciplinary ward program.** The team trained staff, mobilized patients early and investigated and treated complications. Delirium was documented after surgery in 56/102 versus 73/97 patients. Among patients with dementia, none in the intervention group and 15 controls were delirious on discharge. Mean stays in the whole trial were 28 versus 38 days. The dementia subgroup report also found better recovery of pre-fracture indoor walking at four months and pre-fracture daily activities at twelve months. These two papers cover the same trial. We could verify subgroup counts at discharge and whole-trial postoperative counts in the original reports. We could not independently verify all four acute subgroup counts in the original table, so this cohort contributes clinical evidence outside the model evaluation. [Lundström et al.](https://pubmed.ncbi.nlm.nih.gov/17607084/) · [Stenvall et al.](https://pubmed.ncbi.nlm.nih.gov/21930310/)
- **Trondheim directly tested mobility.** Among home-dwelling patients aged at least 70 who could walk ten metres before fracture, comprehensive geriatric care improved the mean four-month Short Physical Performance Battery score from 4.38 to 5.12 (difference 0.74, 95% CI 0.18 to 1.30). The eligibility criteria limit transfer to previously nonambulatory people or nursing-home residents. [Prestmo et al.](https://pubmed.ncbi.nlm.nih.gov/25662415/)

## Does a model improve the access decision?

Each trial provided predictions for the other trial. Four published cells summarize each study's joint outcomes, covering 114 classified Boston patients and 325 assessed Oslo patients. The model receives only the care assignment and pre-fracture dementia category. The clinical threshold was a predicted reduction of at least 10 percentage points within a subgroup. This is a service-planning illustration. No patient-level counterfactual outcome is observed.

| Source-only forecast | Held-out Brier error | Mean absolute error in subgroup benefit (points) |
| --- | ---: | ---: |
| Arm average over dementia status | 0.2565 | 10.55 |
| Observed arm and dementia subgroup frequency | 0.2033 | 7.55 |
| Usual-care subgroup risk assigned to both services | 0.2037 | 7.89 |
| Primary ALZ ParticleGAN | 0.2122 | 7.95 |
| Challenger ALZ ParticleGAN | 0.2136 | 7.37 |

Brier error weights each assessed patient once. Benefit error weights each trial and subgroup equally. Lower values are better. The challenger’s slightly smaller benefit error still left its predicted benefits below the access threshold in both trials. Its largest was 9.99 points, illustrating how unstable a decision at this cutoff can be.

| Held-out trial | Who the primary model would offer the service to | Expected delirium with that decision | Offer to everyone | Offer to nobody |
| --- | --- | ---: | ---: | ---: |
| Boston | Neither subgroup | 50.3% | 38.1% | 50.3% |
| Oslo | People without pre-fracture dementia | 50.1% | 49.0% | 53.2% |

These estimates standardize the randomized arms' observed risks to the same dementia mix within each trial. Differences carry the sampling uncertainty shown above. The primary model assigned every patient with dementia to usual care in both settings. It would also have withheld consultation from Boston patients without dementia, whose measured risk reduction was 16.3 points. Selective access failed the prespecified criteria. [All subgroup predictions and policy estimates](results.json)

The observed rates come from different services and time windows in historical trials. In particular, sorting patients by their underlying probability of delirium cannot tell a service how much of that risk it can prevent. The UK NICE hip-fracture pathway calls for coordinated care including geriatric assessment from admission. The evidence here supports studying which extra components help, while tracking admission delirium, delirium at fixed follow-up times, mobility, length of stay and mortality. [NICE hip-fracture management, section 1.8](https://www.nice.org.uk/guidance/cg124/chapter/Recommendations#multidisciplinary-management) · [Prespecified access decision](PROTOCOL.md)

## Reproduction

From this directory, use Python 3.11 and the shared training environment. Source verification enumerates the Boston denominators and checks the Oslo supplement against its SHA-256 before reading the original table. Each training command verifies the current PyPI wheel and installed source against the ALZ specification. Replaying a fit compares all saved generator, critic and prior tensors and its four draw counts. Each of the four covariate patterns has one forecast for every assessed person with that pattern. The publications supply aggregate counts.

```sh
python -m pip install -r ../replication_priorities/risk_readout/requirements.txt
python -B verify_sources.py
for source in boston oslo; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$source" "$variant" "$seed"
    done
  done
done
python -B evaluate.py
```
