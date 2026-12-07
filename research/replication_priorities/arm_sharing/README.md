# Can a model trained on HORIZON predict one-year vertebral fractures in Japan?

At one year, the Japanese ZONE trial recorded new vertebral fractures on imaging in 7/330 participants on zoledronic acid and 10/327 on placebo. That is 0.94 fewer people with a fracture per 100 treated (unadjusted 95% CI from 3.64 fewer to 1.66 more, Newcombe method). The report gives a risk ratio of 0.69 (95% CI 0.27–1.80, Fisher P=0.4732). The rounded Kaplan–Meier estimates were 2.1% and 3.1%. These are two summaries of the same trial. At two years the estimated difference was larger. [Japanese clinical study report, Tables 2-6 and 2-7](https://www.pmda.go.jp/drugs/2016/P20160927002/100898000_22800AMX00682_K101_1.pdf#page=48) · [Trial publication](https://pmc.ncbi.nlm.nih.gov/articles/PMC5206287/) · [Time course](../early_visits/README.md)

| One-year forecast from HORIZON | Predicted active minus placebo, pp | Absolute error vs ZONE Kaplan–Meier, pp | Mean absolute error across the two arm risks, pp |
| --- | ---: | ---: | ---: |
| Shared model, fraction of positive draws | 0.00 | 1.00 | 2.60 |
| Separate models, fraction of positive draws | 0.00 | 1.00 | 2.60 |
| HORIZON arm frequencies | −2.23 | 1.23 | 0.62 |
| HORIZON arm frequencies shrunk halfway to their pooled rate | −1.12 | 0.12 | 0.06 |

In HORIZON, 42/2,814 treated and 106/2,847 placebo participants with evaluable imaging had a new vertebral fracture by year one. Even with 4,096 draws per seed, the primary model assigned a zero event frequency to both arms. Its odds-ratio correction is undefined at that boundary. The separate model’s continuous readout yielded risks of 0.21% and 0.54%. Both are below ZONE’s observed risks. Shrinkage gave the closest contrast among these four alternatives, on 17 observed fractures. Sampling uncertainty is large enough that this comparison cannot establish a forecasting advantage. Forecasts for fracture after intensive care still await the BONE ZONE outcome. [FDA statistical review, year-one counts](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2007/022080s000_StatR.pdf#page=7) · [ZONE counts](zone_counts.csv) · [Prospective prediction](../prospective/README.md)

## Reproducing the forecasts

The fracture comparison includes four fresh shared fits and eight separate-arm fits. Both approaches use the same ALZ Unified v17 architecture, ParticleGAN 0.16.2, two transport settings and seeds 22 and 251. The separate approach fits one model per randomized arm on the development counts alone. At 1,500 updates per arm it matches the shared model’s total of 3,000 updates. Continuing to 3,000 per arm doubled the total updates and gave the same primary positive-draw forecasts at the reported precision. The tables use the average of the two primary seed forecasts. Continuous predictions, the challenger, arm-level errors and simple baselines are available in the score files. These are retrospective checks on published outcomes. [Protocol](PROTOCOL.md) · [ALZ configuration](../inputs/formulation.json) · [Development counts](development.csv) · [Forecasts](forecasts.csv) · [Scores](scores.csv)

From the repository root, check the saved results offline with the first command. Use the pinned training dependencies to repeat the fits and verify the current PyPI wheel. [Dependencies](../risk_readout/requirements.txt)

```sh
python3 research/replication_priorities/arm_sharing/evaluate.py
python3 research/replication_priorities/arm_sharing/train_arms.py vertebral_fracture --check-pypi
```
