# Fracture prevention during aromatase inhibitor therapy

A normal baseline lumbar-spine bone density did not identify a group with negligible fracture benefit in ABCSG-18. Among 1,872 postmenopausal women with a spine T-score of −1 or higher, the estimated three-year first clinical fracture risk was **9.4% with placebo and 4.2% with denosumab**. The reduction was 5.2 percentage points, or about 52 fewer women with a fracture per 1,000 assigned to the drug. Women with lower spine density also benefited. Whether the two reductions differ remains uncertain. [Primary trial](https://pubmed.ncbi.nlm.nih.gov/26040499/) · [Randomized curves by bone density, Figure S2](https://ars.els-cdn.com/content/image/1-s2.0-S0140673615609953-mmc1.pdf#page=62)

## Who had a fracture

ABCSG-18 randomized 3,425 postmenopausal women receiving adjuvant aromatase inhibitors for early hormone receptor-positive breast cancer. Five withdrew permission to use their data. The 3,420 in the analysis received assignment to denosumab 60 mg or placebo every six months. The endpoint was the first symptomatic, radiographically confirmed clinical fracture, excluding skull, face, fingers and toes. At the primary analysis, first clinical fractures following a fall from standing height or less occurred in 51/1,711 assigned denosumab and 100/1,709 assigned placebo. The primary endpoint also included other trauma and pathologic fractures. [Study methods and Figure 2](https://www.abcsg.org/wp/wp-content/uploads/2015/04/The-Lancet-online-June-1-2015.pdf#page=7) · [Trauma severity, Table S6](https://ars.els-cdn.com/content/image/1-s2.0-S0140673615609953-mmc1.pdf#page=13)

| Baseline lumbar-spine T-score | First fractures by primary analysis, denosumab / placebo | Three-year risk, denosumab / placebo | Three-year absolute reduction (approx. 95% interval) | Published hazard ratio (95% CI) |
| --- | --- | --- | --- | --- |
| ≥ −1 | 43/938 vs 92/934 | 4.2% / 9.4% | 5.2 points (2.4 to 8.0) | 0.44 (0.31 to 0.64) |
| < −1 | 49/773 vs 84/775 | 5.9% / 9.8% | 3.9 points (0.6 to 7.1) | 0.57 (0.40 to 0.82) |

Median study time at the primary analysis was 38 months. The table’s event counts cover follow-up to the data cutoff. The three-year estimates use the Kaplan–Meier curves to account for censoring. Weighting the subgroup curves by their representation in each arm reproduces the published overall risks to one decimal place (5.0% and 9.6%). The estimated difference between the two absolute reductions was 1.3 points (approximate 95% interval −2.9 to +5.6). This trial provides little support for ranking the two groups by treatment benefit. [Source counts and curves](sources) · [Trial Figure 2](https://www.abcsg.org/wp/wp-content/uploads/2015/04/The-Lancet-online-June-1-2015.pdf#page=7)

## What a bone-density-only rule would miss

With the trial’s mix of patients, applying the denosumab risk in both groups gives about 50 first fractures per 1,000 women over three years. Applying it only below −1 gives 78 per 1,000, and applying placebo risks throughout gives 96. The difference between offering in both groups and offering only below −1 was **28 fewer first fractures per 1,000 women** (approximate interval 13 to 44) and 547 additional women offered treatment per 1,000. These are standardized estimates assuming trial-like uptake, follow-up and outcomes. Actual access rules were not randomized. A map from individual fracture risk and patient preferences to net benefit would also require harms, competing events and the ability to continue or transition treatment. [Policy estimates](results.json)

A single lumbar-spine value cannot implement current fracture-risk assessment. The joint bone and cancer societies’ algorithm uses the lowest spine or hip T-score, other risk factors and change during endocrine treatment. The US label covers increasing bone mass in women at high fracture risk receiving adjuvant aromatase inhibitors. Individual hip measurements and clinical risk factors were unavailable in these subgroup reports. They cannot establish which patients meet the full criteria. [Joint position statement](https://pmc.ncbi.nlm.nih.gov/articles/PMC12301826/) · [FDA prescribing information](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/125320s224lbl.pdf)

## How the forecasts affected the decision

ParticleGAN learned the distribution of time to first fracture in each randomized arm using only the other bone-density stratum. For women with normal spine density, the primary model predicted 9.6% three-year risk for either assignment. For the lower-density group it predicted about 7.8% for each. The model recovered some background risk and lost nearly the entire randomized treatment difference. The simpler forecast carried the two observed training-arm curves into the held group and preserved most of the effect. Each model was evaluated in two disjoint groups from a single trial. [Archived forecasts](fits) · [Held-group scores](results.json)

| Forecast | Predicted benefit when holding out T-score ≥ −1 | Predicted benefit when holding out T-score < −1 | Mean landmark Brier score |
| --- | ---: | ---: | ---: |
| Other stratum’s two randomized curves | 3.85 points | 5.20 points | 0.04540 |
| Other stratum’s average curve for both arms | 0.00 points | 0.00 points | 0.04572 |
| ParticleGAN primary | 0.00 points | 0.012 points | 0.04587 |
| ParticleGAN challenger | 0.00 points | 0.452 points | 0.04581 |

For any minimum absolute benefit, a rule offers treatment when its forecast in the table is at or above the threshold. At the prespecified illustrative threshold of three percentage points, both ParticleGAN settings would offer it in neither group. Transferring the observed randomized curves would offer it in both. Small differences in average prediction error obscure this difference in treatment decisions. The three-point cutoff illustrates the consequence of prediction error and has no status as a clinical threshold. [Protocol](PROTOCOL.md)

## What changed with longer follow-up and a different regimen

At 11 years, ABCSG-18 estimated first clinical fracture risks of 15.9% after assignment to denosumab and 19.2% after assignment to placebo. Later treatment included crossover and other antiresorptives. In the analysis after treatment ended, the investigators recorded more multiple clinical vertebral fracture events after denosumab (14 versus four). Planning the transition to another antiresorptive when stopping is part of the treatment decision. The US label also carries a boxed warning about severe hypocalcemia in advanced kidney disease. The initial ABCSG-18 report found similar serious adverse event rates, about 30% in each group, and no adjudicated jaw osteonecrosis. [Long-term ABCSG-18](https://evidence.nejm.org/doi/full/10.1056/EVIDoa2200162) · [FDA label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/125320s224lbl.pdf) · [Primary safety report](https://pubmed.ncbi.nlm.nih.gov/26040499/)

D-CARE tested 120 mg every three to four weeks initially, then every 12 weeks, in women with higher-risk early breast cancer. The exploratory risk of first fracture before bone metastasis was lower with denosumab (hazard ratio 0.76, 95% CI 0.63 to 0.92). The primary bone-metastasis-free survival result was inconclusive (HR 0.97, 0.82 to 1.14). Adjudicated jaw osteonecrosis affected 122/2,241 denosumab recipients and 4/2,218 placebo recipients. Treatment-emergent hypocalcemia affected 152 and 82, respectively. Those harms belong to the D-CARE population and schedule. [D-CARE randomized trial](https://pubmed.ncbi.nlm.nih.gov/31806543/) · [Prespecified exploratory fracture endpoint](https://pubmed.ncbi.nlm.nih.gov/34185259/)

## Reproduction and uncertainty

The extraction script checks the two source PDFs by SHA-256, reads figure axes and vector steps, and verifies event counts in the main paper against the supplement. The stored risks are graph readings. Independent raster readings at six times in each of the four curves agreed within plotting resolution. Point estimates assume the censoring conditions of the Kaplan–Meier analysis. Intervals for absolute effects use an upper bound on the Greenwood variance within each six-month interval, independent randomized arms and a normal approximation. For a risk set of size `r` with `d` events, the Greenwood summand is `(d/r)/(r−d)`. Within each interval, its summed numerator is at most the cumulative hazard increment. The interval-end risk set times the interval survival ratio bounds the denominator from below even for a failure at the endpoint. Multiply the sum of these bounds by squared survival and add arm variances for the risk difference. Confidence intervals are approximate and pointwise. [Extraction](extract.py) · [Evaluation](evaluate.py)

The eight fits used ParticleGAN 0.16.2, both ALZ variants, seeds 22 and 251, 3,000 updates and 4,096 final draws per arm. They represent the three-year outcome in four ordered categories. The 10,000 mass units per randomized arm encode the Kaplan–Meier distribution, independently of patient counts. Group-level expected Brier scores use each held arm’s observed risk at each annual landmark, weighted by enrollment. A fresh replay verifies predictions and final weights. The source plots were available at design time. There was no individual participant dataset or external validation of the treatment rule. [ALZ formulation](../replication_priorities/inputs/formulation.json) · [Saved weights](weights) · [Model dependencies](../replication_priorities/risk_readout/requirements.txt)

With Poppler 26.01 and the pinned model environment, run from this directory after downloading the primary manuscript and appendix linked above.

```sh
python extract.py /path/to/abcsg.pdf /path/to/appendix.pdf
for stratum in normal lower; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python fit.py "$stratum" "$variant" "$seed" || exit 1
    done
  done
done
python evaluate.py
```
