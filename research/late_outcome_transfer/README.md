# Does the vertebral fracture advantage persist after both arms start alendronate?

During the initial 18-month ACTIVE trial, spine imaging identified new vertebral fractures in 4/690 evaluable women assigned to abaloparatide versus 30/711 assigned to placebo, a difference of 3.6 percentage points. Treatment discontinuations due to adverse events occurred in 9.9% versus 6.1%. Women completing the initial trial could enter a separate open-label extension and receive alendronate after a gap of up to one month. [Initial randomized trial](https://jamanetwork.com/journals/jama/fullarticle/2544640) · [FDA clinical review, adverse-event discontinuations](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2017/208743orig1s000medr.pdf#page=142)

During the 24 months of alendronate alone, the published analysis found new radiographic vertebral fractures in 2 previously assigned to abaloparatide (0.37%) and 16 previously assigned to placebo (2.82%). The difference in that phase was 2.45 percentage points. The European assessment excluding two sites counted 2 versus 10. Clinical fractures in the published extension were 23 versus 24 (HR 0.98, P = 0.941). The initial placebo comparison and selective rollover limit what this says about starting abaloparatide instead of starting alendronate immediately. [ACTIVExtend, extension-only analysis](https://academic.oup.com/jcem/article/103/8/2949/5001732) · [EMA assessment, pp. 72–74](https://www.ema.europa.eu/en/documents/assessment-report/eladynos-epar-public-assessment-report_en.pdf)

A separate active-comparator trial addresses the sequence more directly with a different anabolic drug. JOINT-05 compared weekly teriparatide followed by alendronate against immediate alendronate in high-risk Japanese women aged at least 75. Over 120 weeks, the morphometric vertebral fracture rate ratio was 0.69 (95% CI 0.54–0.88). During weeks 72–120, with alendronate in both groups, it was 0.41 (0.24–0.71). More sequential-therapy participants discontinued follow-up. This supports further comparison of anabolic-first sequences for spine-fracture prevention. It leaves the symptomatic-fracture advantage of abaloparatide-first treatment unresolved. [JOINT-05 final report](https://pmc.ncbi.nlm.nih.gov/articles/PMC9813198/)

In VERO, severe-risk women assigned teriparatide had a 4.8% two-year clinical-fracture risk versus 9.8% with risedronate. The result directly addresses symptomatic outcomes. [Independent trials and decision analysis](clinical_decisions/README.md)

## Forecasting the later intervention groups

Each forecast receives the later control rate. The early intervention contrast determines how far its forecast moves from that rate. The unmodified binary encoding produced identical positive draw counts in all arms within every fit. Giving the two classes continuous ranges restored some separation. The percentages below show how much of the original observed log odds difference the primary spread model reproduced in seeds 22 and 251, respectively.

Abaloparatide 9%, 28%.

| Forecast | Abaloparatide (%) | Mean absolute error (points) |
| --- | ---: | ---: |
| Observed later | 0.37 | — |
| Within-class spread, primary | 1.97 | 1.60 |
| Within-class spread, challenger | 1.99 | 1.62 |
| Binary ParticleGAN, primary | 2.82 | 2.45 |
| Binary ParticleGAN, challenger | 2.82 | 2.45 |
| Observed source odds ratio | 0.38 | 0.01 |
| Half of observed log odds ratio | 1.04 | 0.67 |
| Later control rate | 2.82 | 2.45 |

The primary spread model missed the source-fidelity rule and was less accurate at follow-up than the best simple comparator (observed source odds ratio). The forecast concerns the outcome definition and observation period specified in the protocol. Its error is a descriptive comparison on publicly known results. [Protocol](PROTOCOL.md) · [Earlier counts](early.json) · [Later outcome definitions](followup.json) · [Full results](results.json)

## Reproduce

Use Python 3.11 and the shared [ALZ environment](../replication_priorities/risk_readout/requirements.txt). Each training run checks the latest PyPI wheel, installed ParticleGAN sources and the ALZ formulation digest. Both class encodings contain one scalar for each counted observation. The spread representation changes only values within each outcome class. Generated draws add no participants. The following commands reproduce the public source inputs, all eight fits and the reported errors.

```sh
python -m pip install -r ../replication_priorities/risk_readout/requirements.txt requests
python -B verify_sources.py
for encoding in binary spread; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B fit_source.py "$encoding" "$variant" "$seed"
    done
  done
done
python -B score_late.py
```
