# How well do fracture forecasts transfer between bisphosphonate extensions?

Among HORIZON participants stopping after three annual zoledronic acid infusions, three-year risk of a new vertebral fracture detected on imaging varied even among women with low femoral-neck bone density. With that single risk factor, **2/64 (3.1%)** had a fracture. With low bone density at both the total hip and femoral neck, **3/26 (11.5%)** did. Women in both groups had no prevalent vertebral fracture and no fracture during the core trial. Numbers were small. [HORIZON extension subgroup study, table 4](https://doi.org/10.1210/jc.2014-1971)

| Findings when reassessing zoledronic acid | Continued, fracture / total | Stopped, fracture / total | Continued minus stopped per 100 (95% CI) |
|---|---:|---:|---:|
| Low femoral neck alone | 1/56 | 2/64 | −1.3 (−9.1 to +6.6) |
| Both hip sites low | 1/41 | 3/26 | −9.1 (−26.7 to +3.5) |
| Low femoral neck and prevalent vertebral fracture | 2/74 | 5/65 | −5.0 (−14.3 to +2.9) |
| Both sites low and prevalent vertebral fracture | 3/53 | 8/62 | −7.2 (−18.4 to +4.3) |

These four profiles had no incident fracture during the original three years. Low denotes a T-score ≤−2.5. The analysis also includes both low-density profiles with a fracture during the original trial, each with only 11 women, and gives observed outcomes for the two published profiles above the femoral-neck threshold. The source table selected common or event-containing profiles, covering 854 women with follow-up imaging. Pooling its rows does not reproduce an intention-to-treat estimate. In the study's broader assessment, treatment interactions for new imaging-detected vertebral fractures were uncertain for both total hip (P = 0.16) and femoral neck (P = 0.27). HORIZON did not establish a subgroup reduction in nonvertebral fractures. The earlier FLEX finding concerned nonvertebral fractures after five years of alendronate. The two studies contributed data to the preceding analysis in the opposite roles, for that different endpoint. [All eight profiles and intervals](effects.csv) · [FLEX nonvertebral results](../pretreatment/README.md) · [HORIZON study](https://pubmed.ncbi.nlm.nih.gov/25215556/)

The source was the five-year radiographic outcome in the low femoral-neck groups of FLEX, stratified by prevalent vertebral fracture. Sources with and without a prevalent fracture each trained their own active and control models. After converting five-year forecasts to three years, the primary model predicted 6.9% after stopping for both groups that had no prevalent fracture, despite their different observed risks (3.1% and 11.5%). The source has no total-hip or on-treatment fracture input. Across all six eligible profiles, mean absolute error was 11.35 percentage points for the model, 11.17 for matched FLEX counts, and 9.71 for counts pooled across the two FLEX strata. Weighting by participants gave 7.91, 7.65 and 5.70 points, respectively. The evidence supports considering both hip measurements and intervening fractures at reassessment. The available model cannot reliably quantify an individual benefit from continuation. [FLEX imaging results, table 2](https://doi.org/10.1002/jbmr.11) · [Denominator reconstruction](flex_imaging.csv)

## Reproduction

The source models use ParticleGAN 0.16.2, both ALZ Unified v17 settings, two seeds and eightfold event enrichment. The runs retain both positive-draw and continuous readouts. Target counts played no part in fitting them. Direct forecasts and forecasts conditional on the observed target comparator risk have separate scores. Mean errors use equal weight for each stratum and each arm. A sensitivity analysis weights errors by the number of observed people in each arm. Confidence intervals use the observed participants. The duration conversion assumes a constant event hazard and ignores competing risks and censoring. [Analysis design](PROTOCOL.md) · [Observed counts](targets.csv) · [Direct risks](risks.csv) · [Conditional risks](conditional.csv) · [Prediction errors](scores.csv)

Run from the repository root.

```sh
root=research/replication_priorities
python3 -B "$root/marker_replication/evaluate.py"
python3 -B "$root/marker_replication/check_denominators.py"
```

To reproduce all 16 new arm fits, run the following with the [pinned training dependencies](../risk_readout/requirements.txt). Each invocation checks the installed distribution against the current release on PyPI.

```sh
root=research/replication_priorities
for stratum in no_vf with_vf; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B "$root/clinical_events/train_arms.py" enriched "$setting" "$seed" --data-dir "$root/marker_replication/$stratum" --check-pypi || exit 1
    done
  done
done
```
