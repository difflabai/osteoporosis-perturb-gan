# Can we anticipate dangerous calcium drops after starting denosumab?

A Japanese-trained model underestimated severe hypocalcemia in Taiwanese dialysis patients. It forecast 0.45 cases among 101 people. Seven had corrected calcium below 7.0 mg/dL within 30 days. The same model forecast 11.28 cases in 150 people with advanced kidney disease who were free of dialysis. Three occurred. The pooled forecast of 11.73 against 10 would conceal both errors. These forecasts are too unreliable to allocate monitoring by kidney stage. [Frozen forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/b810667d80ccf736e2bc4533a79cd8ef450f6932) · [Taiwanese cohort](https://doi.org/10.3390/healthcare11030313)

![Frozen forecasts and Taiwanese observations for two thresholds of corrected calcium by kidney stage. Among dialysis patients, the model overpredicted calcium below 8.5 mg/dL and underpredicted calcium below 7.0 mg/dL.](calcium.png)

## What changed under coordinated care?

Taiwanese kidney and osteoporosis teams introduced specialist review of bone turnover, correction of low baseline calcium, supplementation, dialysis prescription changes and scheduled blood tests. The table shows first-dose recipients observed before and after implementation. Intervals are 95% Newcombe intervals for the absolute change. [Methods, Tables 1, 3 and 4 and Figures 2 and 3](https://www.mdpi.com/2227-9032/11/3/313)

| Group and threshold | Before | After | Change per 100 (95% interval) |
| --- | ---: | ---: | ---: |
| Advanced CKD including dialysis, below 8.5 | 25/132 | 12/119 | −8.9 (−17.5 to approximately 0) |
| Advanced CKD including dialysis, below 7.0 | 9/132 | 1/119 | −6.0 (−11.7 to −1.0) |
| Stages 4–5 without dialysis, below 7.0 | 3/83 | 0/67 | −3.6 (−10.1 to +2.3) |
| Dialysis, below 7.0 | 6/49 | 1/52 | −10.3 (−22.4 to +0.1) |

Holding the dialysis share constant at 101/251 gave 6.3 fewer severe cases per 100. Among the 2,957 people with eGFR ≥30, the severe event rate changed by −0.034 to +0.006 points across all 210 possible tables consistent with the published rounded figures. The lower-risk group provides context for calendar trends. Its baseline risk and monitoring differed. Table 3 prints 47.3% for the post-program dialysis share. Its numerator and denominator give 52/119, or 43.7%, and reconcile with the other tables. [Reconstructed counts](program_counts.csv) · [Standardization](standardized.csv) · [Rounding bounds](secular_bounds.csv)

Only ten severe events occurred in the two advanced groups. One additional post-program event would bring zero inside the crude interval. The authors' adjusted hazard ratio was 0.15 (95% CI 0.02–1.23). Eligibility and monitoring changed together, and asymptomatic cases could go undetected. This comparison supports a prospective test of the whole care pathway, with consistent calcium checks, records for everyone considered for denosumab, and follow-up for fractures and emergency care. It cannot establish which program component helped or how prescribing changed fracture risk.

A Canadian hospital also observed fewer cases after adopting coordinated care, 3/6 before and 2/15 after. It used a different threshold (corrected calcium <1.9 mmol/L) over 60 days and the proportion on dialysis fell from 5/6 to 6/15. The crude difference was −36.7 points (95% interval −69.3 to +3.1). The Taiwanese 30-day endpoint also misses part of the US safety window. FDA found the greatest risk during weeks 2–5, with excess risk through week 10. In older US women on dialysis, the 12-week weighted risk of calcium <7.5 mg/dL or emergent hypocalcemia care was 41.1% starting denosumab and 2.0% starting oral bisphosphonates. [Canadian program](https://pubmed.ncbi.nlm.nih.gov/37985504/) · [US cohort](https://pubmed.ncbi.nlm.nih.gov/38241060/) · [FDA safety review](https://www.fda.gov/drugs/drug-safety-communications/fda-adds-boxed-warning-increased-risk-severe-hypocalcemia-patients-advanced-chronic-kidney-disease)

## External inference

The Japanese development table contained five renal groups and four calcium grades for 324 people assessed through day 28. The single observation below 7.0 was outside the dialysis group. Measurement frequency differed by renal stage. The Taiwanese dialysis group also included peritoneal dialysis, while the Japanese dialysis cohort received hemodialysis. The Taiwanese program's reported direction, adjusted hazard ratio and group sizes were known when we froze the protocol. We committed the forecasts before inspecting Taiwanese event counts or plotted rates. These group tables support no individual prediction claim. [Japanese Table 2](https://doi.org/10.1038/s41598-020-59143-8) · [Protocol](PROTOCOL.md)

We fitted the published joint counts with ParticleGAN 0.16.2 and the ALZ Unified v17 formulation, restored the generators and scored all checkpoints and fresh draws. The two settings yielded identical arrays within each seed. Across 8,192 final draws, 2,510 fell in the dialysis group and none had severe hypocalcemia. The frozen forecasts blended generated and observed frequencies with smoothing. They predicted 115 advanced patients below 8.5 mg/dL against 37 observed. Mean absolute risk error across the two advanced groups was 31.2 percentage points for any event and 6.0 for severe events. Japanese stage rates with shrinkage achieved 12.9 and 3.8 points and lower individual-weighted Brier scores for both endpoints. The generator failed the predefined advancement criteria. [External scores](scores.csv) · [Stage-by-stage errors](held_risks.csv) · [Generated counts](draw_counts.csv)

## Reproduce

Install [requirements.txt](requirements.txt) in a Python 3.11 environment. From the repository root, run the following commands to check the installed package against the current PyPI wheel, refit the four archives and reproduce the held-out results. The evaluator verifies the source tables and reconstructs dialysis event counts from the published Figure 3 labels.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
study=research/denosumab_calcium_care
cache=/tmp/denosumab-calcium-cohorts
python -B "$study/fit.py" "$cache" --jobs 4
python -B "$study/predict.py" "$cache"
python -B "$study/evaluate.py" "$cache"
python -B "$study/plot.py" "$cache/calcium.png"
cmp "$cache/calcium.png" "$study/calcium.png"
```
