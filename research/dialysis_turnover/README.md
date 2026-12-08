# Can blood tests identify low bone turnover before a dialysis treatment decision?

**In 20 people on hemodialysis with parathyroid hormone (PTH) between 130 and 600 pg/mL, bone biopsies showed low turnover in nine, normal turnover in one and high turnover in ten.** People in this one blood-test range had opposite patterns of bone remodeling. Both the participant workbook and the published pathology table agree on these 20 results. A PTH in this range provided little basis for assuming bone turnover was normal before considering treatment that could suppress it further. This was a selected biopsy cohort. [São Paulo study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13166119/) · [Participant data](https://doi.org/10.6084/m9.figshare.30627656.v1) · [Counts by PTH](strata.csv)

**ParticleGAN and ordinary logistic regression picked the same six people for expedited review.** Among 24 held patients with PTH at or above 130, both rules found three of the four low-turnover cases recorded in the workbook. Ranking by the lowest PTH alone found two, as did ranking by the lowest total alkaline phosphatase (AP). The primary model did not clear the prespecified threshold of at least two additional cases over each comparator. These were simulated review decisions scored against real biopsies. [Frozen patient forecasts and choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/4974f760b448762dffc13f6a6a29b0ab672581d7) · [Paired comparisons](paired.csv)

![Workbook turnover counts by PTH band in 76 dialysis patients, and biopsy-confirmed cases identified by each six-place rule among 24 held patients with PTH at least 130 pg/mL. Fractional counts are expected yields when patients tie.](turnover.png)

## How well did the frozen forecasts work?

The study combined iliac biopsies from four protocols in São Paulo. We retained the 76 dialysis patients, split whole people within the authors' PTH bands and reserved 38 people before reading their individual biopsy outcomes. The 33 comparison participants in the publication contributed no model rows. The four predictors were age, prior parathyroidectomy, log PTH and log total AP. Only 17 development patients had low turnover and 21 had normal or high turnover. The published aggregate association was already known. [Protocol](PROTOCOL.md) · [Workbook parser](cohort.py)

Separate ParticleGAN models estimated each biopsy class using the latest verified 0.16.2 wheel and the ALZ Unified v17 formulation. Two seeds and two reference variants produced eight fits. A logistic regression combined equal total weight from the real and generated development records, preserving the original class frequencies. We restored each final generator to reproduce its archived sample and generate fresh draws. The 750-, 1,500- and 3,000-update primary checkpoints and fresh draws selected the same people for both review budgets. [Model settings](../replication_priorities/inputs/formulation.json) · [Held-out forecasts](forecasts.csv) · [Review weights](reviews.csv)

| Frozen rule | Low-turnover cases found with 6 reviews among 24 | Cases found with 12 reviews among all 38 | Brier error among all 38 |
| --- | ---: | ---: | ---: |
| ParticleGAN plus logistic regression | 3 | 11 | 0.122 |
| Real-only logistic regression | 3 | 10 | 0.125 |
| PTH-only logistic regression | 2 | 10 | **0.112** |
| Development risk by PTH band | 2.4 | 10.3 | 0.113 |
| Lowest total AP | 2 | 7 | — |
| Lottery | 1.0 | 5.1 | — |

Six and 12 places were research assumptions. Tied places were shared. In the 24-person primary group the model predicted mean risk of 24.4%, compared with 16.7% observed. Its gain over lowest PTH was one case per six reviews (paired 95% bootstrap interval −1 to +2). Among all 38 held patients, 16 had recorded low turnover. The primary model predicted 47.3% on average versus 42.1% observed. The PTH-only regression gave the lowest Brier error among the listed probability models in both populations. Intervals resample real participants within PTH strata, reranking each fixed rule within the resample. The small strata limit precision. [Probability scores](performance.csv) · [Review yields](selection.csv)

## How reliable are the biopsy labels?

| PTH, pg/mL | People | Low / normal / high turnover in the workbook | Low / normal / high in Supplementary Table S4 |
| --- | ---: | ---: | ---: |
| <130 | 28 | 24 / 2 / 2 | 22 / 2 / 4 |
| 130–600 | 20 | 9 / 1 / 10 | 9 / 1 / 10 |
| >600 | 28 | 0 / 0 / 28 | 2 / 0 / 26 |

The total is 33 low, three normal and 40 high in both sources. The discrepancy matters for the claim that very high PTH excludes low turnover. The workbook's median bone formation rates per bone surface were 0.000001, 0.0525 and 0.09405 µm³/µm²/day for turnover codes 0, 1 and 2. Two high-PTH participants classified as high turnover also had a recorded formation rate of 0.000001. This recurring numerical floor and overlapping formation rates make independent reassignment from a single measurement uncertain. The authors describe interpreting formation against reference values and assessing mineralization and volume separately. [Source counts](source_comparison.csv) · [Histology measurements](biopsies.csv) · [Published methods and Table S4](https://ars.els-cdn.com/content/image/1-s2.0-S0085253826000062-mmc1.docx)

We kept all forecasts fixed and reassigned the smallest number of labels that would match Table S4, allowing any eligible patient in each band to carry a different label. In the primary group the number of actual low-turnover cases could then be four to six. ParticleGAN and logistic regression still select the same three confirmed cases. Their yield is identical under every such assignment. Across all 38 held patients, the primary model's 12-place yield could be nine to 11. These are bounds on the discrepancy, separate from sampling intervals. [Sensitivity analysis](label_bounds.csv)

The <130 pg/mL rule identified 24/33 low-turnover cases in the workbook, with four false positives. Table S4 instead implies 22/33, with six false positives. The <103.8 pg/mL threshold from a separate 492-patient study identified 24/33 here, with two false positives. Both cutoffs selected the same people within our held half. The larger study found that the assay-specific two-times-upper-limit cutoff had roughly 66% sensitivity and 65% specificity for low turnover. It used stored samples and a formation-rate reference across four countries, including Brazil. Cohort overlap cannot be ruled out, and our reserved split tested within the same source population. [Threshold results](thresholds.csv) · [Multicenter biopsy study](https://pubmed.ncbi.nlm.nih.gov/26321176/)

## What does this change about a treatment decision?

A biopsy can distinguish slow remodeling from low bone volume or impaired mineralization. Of 17 people with low trabecular volume, nine had low turnover and eight had high turnover. Of 57 with abnormal mineralization, 32 had low turnover and 25 had high turnover. Seventeen of the 19 patients with prior parathyroidectomy had low turnover, and all 19 had PTH below 130. The entire intermediate-PTH group had no prior parathyroidectomy, yet included nine low-turnover cases. The study drew 23 people from a protocol recruiting suspected adynamic bone disease. The planned teriparatide treatment was unavailable and that protocol terminated. The biopsies provide no teriparatide response or subsequent fracture endpoint. [Biopsy subgroups](strata.csv) · [Cohort origins](https://pmc.ncbi.nlm.nih.gov/articles/PMC13166119/)

We linked the prior Tokyo denosumab fracture forecasts to those patients' own routine measurements. Of 45 people flagged for possible fracture benefit, 26 had PTH below 130 and 19 had PTH between 130 and 600. Among the 12 flagged people who had actually started denosumab by month six, eight had PTH below 130. The flagged patients' median age was 79, and 21 were older than the oldest São Paulo participant. Tokyo measured **bone-specific** AP. Applying the full model would require **total** AP, and there was no biopsy outcome in Tokyo to verify predictions. The overlap identifies an unresolved question when interpreting the fracture flag. It does not establish which patients have low turnover or who can take denosumab safely. [Linked patient counts](tokyo.csv) · [Previous fracture analysis](../dialysis_fracture/README.md) · [Tokyo clinical study](https://doi.org/10.1371/journal.pone.0309657)

Measured treatment evidence helps define what a review would be for. In BONAFIDE, 146 dialysis patients met PTH, bone-specific AP and calcium screening thresholds. Of 135 with interpretable screening biopsies, 25 lacked the high-turnover findings required for treatment in that study. Among 77 patients with repeat biopsies during cinacalcet treatment, 20 had normal histology at follow-up and two had adynamic bone. BONAFIDE was single-arm. A smaller placebo-controlled trial also found reduced turnover with cinacalcet and reported adynamic bone in three treated patients. In the larger randomized EVOLVE trial, clinical fractures occurred in 12.2% on cinacalcet and 13.2% on placebo. The unadjusted intention-to-treat hazard ratio was 0.89 (95% CI 0.75–1.07). Changes in biopsy measurements alone cannot establish fracture prevention. [BONAFIDE](https://pmc.ncbi.nlm.nih.gov/articles/PMC4382689/) · [Randomized biopsy trial](https://pubmed.ncbi.nlm.nih.gov/18397701/) · [EVOLVE fracture results](https://pubmed.ncbi.nlm.nih.gov/25505257/)

For a dialysis patient whose treatment would change with turnover status, the unresolved group is people with intermediate PTH and clinical reasons to consider either high or low turnover. KDIGO considers biopsy reasonable when knowing the type of renal bone disease would change treatment. Our results support keeping that uncertainty visible and give no evidence for allocating those reviews with ParticleGAN over a simpler regression. A treatment claim would require measured post-treatment safety and subsequent fractures in the population making that decision. [KDIGO guideline, 3.2.2 and 4.3.3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6340919/)

## Reproduce

Install the dependencies in [requirements.txt](requirements.txt) in a separate Python environment. From the repository root, the following commands redownload and verify both source workbooks, refit the eight archived models and verify predictions and results. The training script checks the installed source against the current PyPI wheel.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/dialysis_turnover/fit.py /tmp/biopsy-turnover --jobs 8
python -B research/dialysis_turnover/predict.py /tmp/biopsy-turnover
python -B research/dialysis_turnover/evaluate.py /tmp/biopsy-turnover
python -B research/dialysis_turnover/ambiguity.py /tmp/biopsy-turnover
python -B research/dialysis_turnover/tokyo.py /tmp/biopsy-turnover /tmp/tokyo-fractures
```
