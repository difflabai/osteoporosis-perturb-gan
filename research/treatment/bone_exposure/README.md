# Losartan and bone density

**Do not spend the next resorption assay on losartan or EXP3174 on this evidence.** The [RNA score](../README.md) missed both positive controls, and the comparison in people missed the [prespecified rule](https://github.com/difflabai/osteoporosis-perturb-gan/blob/e7c6b7eaadf51b38d7ccc42b6990053edd593800/research/treatment/bone_exposure/PROTOCOL.md). We would reconsider if a direct human osteoclast measurement showed less bone resorption with viable cells at a plausible free concentration. This study gives no reason to change blood-pressure medication.

## Check in people

We compared current, long-term use of single-ingredient treatments in examined adults aged 50 and older with self-reported hypertension. A valid hip scan was available for 362 of 475 losartan users, 1,020 of 1,295 lisinopril users and 375 of 472 users of other angiotensin receptor blockers (ARBs). The metabolite itself was never measured. All estimates below are losartan minus the comparator in femoral-neck bone mineral density, g/cm².

| Analysis | Versus lisinopril | Versus other ARBs |
| --- | ---: | ---: |
| Survey-weighted difference | −0.0411 | −0.0369 |
| Age, sex, BMI and survey cycle | −0.0127 | −0.0313 |
| Cross-fitted estimate (approximate 95% interval) | **−0.0113 (−0.0295 to +0.0069)** | −0.0251 (−0.0501 to −0.0001) |
| 2005–10 only | −0.0365 | −0.0426 |
| 2013–14 and 2017–18 only | −0.0007 | −0.0137 |
| Exclude thiazide users | −0.0111 | −0.0345 |
| At least three years of reported use | −0.0165 | −0.0181 |
| Weight for predicted scan availability | −0.0139 | −0.0279 |

**Correction, 16 December 2026.** The file reader turned some zero exam weights into tiny positive numbers. Removing those entries reduced the eligible counts by 20, 33 and 18, respectively. The number of measured scans and the main result stayed the same. The last row changed from −0.0107 and −0.0277 because it uses the full eligible groups to predict scan availability. See the [reader check](../survey_exams/REPLAY.md).

Our operational criterion started at **+0.020** with the primary interval above zero. Even the upper end of the primary interval falls short. The estimates change substantially between periods. Only 100 losartan users with scans contributed in the early period, when separation in prescribing patterns was greater. The other-ARB contrast was secondary. Its interval barely excludes zero. Neither result establishes harm.

The cross-fitted ensemble combined regularized linear models with extremely randomized trees. Each test fold held out entire sampling units. It predicted density slightly better than the basic regression in the primary comparison (weighted RMSE 0.1182 vs 0.1210). Its prescribing predictions were worse (Brier score 0.1760 vs 0.1736, lower is better). The approximate intervals use 153 sampling units across 76 strata and 77 design degrees of freedom. They condition on the fitted nuisance models.

Effective sample sizes under overlap weighting were 156 and 310 versus lisinopril, 151 and 128 versus other ARBs. The largest absolute standardized differences after that weighting were 0.124 and 0.182. In a **post hoc** check, unpenalized logistic overlap weights balanced the measured covariate means to within 0.0001 standardized units. Differences remained negative at −0.0070 and −0.0254. This check targets a different weighted population. It cannot resolve unmeasured confounding.

The survey is cross-sectional. We lack baseline scans, medication concentrations, longitudinal adherence and subsequent fractures. Other reported drugs and diagnoses can be causes or consequences of treatment choice. Self-report, prior health, unmeasured activity, and differential access to scanning could all influence these comparisons. The [REACT fracture study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13042124/) asked a different question with other comparators. A density comparison cannot validate or refute a fracture effect.

[All estimates](estimates.csv) · [Counts, overlap and effective samples](arms.csv) · [Held-out error](prediction.csv) · [Balance](balance.csv) · [Post hoc check](balance_check.csv)

## Is the receptor visible to the model?

AGTR1 RNA was detectable at low abundance in mature cells. All five paired donors in [GSE246769](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246769) had higher expression at day 9 than at day 0. The median paired difference was 0.445 counts per million (CPM). Neither the precursor nor the mature-cell data measure drug response.

| Source | Samples with detectable AGTR1 | Mean abundance |
| --- | ---: | ---: |
| GSE246769, day 0 | 0/5 | 0 CPM |
| GSE246769, day 9 | 7/8 | 0.392 CPM |
| [GSE225974](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225974), blood mononuclear cells | 0/8 | 0 CPM |
| GSE225974, osteoclast-like cells | 4/8 | 0.124 CPM |
| [GSE341844](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE341844), monocyte-derived osteoclasts | 3/4 | 5.34 supplied units |
| GSE341844, pre-dendritic cell-derived osteoclasts | 2/4 | 1.07 supplied units |

Only the first study supplies explicit matched identities for this calculation. The third study reports normalized values on a different scale. We counted positive entries per sample and kept absent rows missing. Estimates do not establish receptor protein, target engagement, effects on resorption or independence between samples.

AGTR1 was available to the decoder, yet it appeared in neither profile's top 1,000 genes, neither mean-shift prompt nor the stable network signature. FDPS and ESR1 were also absent from those ranks and that signature. CTSK was present throughout. A change in a broader maturation score therefore cannot establish that a particular receptor was engaged.

[Expression by stage](expression.csv) · [Matched changes](paired_expression.csv) · [Prompt ranks and signature coefficients](coverage.csv)

## Reproduction

Use Python 3.11 with [the treatment environment](../requirements.txt) and run from this directory. The survey scripts fetch the 50 public [CDC files](modules.json) into a local cache and verify the hashes. Only aggregate results are in this repository. We applied [examination weights](https://wwwn.cdc.gov/nchs/nhanes/tutorials/weighting.aspx) and used the [prescription](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/RXQ_RX_J.htm) and [femur](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DXXFEM_J.htm) definitions in the study design. Ingredient flags are approximate because route is unresolved. See the lists in [survey.py](survey.py).

```bash
python -m unittest test_analysis
python compare.py /path/to/nhanes-cache
python balance_check.py /path/to/nhanes-cache
python receptors.py /path/to/original-geo-data /path/to/new-geo-data
```

For the final command use the original GSE246769 and GSE225974 series matrices and supplementary count tables, plus the [independent normalized table](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE341nnn/GSE341844/suppl/GSE341844_normalised_EM_table.csv.gz) in the second directory. The script pins inputs, rebuilds the 24 saved networks' contrast and verifies the actual CellGemma prompts using the pinned model cache. All three analysis commands check the saved files by default. Pass `--write` to regenerate them.
