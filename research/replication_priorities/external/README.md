# Do placebo-controlled forecasts identify the better oral bisphosphonate for hip-fracture prevention?

The primary model implied a risedronate-to-alendronate hip-fracture risk ratio of 0.90. The simple same-drug anchor estimates implied 1.63. Neither prediction established which weekly treatment prevents more hip fractures in practice. In a Canadian propensity-matched study the pooled one-year hazard ratio was 1.15 in women (95% CI 0.73–1.56) and 0.94 in men (0.74–1.14). Treatment assignment depended on prescribing, and provincial coverage rules affected patient selection. [Canadian cohort, Figures 1 and 2](https://www.cmajopen.ca/content/cmajo/1/3/E97.full.pdf)

| Canadian cohort | Matched pairs | Recorded hip fractures, alendronate / risedronate | Observed excess on risedronate per 1,000 starters | Primary projected excess |
| --- | ---: | ---: | ---: | ---: |
| British Columbia women | 5,247 | 41 / 61 | +3.81 | −0.75 |
| Ontario women | 38,757 | 762 / 773 | +0.28 | −1.88 |
| Ontario men | 8,906 | 171 / 161 | −1.12 | −1.83 |

We divided documented one-year case counts by matched starters. These descriptive fractions can be affected by censoring and adherence. The paper suppressed the small fracture counts for men in British Columbia. Each forecast gets the observed alendronate fraction for that group. Assuming equal drug effects (zero excess) gave a closer estimate in both groups of women. The primary model was closer in Ontario men. The three groups come from one study. [Matched counts](matched_counts.csv) · [All projections](matched_results.csv)

Two US analyses offer additional context. REAL reported one-year cumulative hip risks of 0.37% on risedronate and 0.58% on alendronate, or 2.1 fewer per 1,000 on risedronate. The primary projection was 0.55 fewer per 1,000. REAL’s adjusted relative estimate was 0.57 (0.37–0.87). REALITY found an inconclusive difference at one year and a higher hip-fracture hazard on risedronate over all available follow-up (1.77, 1.15–2.74). Only about 22% of REALITY participants remained under observation on therapy at one year. The studies differed in selection, exposure and follow-up, and their US claims sources could overlap. [REAL, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC1705543/) · [REALITY, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2711629/)

For the age question in HIP, a participant-level analysis across 11 bisphosphonate trials found greater relative hip protection below age 70 (HR 0.44, 95% CI 0.28–0.69) than at age 70 or older (0.79, 0.62–1.00), with interaction P=0.02. For all clinical fractures the corresponding HRs were 0.83 and 0.73, with interaction P=0.047. These secondary analyses address a drug class and use a different age threshold from HIP. HIP itself is absent from the 11-trial list, which includes other trials used in our model’s development. Older adults’ benefit depends on which fractures matter and their untreated risk. [SABRE, Table 1 and Supplementary Table S2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11262139/)

The code divides two placebo-referenced risk ratios from the archived whole-program forecasts. That indirect comparison assumes transport of relative effects across populations and regimens. Only the observed cumulative or recorded event fractions feed the absolute comparisons. The published adjusted hazard ratios and their intervals are shown on their native scale. No pooled drug ranking is inferred across cohorts. [Cohort estimates](cohorts.csv) · [All indirect comparisons](comparisons.csv)

## Reproduce

From the repository root, the following command regenerates the comparisons in memory and checks them against the saved tables. The analysis reuses the frozen ParticleGAN 0.16.2 forecasts with the shared ALZ Unified v17 formulation.

```sh
python3 research/replication_priorities/external/evaluate.py --check
```
