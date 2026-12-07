# Can a post-hip-fracture trial predict clinical fractures in other men with osteoporosis?

The development population comprised 508 men after recent hip-fracture repair. New clinical fractures affected 16/248 receiving annual zoledronic acid and 20/260 on placebo, alongside vitamin D and calcium. The parent study followed participants for a median of 1.9 years. In the independent two-year trial of men with primary or hypogonadism-associated osteoporosis, 6/588 versus 11/611 had at least one clinical vertebral or nonvertebral fracture. That is **0.78 fewer people with a clinical fracture per 100** (95% CI 2.28 fewer to 0.65 more). The different entry conditions matter for the absolute risk in both arms. These are cumulative proportions, with no adjustment for follow-up or competing mortality. The two-year study reported deaths in 2.6% and 2.9% of the groups, respectively. [Post-hip-fracture male subgroup](https://pubmed.ncbi.nlm.nih.gov/22091563/) · [Parent trial](https://doi.org/10.1056/NEJMoa074941) · [Independent trial in men](https://doi.org/10.1056/NEJMoa1204061)

**What the fracture evidence supports.** The same male trial detected new vertebral fractures on scheduled imaging in 9/553 versus 28/574 men over two years. That endpoint supports reduced radiographic vertebral fractures. The smaller number of clinically recognized fractures leaves greater uncertainty about the size of symptomatic benefit in this population. In the mixed-sex trial following hip fracture, the 24-month Kaplan–Meier estimates for a new clinical fracture were 8.6% with zoledronic acid and 13.9% with placebo. Those estimates apply to the parent population. [Imaging and clinical outcomes in men](https://doi.org/10.1056/NEJMoa1204061) · [Clinical fracture outcomes after hip-fracture repair](https://doi.org/10.1056/NEJMoa074941)

The ZEST trial followed 181 frail women in long-term care after a single infusion. It confirmed reported clinical fragility fractures from radiology records and also assessed vertebral fractures on scheduled scans. Its table gives 18/89 versus 15/92 participants with any fracture and 6/89 versus 8/92 with vertebral fractures. Participants can have both kinds, and imaging can detect an asymptomatic change. The registry lists individual adverse events by fracture site. Neither source provides a deduplicated clinical-only count for scoring the prespecified endpoint. ZEST documented a bone-density benefit with 14 versus 12 deaths during follow-up. Its fracture estimate remains imprecise. [ZEST methods and fracture table](https://doi.org/10.1001/jamainternmed.2015.0747) · [Registered results](https://clinicaltrials.gov/study/NCT00558012?tab=results)

## Predictions in Male osteoporosis trial

| Forecast | Active risk | Comparator risk | Predicted difference per 100 | Mean arm error per 100 | Brier difference ×10,000 (95% interval) |
|---|---:|---:|---:|---:|---:|
| Source trial counts | 6.45% | 7.69% | -1.24 | 5.66 | 0 (reference) |
| Halfway to pooled risk | 6.77% | 7.39% | -0.62 | 5.67 | +0.04 (-0.70 to +0.75) |
| ParticleGAN, ordinary sampling | 3.78% | 2.99% | +0.79 | 1.98 | -27.58 (-34.10 to -16.29) |
| ParticleGAN, enriched sampling | 6.06% | 7.55% | -1.49 | 5.39 | -2.88 (-3.29 to -2.11) |

Enrichment lowered absolute risk errors slightly relative to the earlier cohort. It still forecast risks of 6.06% and 7.55%, far above the observed 1.02% and 1.80%. Ordinary sampling lowered both forecast risks further and improved the Brier score more, but reversed the treatment difference. Shrinking the source arm risks halfway toward their pooled mean missed the treatment difference by only 0.16 per 100. A better score for absolute risk in this cohort gives little reason to use the model to choose treatment. The [previously frozen post-ICU forecast](../external_populations/README.md) concerns fractures detected on imaging.

The Brier score measures squared error in the two arm probabilities with equal weight per arm. Negative differences favor the forecast over direct use of the source counts. The paired difference is linear in the two target risks. Its reported interval propagates 97.5% exact Clopper–Pearson intervals for each target arm, giving at least 95% joint coverage under the binomial model. This conditions on the fixed forecasts and uses available outcome counts. It does not account for model selection, source-trial sampling or differential follow-up. The observed treatment difference has an unadjusted 95% Newcombe interval. The evaluation outcomes were public when the comparison was designed. [Observed effects](effects.csv) · [All scores, settings and readouts](scores.csv)

## Reproduce the comparison

Both transport settings use the released ParticleGAN 0.16.2 and the shared ALZ Unified v17 configuration. Train each randomized arm separately using source counts only, preserving the original two-condition architecture. Enriched sampling represents each source event eight times and each nonevent once. Dividing the generated odds by eight before averaging the two seed forecasts returns them to the original sampling scale. The primary readout is the proportion of positive draws. Each arm fit uses 3,000 updates and 4,096 draws. Clinical denominators count trial participants. [Protocol fixed before training](PROTOCOL.md) · [Development counts](development.csv) · [Evaluation counts](evaluation.csv) · [ALZ configuration](../inputs/formulation.json) · [Training dependencies](../risk_readout/requirements.txt)

From the repository root, the first command reproduces all scores offline. With the pinned training dependencies installed, the loop refits every member and checks each saved forecast and the current PyPI release.

```sh
python3 -B research/replication_priorities/clinical_events/evaluate.py
for sampling in ordinary enriched; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B research/replication_priorities/clinical_events/train_arms.py "$sampling" "$setting" "$seed" --check-pypi || exit 1
    done
  done
done
```
