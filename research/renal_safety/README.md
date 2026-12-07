# Can a clinic forecast calcium risk after starting denosumab in advanced kidney disease?

In a Japanese cohort, 43 of 121 people receiving hemodialysis had a corrected calcium measurement below 8.5 mg/dL within four weeks of their first denosumab dose. A Taiwan-trained ParticleGAN forecast 15.7%, and the Taiwanese dialysis rate gave 17.8%. The observed 35.5% (95% Wilson interval 27.6–44.4%) exceeded both. Kidney stage alone gave too little information to use either forecast for staffing calcium surveillance or reducing follow-up. [Japanese cohort, Table 2 and Figure 3](https://doi.org/10.1038/s41598-020-59143-8) · [Taiwanese cohort, Tables 1 and 3](https://doi.org/10.3390/healthcare11030313)

## What monitoring and prevention can change

- **Starting calcium.** Among older US women on dialysis starting denosumab, 73 of 116 with low baseline calcium and 534 of 1,407 with study-defined normal baseline calcium developed severe hypocalcemia in 12 weeks. A baseline-low flag identified only 12.0% of the 607 observed cases. The study counted corrected calcium below 7.5 mg/dL or a primary emergency or hospital diagnosis. Weighted risk was 41.1% on denosumab versus 2.0% on oral bisphosphonates. Of the 607 affected denosumab users, 65 had a subsequent hospitalization and 33 had a seizure or ventricular arrhythmia diagnosis within 30 days of onset. [Bird and colleagues](https://jamanetwork.com/journals/jama/fullarticle/2814249)
- **Timing.** In the Japanese cohort the greatest mean decline was measured on day 5. That day's measurement was missing for 40% of dialysis and 64% of nondialysis patients. Figure 3b gives a median first detection at day 7 (IQR 5–21) on hemodialysis. Reading its six bars against all 121 participants gives approximately 6, 12, 2, 7, 5 and 7 people, or 39 of the 43 in Table 2. About 19 of the 43 detections (44%) are represented in the three bars around weeks 2–4. Four events have no reconciled timing under that reading. The figure records the first low **measurement** at intermittently sampled visits. It cannot identify the biological onset or how many complications another schedule would prevent. [Published Figure 3](https://www.nature.com/articles/s41598-020-59143-8/figures/3) · [Reproduce the chart reading](verify_sources.py)
- **A coordinated pathway.** Before and after a Taiwanese program introduced renal assessment, correction of pre-existing hypocalcemia, supplementation, dialysis adjustments and follow-up, corrected calcium below 7.0 mg/dL within 30 days fell from 9/132 to 1/119 people with advanced CKD or dialysis. The corresponding counts below 8.5 were 25/132 and 12/119. Patient selection, testing and calendar period also changed. The adjusted hazard ratio for the program was 0.15 (95% CI 0.02–1.23). The data support prospectively evaluating the whole pathway. Its individual components and causal effect remain uncertain. [Hsu and colleagues, Tables 3–4](https://doi.org/10.3390/healthcare11030313)

The US Prolia label carries a boxed warning for advanced CKD (eGFR below 30 mL/min/1.73 m², including dialysis). Before the treatment decision it specifies evaluation for CKD mineral and bone disorder using intact PTH, calcium and both vitamin D measures, consideration of bone turnover, and correction of pre-existing hypocalcemia. It calls for an experienced supervising clinician, adequate calcium and activated vitamin D, and serum calcium checks weekly through month one and monthly thereafter. FDA found severe events clustered most strongly in weeks 2–5. Stopping denosumab also requires a plan because vertebral fracture risk rises after discontinuation. The cohort forecasts provide no basis to relax the labeled monitoring. [Prescribing information, §§2.2, 5.1 and 5.6](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=49e5afe9-a0c7-40c4-af9f-f287a80c5c88) · [FDA safety review](https://www.fda.gov/drugs/drug-safety-communications/fda-adds-boxed-warning-increased-risk-severe-hypocalcemia-patients-advanced-chronic-kidney-disease)

## How well did each forecast travel?

The source-only fits used latest ParticleGAN 0.16.2 and the ALZ Unified v17 configuration, with both ALZ settings, both seeds, 3,000 updates, and 4,096 draws per kidney stratum per seed. Eight fits cover two definitions of the outcome. The archived settings match the ALZ reference byte for byte. The conditional generator, critic, trainer adapter, training settings and seeded CPU context match the corresponding ALZ implementation. The only conditioning variable was renal group. The input consists of published counts of unique participants. Expanded rows reproduce those counts, and model draws add no participants. Source probabilities were fixed before comparative scoring. The external study summaries and Japanese outcome counts were already public and reviewed. [Protocol](PROTOCOL.md) · [ALZ formulation](https://github.com/difflabai/alz-perturb-gan/blob/e5ff822aa95a283864ba13afb0cca6988307667d/research/replication_priorities/inputs/formulation.json) · [Training code](fit.py)

![First-dose observed calcium risks with 95% Wilson intervals and external source forecasts in Japan and the United States](external_risks.png)

**Taiwan to Japan.** The 30-day source had 3,208 participants. The four-week target had 324. Both used albumin-corrected calcium in three categories, ≥8.5, 7.0 to <8.5, and <7.0 mg/dL. Japan recorded 5/183, 6/20 and 43/121 below 8.5 across the three renal groups. Severe events below 7.0 were 0/183, 1/20 and 0/121, respectively. Taiwan recorded 7/101 below 7.0 in dialysis. The Japanese zero has a one-sided 95% exact upper bound of 2.45%. Differences in dialysis modality, patient selection, calcium testing and supplementation limit transfer. Nine Japanese dialysis patients fell below 7.5, and the investigators reported no related symptoms. [Source](https://doi.org/10.3390/healthcare11030313) · [Target](https://doi.org/10.1038/s41598-020-59143-8)

**Japan to the US single-dose study.** Separate fits used the Japanese counts for ≥8.0, 7.0 to <8.0 and <7.0 mg/dL. In the US pharmacology study, 4/38 participants with filtration ≥30, 3/9 with advanced nondialysis CKD, and 5/8 on dialysis had corrected calcium below 8.0 after a single 60 mg dose. The dialysis primary forecast was 12.3%, the raw forecast was 18.2% and the observed risk was 62.5% (95% Wilson interval 30.6–86.3%). The study followed participants for 16 weeks and amended its supplementation and eligibility criteria during enrollment. Its kidney groups used the Cockcroft–Gault equation. This is a test across different populations, care protocols and observation windows. [Block and colleagues, Table 4](https://doi.org/10.1002/jbmr.1613)

| Frozen method | Japan, three-category Brier | US, binary Brier |
| --- | ---: | ---: |
| ParticleGAN primary | 0.26432 | 0.18859 |
| ParticleGAN challenger | 0.26524 | 0.18597 |
| Raw rate in source stratum | 0.26799 | 0.18489 |
| Jeffreys-smoothed source stratum | 0.26650 | 0.17967 |
| Pooled source rate | 0.31442 | 0.19224 |

Lower scores are better within each column. In Japan the primary improved on the raw score by 0.00367 (approximate fixed-stratum 95% interval for the improvement 0.0023–0.0050). Its advantage over the challenger was 0.00092. The protocol required at least 0.005 against every alternative and dialysis error no larger than raw at both thresholds. Dialysis error at 8.5 was 19.8 percentage points for the primary versus 17.7 for raw. The primary failed both criteria. Later checkpoints reduced the Japanese test error and increased the US test error. Each archive preserves the prespecified final step. The paired intervals condition on the observed target groups and fitted forecasts. They omit between-study and training uncertainty. [All scores, dialysis forecasts and checkpoints](results.json)

## Do the human fracture data justify the risk?

In a 48-person randomized hemodialysis trial, lumbar spine bone density increased on both denosumab and IV alendronate. The study recorded two fractures on denosumab and one on alendronate over a year. During the first two weeks, with calcium and calcitriol supplementation, there were six low-calcium cases among 22 denosumab patients in the safety table and one among 24 on alendronate. High-calcium cases numbered two and nine, respectively. One asymptomatic severe low-calcium event detected on day 12 persisted for about three months. A trial of this size cannot establish comparative fracture prevention. [Iseri and colleagues, Table 3](https://onlinelibrary.wiley.com/doi/full/10.1002/jbmr.3676)

Among 1,032 Japanese dialysis patients initiating denosumab or oral bisphosphonates, an observational comparison estimated 5.3 fewer fractures per 100 over three years with denosumab (95% CI 0.6–11.3 fewer). Major cardiovascular events were estimated at 8.2 more per 100 (95% CI 0.2 fewer to 16.7 more). Clinical disease severity and metabolic risk were incompletely captured. These estimates and the short-term US calcium rates describe separate populations and outcomes. Net fracture benefit with tolerable harms in dialysis remains unresolved. [Masuda and colleagues](https://pubmed.ncbi.nlm.nih.gov/39761590/)

## Prospective check in PREFERRED-1

The Canadian randomized pilot compares a denosumab care pathway with usual care in maintenance hemodialysis. Its protocol includes weekly calcium checks through seven weeks after each injection. Recruitment and adherence are the primary endpoints. ClinicalTrials.gov listed the trial as active, no longer recruiting, with no posted results on December 7, 2026. Its last posted update was May 31, 2025. We located the protocol and no compatible first-dose outcomes. [Trial](https://clinicaltrials.gov/study/NCT05096195) · [Published protocol](https://doi.org/10.1136/bmjopen-2024-097195)

The frozen Japanese dialysis primary predicts 12.32% below 8.0 mg/dL and 0.82% below 7.0. Raw source risks are 18.18% and 0%. This extends a four-week horizon to seven weeks under different preventive care. Scoring requires all first-dose recipients accounted for, the albumin-corrected nadir in that window, and either actual mg/dL categories or a documented reclassification to those cutoffs. The registry's 2.00 and 1.75 mmol/L boundaries convert to about 8.016 and 7.014 mg/dL. Published grade totals alone could misclassify values near the boundary. If nadirs are missing, record how many and leave the full-denominator forecast unscored. Symptomatic events, fractures and outcomes pooled across injections need their own comparisons. [Frozen class probabilities](results.json) · [Future input definition and scorer](score.py)

## Reproduction

From the repository root, use the shared Python 3.11 CPU environment and pinned training dependencies. For source checks install Requests, Beautiful Soup, lxml and Pillow. Rendering also uses Matplotlib and SciPy. Each training call retrieves and verifies the current PyPI wheel and compares every stored array, including the original model parameters, draws and checkpoints. The scoring, figure and research-page commands check the committed artifacts by default. [Pinned training environment](../replication_priorities/risk_readout/requirements.txt)

```sh
for source in taiwan japan; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python -B research/renal_safety/fit.py "$setting" "$seed" "$source"
    done
  done
done
python -B research/renal_safety/verify_sources.py --registry
python -B research/renal_safety/score.py
python -B research/renal_safety/figure.py
python -B research/build.py --check
```

For future observations, provide the fields in `FUTURE_DEFINITION` plus `exposed`, a traceable `source` and three mutually exclusive integer `counts` ordered from highest to lowest nadir category. Run `python -B research/renal_safety/score.py --future PATH.json` to obtain each frozen method's three-category Brier score.
