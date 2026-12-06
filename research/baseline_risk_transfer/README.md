# Does accelerating hip-fracture surgery reduce delirium or mortality?

In HIP ATTACK, surgery at a median of 6 hours after diagnosis versus 24 hours led to 2.9 fewer delirium cases per 100 by day seven (95% CI 0.7 to 5.1). Ninety-day mortality and major complications were similar between groups.

## What changes the treatment decision?

In the 60-person pilot, delirium within seven days occurred in 4/30 people assigned to accelerated care and 9/30 assigned to standard care. In the larger international trial the counts were 132/1,487 and 175/1,483. At the later control risk, the observed delirium difference corresponds to about one fewer case for every 34 people assigned accelerated surgery. Delirium was a secondary endpoint. The intervention also shortened time to mobilization. The study enrolled people having hip-fracture surgery without requiring a diagnosis of osteoporosis. [HIP ATTACK pilot, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3883849/) · [HIP ATTACK randomized trial](https://doi.org/10.1016/S0140-6736(20)30058-1) · [Investigators’ delirium counts](https://ota.org/sites/files/abstracts/2020/OTA%20AM20%20Paper%20Borges.pdf)

At 90 days, 140 versus 154 participants had died (hazard ratio 0.91, 95% CI 0.72 to 1.14). The coprimary composite of death or major complications occurred in 321 versus 331 (hazard ratio 0.97, 95% CI 0.83 to 1.13). The unadjusted mortality contrast allowed approximately 1.2 more to 3.1 fewer deaths per 100. Usual care already delivered surgery at a median of one day. This comparison informs the incremental value of moving surgery into the first few hours. NICE recommends surgery on the day of or the day after admission and prompt management of correctable comorbidities. [HIP ATTACK primary outcomes](https://pubmed.ncbi.nlm.nih.gov/32050090/) · [NICE timing recommendation](https://www.nice.org.uk/guidance/cg124/chapter/recommendations) · [Absolute contrasts](clinical.csv)

A post-hoc analysis of the 322 participants with an elevated admission troponin found 17/163 versus 36/159 deaths. Only 1,392 of all 2,970 had a cardiac biomarker measured on arrival. A later observational study of hip fracture with myocardial injury found a three-month mortality difference of 0.0 percentage points (95% CI −1.2 to 1.2) across 8,184 matched pairs operated a day apart. That cohort used different timing contrasts and remains subject to treatment selection. The randomized subgroup signal is a reason to test a targeted strategy. It cannot quantify the benefit of triage by troponin in everyone presenting with a fracture. [Randomized subgroup](https://pubmed.ncbi.nlm.nih.gov/39052767/) · [Matched observational cohort](https://pubmed.ncbi.nlm.nih.gov/43084971/)

## What could the earlier trial predict?

With the later control rate, ParticleGAN predicted about 50 delirium cases among 1,487 people. Its 95% count interval of 24 to 69 missed the observed 132. The model using only the earlier trial predicted 155. Halving the pilot log odds ratio and applying it to the later control predicted 116 and outperformed the models. Both the control risk and the apparent relative treatment effect changed across the two trials.

The earlier trial’s two arm counts and the later trial’s control count were available at forecast time. Only the later treated count was held out of the calculation. The alternative forecast omitted the later control count. Both sets of forecasts were committed before scoring. All results were publicly available when the studies were chosen. [Trial inputs](design.json) · [Frozen count distributions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/1e7c79040d20aaac86f9b3aceda74fac0090c4d6) · [Protocol](PROTOCOL.md)

| Forecast with later control available | Expected treated count | 95% predictive count range | Count log loss | Individual Brier loss |
| --- | ---: | ---: | ---: | ---: |
| Earlier treated risk | 215.8 | 68–428 | 5.578 | 0.084068 |
| Transfer risk difference | 34.1 | 0–240 | 6.826 | 0.085222 |
| Transfer risk ratio | 90.1 | 23–217 | 5.562 | 0.081685 |
| Later control risk alone | 175.9 | 142–211 | 7.095 | 0.081759 |
| Transfer log odds ratio | 81.9 | 17–222 | 5.807 | 0.082025 |
| Half earlier log odds ratio | 115.5 | 54–202 | 4.778 | 0.081012 |
| Linear regression | 46.6 | 25–75 | 14.361 | 0.084186 |
| Observed-data kernel | 47.4 | 14–70 | 32.265 | 0.084128 |
| ParticleGAN primary | 49.7 | 24–69 | 34.062 | 0.083955 |
| ParticleGAN challenger | 49.7 | 24–69 | 34.062 | 0.083955 |

The count log loss is the negative log probability of the exact observed count. The Brier loss scores the mean event probability for each participant. Lower values are better. The model trained on eight prior drug programs in the other two disease areas and reused four ALZ Unified v17 checkpoints on ParticleGAN 0.16.2. Both settings gave the same projections to recorded precision. The source’s standardized log odds ratio was within the training range. Across simulated source effects, 93.6% were inside. People in the new trial supplied no training examples. [Training cohorts and recipe](../vitamin_d_transfer/PROTOCOL.md) · [Support check](support.json) · [Results with and without the later control](scores.csv)

The predictive ranges allow for sampling in the three known arms and binomial variation among the later treated participants. They omit differences in treatment effect between settings beyond those represented by each rule. For an illustrative five-per-100 absolute benefit, ParticleGAN assigned 100.0% probability, conditional on its assumptions. That number can be overconfident. The separate clinical intervals use the actual randomized groups. [Model-based threshold probabilities](forecasts.csv) · [Thresholds against the observed contrast](thresholds.csv)

The original integration used 2,048 Sobol points. After the hip-fracture tail miss, we independently integrated the same predictions with increasing orders of Gauss–Jacobi quadrature in all three projects. At 64 nodes per arm, the primary count log loss was 32.361, compared with the frozen approximation of 34.062. The source-only score moved by 0.031 between orders 32 and 64, so this trial also includes an order-96 check. The numerical sensitivity preserved the model comparison on the two prespecified scores. [Numerical sensitivity](quadrature.csv) · [Advancement result](decision.json)

## Reproduce

From the repository root, run the following commands with the pinned dependencies. Both forecast commands run without the later treated results. The later evaluation and quadrature sensitivity use the observed count.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/baseline_risk_transfer/forecast.py
python -B research/baseline_risk_transfer/without_local.py
python -B research/baseline_risk_transfer/evaluate.py
python -B research/baseline_risk_transfer/quadrature.py
python -B research/verify_formulation.py --check-pypi
```
