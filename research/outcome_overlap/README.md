# Does teriparatide help people regain walking after femoral neck fracture fixation?

After internal fixation of low-trauma femoral neck fractures, two identically designed trials compared six months of daily teriparatide (20 µg subcutaneously) with placebo. Recruitment stopped early and the protocol pooled both trials. Figure 1 shows 78 randomized to teriparatide and 83 to placebo. Two placebo participants never received study drug and the publication’s full analysis set contains 78 and 81. [Randomized trials and flow diagram](https://pmc.ncbi.nlm.nih.gov/articles/PMC4814417/#Fig1)

At 12 months, 49/73 teriparatide and 43/74 placebo participants assessed had regained their prefracture walking status. The difference was +9.0 percentage points (unadjusted Newcombe 95% CI −6.5 to +23.9). Even allowing every unassessed participant any walking outcome, the difference in this randomized sample ranges from +0.2 to +17.4 points. Sampling uncertainty is much larger. Across those assignments the 95% interval envelope is −14.5 to +31.4. The direction in this sample warrants testing walking recovery in a study powered for that outcome. [Gait results and trial endpoints](https://pmc.ncbi.nlm.nih.gov/articles/PMC4814417/)

The gait-speed result depends more heavily on who could take the test. Among those measured, 51/57 versus 47/64 met the published speed and decline thresholds (+16.0 points, 95% CI +2.0 to +29.2). Across all 161 randomized patients the missing-outcome bounds are −14.1 to +35.7. The initial gait-speed reference was the first available test after becoming ambulatory. Postrevision efficacy observations were excluded, and walking aids were permitted. [Gait-speed definition, Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC4814417/#Tab5)

The centrally adjudicated four-part healing endpoint required freedom from revision, radiographic healing, pain control and ambulation. Exactly 46 patients in each arm met it (46/78 versus 46/79, difference +0.7 points, 95% CI −14.3 to +15.8). Radiographic healing occurred in 57/78 versus 61/81. During treatment 35/78 versus 40/81 reported adverse events. Two teriparatide patients died during treatment and one placebo patient died during observation. The committee attributed none of these deaths to the drug or index fracture. This exploratory evidence leaves a drug effect on hip repair unresolved. The question concerns recovery after fixation, distinct from prevention of new osteoporotic fractures. [Trial results](https://pmc.ncbi.nlm.nih.gov/articles/PMC4814417/) · [Source counts](source_counts.csv) · [Sensitivity analyses](treatment.json)

## Can the model recover the number with both favorable outcomes?

In the rehabilitation dataset, 46 participants assigned to conventional treadmill or usual physical therapy contributed documented independent walking at six and ten weeks. Both variants beat the simple methods in half 0. The empirical association gave a better log score and a smaller absolute error in half 1.

We gave each method the two documented outcome totals and size of the reserved arm. Missing measurements count as no documented success. Individual linkage was withheld for prediction and restored for scoring. Each arm’s model used 4,096 two-outcome draws per seed from the frozen 3,000-update ParticleGAN 0.16.2 fits with the Alzheimer’s Unified v17 settings. Generated counts were scaled to the real training arm size before smoothing. Published drug outcomes above were analyzed separately from this within-trial forecast. [Decision rule](PROTOCOL.md) · [Reference formulation](../patient_outcomes/formulation.json)

| Method | Log loss, half 0 | Log loss, half 1 | Absolute error, half 0 (pp) | Absolute error, half 1 (pp) |
| --- | ---: | ---: | ---: | ---: |
| Primary | 0.918 | 0.794 | 5.73 | 4.65 |
| Challenger | 0.918 | 0.794 | 5.73 | 4.65 |
| Empirical | 1.052 | 0.775 | 6.51 | 4.54 |
| Independence | 4.066 | 2.422 | 16.32 | 11.98 |
| Uniform | 1.498 | 1.589 | 10.42 | 9.09 |

Both measures favor smaller values. The log score evaluates the probability assigned to the observed joint count. Absolute error measures the difference between the expected and actual proportion of participants with both outcomes. Scores give each arm equal weight. Neither variant consistently improved on all simple references in both halves. Use direct linked outcomes or show feasible bounds when making a decision from separate totals. [Arm-level predictions and observations](scores.csv) · [Decision](decision.json)

## Reproduce

Run from the repository root using the environment documented for the arm-specific study. Each forecast reconstructs the four outcome combinations from its eight saved weights. The clinical calculation uses the public data extracts in this directory. [Environment and weight provenance](../arm_specific_response/README.md)

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/outcome_overlap/estimate.py margins 0
python -B research/outcome_overlap/estimate.py margins 1
python -B research/outcome_overlap/estimate.py forecast 0
python -B research/outcome_overlap/estimate.py forecast 1
python -B research/outcome_overlap/score.py
python -B research/outcome_overlap/treatment.py
```
