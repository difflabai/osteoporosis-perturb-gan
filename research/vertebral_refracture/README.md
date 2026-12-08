# Can DXA-derived bone strain improve fracture-prevention review?

ParticleGAN trained on age, bone mineral density (BMD) and bone strain index (BSI) found **14 of 31 positive fracture labels** in 22 early review slots. The same model using age and BMD found 12, and ordinary age-and-BMD logistic regression found 10. This is a lead for independent testing. The released file cannot establish performance after a previous vertebral fracture: its event counts and clinical summaries conflict with the publication that links to it. The prespecified statistical criterion also failed. [Frozen patient-profile rankings](https://github.com/difflabai/osteoporosis-perturb-gan/commit/81cc1fa225a68d3ebdcddd50cd9a772a285d506e) · [Protocol](PROTOCOL.md)

## Which patients do the records represent?

The 2021 PLOS study enrolled women with an existing vertebral fracture and called a rise of at least one point in the summed spine deformity score a further fracture. A rise can include worsening of an existing deformity. The article links directly to the workbook we used. A second publication from the same group enrolled women **without** vertebral fractures at baseline. That distinction affects the treatment decision. [Previous-fracture study](https://doi.org/10.1371/journal.pone.0245967) · [Linked workbook](https://doi.org/10.5281/zenodo.4268684) · [Study without baseline vertebral fractures](https://doi.org/10.1186/s41747-021-00242-0)

| Source | Records | With a subsequent fracture label | Without the label |
| --- | ---: | ---: | ---: |
| PLOS previous-fracture paper | 172 | 93 | 79 |
| Public workbook, complementary yes/no flags | 174 | 69 | 105 |
| Second paper, no baseline vertebral fracture | 174 | 69 | 105 |

All 174 workbook baseline profiles were distinct. The age, weight, BMI and menopause-age means in **both** outcome groups matched the second paper to its printed precision (8/8 means). Its 18 group-specific bone measurement means differed at that precision. Only one of 24 available group means matched the prior-fracture paper. The agreement suggests an association with the second series, but the file lacks patient identifiers, baseline fracture status, adjudication records and assigned therapy. Neither paper establishes its row-level identity. We therefore scored the workbook labels as released. [Complete comparison of group means](source_means.csv) · [Counts by split](workbook_counts.csv)

Removing any two held records left the final strain-model advantage over BMD logistic regression between three and six extra labels at quarter capacity. Deletions alone cannot turn 69 positives into 93. Under a hypothetical alternative in which the 172 published records form a subset, all retained positive flags are correct, and enough negatives become positives to reach 93, the same fixed-score advantage could range from **three fewer to eight more**. This sensitivity calculation cannot reconstruct either clinical series. [Assumptions and bounds](discrepancy_bounds.csv)

## What did the held-out forecasts add?

We reserved 87 records before fitting, using a hash of row number independent of outcomes. Each of the two model specifications trained on the remaining 87 profiles (38 positive flags). We froze their probabilities before scoring the 87 reserved profiles (31 positive flags). Limited capacity means an earlier review in this analysis. The file contains no observed intervention that would link a model-selected review to a prevented fracture. [Released outcome flags](held_flags.csv) · [All forecast scores](scores.csv)

| Rule | Labels reached in 22 visits | Visits to reach 80% of the 31 labels | Probability error (Brier) |
| --- | ---: | ---: | ---: |
| ParticleGAN, age + density + strain | 14 | 48 | 0.208 |
| ParticleGAN, age + density | 12 | 53 | 0.267 |
| Logistic regression, age + density + strain | 12 | 49 | 0.230 |
| Logistic regression, age + density | 10 | 55 | 0.220 |
| Logistic regression, all 13 baseline variables | 13 | 52 | 0.206 |
| Ten nearest measured development profiles | 13.3 | 54 | 0.212 |
| Lowest total-hip BMD first | 10 | 60 | — |

The final strain model and BMD logistic model selected 12 records in common, seven with positive labels. Of each model's ten other selections, seven and three were positive, respectively. The four-label difference had a paired bootstrap 95% interval of −2 to +8. The Brier improvement of 0.012 had an interval of −0.037 to +0.061. Adding BSI to ParticleGAN gained two labels in 22 visits (−4 to +6.5). Ties split the available slots. The intervals cover variation in held records at fixed forecasts. Earlier strain checkpoints reached 13 and 12 labels at 750 and 1,500 updates. [Paired comparisons](paired_comparisons.csv)

![Workbook outcome labels reached across early review capacities for three rules; the external total-hip cutoff selects 44 profiles and reaches 16 labels](review_capacity.png)

## Does a published strain cutoff travel?

Belgium's FRISBEE study followed 3,338 community-dwelling women aged 64–77; 803 sustained a fragility fracture over ten years. Higher hip strain was associated with risk after FRAX adjustment, with a hazard ratio of 1.24 per standard deviation (95% CI 1.14–1.35). Total-hip BSI alone had an AUC of 0.63. This population and fracture outcome differ from the planned Italian recurrence endpoint. [FRISBEE, Tables 2a–b](https://doi.org/10.1016/j.bone.2026.117858)

We froze the Belgian cutoffs before opening the reserved labels. A total-hip BSI of at least 1.60 selected 44 of 87 profiles and reached 16 positive labels, leaving 15 below the cutoff. Age-and-BMD logistic regression reached 22 at the same workload. Restricting to ages 64–77, the cutoff reached nine of 20 positives in 22 slots, compared with 13 for regression. Thresholding total-hip strain and modeling several sites are separate decisions. The cutoff would leave nearly half the positive labels outside the early queue. [All three prespecified site cutoffs](belgian_cutoffs.csv)

## What can support a treatment choice today?

Prior fracture status matters independently of a strain estimate. In the randomized Fracture Intervention Trial, among women with low bone mass and an existing vertebral fracture, three years of oral alendronate reduced new radiographic vertebral fractures from 15.0% to 8.0% and any clinical fracture from 18.2% to 13.6% versus placebo. Adverse experiences, including upper gastrointestinal events, were similar in the trial groups. In the companion trial without a baseline vertebral fracture, the overall clinical-fracture hazard ratio was 0.86 (95% CI 0.73–1.01). In women with femoral-neck osteoporosis, the reported absolute clinical-fracture reduction was 6.5 percentage points over about four years. These are treatment comparisons in defined populations. The strain analysis measures prognosis. [FIT with baseline vertebral fracture](https://pubmed.ncbi.nlm.nih.gov/8950879/) · [FIT without baseline vertebral fracture](https://pubmed.ncbi.nlm.nih.gov/9875874/)

For women with at least two moderate or one severe vertebral fracture and a T-score ≤−1.5, VERO compared daily injected teriparatide with weekly oral risedronate. New radiographic vertebral fracture at 24 months was 5.4% versus 12.0% (risk ratio 0.44, 95% CI 0.29–0.68). Serious adverse events from any cause were recorded in 138/683 versus 117/683 in the registry's safety groups. These counts include events unrelated to study drug. Prior fracture grade, treatment history, tolerability and preferences bear directly on that decision. The workbook supplies no basis for assigning either drug by a BSI cutoff. [VERO randomized trial](https://pubmed.ncbi.nlm.nih.gov/29129436/) · [Safety results](https://clinicaltrials.gov/study/NCT01709110?tab=results)

## Reproduce

Use [the requirements](requirements.txt) and run in this directory. Each command verifies the committed file by default. The fit checks the installed package against the current PyPI wheel and loads the byte-identical ALZ Unified v17 formulation. Eight fits used ParticleGAN 0.16.2, seeds 22/251, and 4,096 generated profiles per checkpoint. Each final generator reproduced its stored draws. New noise shifted the augmented model's probability by 0.018 on average. An independent download and refit reproduced all eight archives. Same-seed primary/challenger archives were identical for these data. [Models](weights) · [Fresh probabilities](fresh.csv) · [Formulation](../replication_priorities/inputs/formulation.json)

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache_dir=/tmp/osteo-vertebral-refracture
python -B fit.py "$cache_dir" --jobs 4
python -B forecast.py "$cache_dir"
python -B forecast.py "$cache_dir" --replay
python -B evaluate.py "$cache_dir"
python -B discrepancy.py "$cache_dir"
python -B source_check.py "$cache_dir"
python -B figure.py "$cache_dir"
```
