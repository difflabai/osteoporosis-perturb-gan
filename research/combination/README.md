# Do calcium and vitamin D together prevent another low-trauma fracture?

RECORD randomized 5,292 adults aged at least 70 who had been mobile before a low-trauma fracture. Four groups received placebo, calcium 1,000 mg/day, vitamin D3 800 IU/day, or both. Follow-up lasted 24 to 62 months. We counted people with at least one new low-trauma fracture. The other-fracture category includes people who had a new fracture and no recorded low-trauma fracture. [RECORD](https://pubmed.ncbi.nlm.nih.gov/15885294/) · [Original count table, page 5](https://gwern.net/doc/vitamin-d/2005-grant.pdf#page=5)

## Randomized outcomes

| Assignment | People | no documented new fracture | other new fracture only | new low-trauma fracture | Primary event |
| --- | ---: | ---: | ---: | ---: | ---: |
| Placebo | 1,332 | 1,136 | 17 | 179 | 179 (13.4%) |
| Calcium | 1,311 | 1,122 | 23 | 166 | 166 (12.7%) |
| Vitamin D3 | 1,343 | 1,131 | 24 | 188 | 188 (14.0%) |
| Calcium + vitamin D3 | 1,306 | 1,122 | 19 | 165 | 165 (12.6%) |

Adding the second agent to calcium changed the documented primary event rate by **−0.03 (95% CI −2.6 to +2.5) per 100**. The combination-minus-neither difference was −0.8 (95% CI −3.4 to +1.8) per 100. The additive interaction was −0.6 (95% CI −4.2 to +3.1) per 100. It measures how much the observed combination effect differed from the sum of the two individual effects. The cited intervals are pointwise. [All randomized comparisons and simultaneous bounds](contrasts.csv)

Only 54.5% of all randomized participants were still taking trial tablets at 24 months. Allocation to calcium reduced adherence by 9.4 percentage points (95% CI 6.6 to 12.2), partly due to gastrointestinal symptoms or difficulty taking tablets. This is the effect of offering the supplements in this population. The trial did not select for documented deficiency. For recent surgically repaired hip fracture, HORIZON separately tested adding annual IV zoledronic acid to background calcium and vitamin D. Estimated 24-month clinical fracture incidence was 8.6% versus 13.9% with placebo infusion. That trial addresses an active secondary-prevention treatment. [RECORD adherence and harms](https://pubmed.ncbi.nlm.nih.gov/15885294/) · [HORIZON Recurrent Fracture Trial](https://doi.org/10.1056/NEJMoa074941)

In the independent Porthouse primary-care trial, 3,314 older women with fracture risk factors were analyzed. Both arms received advice, and one was offered calcium plus vitamin D. Mean baseline dietary calcium intake was about 1,080 mg/day. For doctor-confirmed fractures, the reported practice-adjusted odds ratio was 1.01 (95% CI 0.71 to 1.43). Standardizing the two allocation periods to their enrollment shares gives an absolute difference of −0.02 (95% CI −1.4 to +1.5) per 100 over median follow-up of 25 months. The corresponding confirmed-fracture contrast in RECORD was −0.7 (95% CI −3.4 to +2.0) per 100. These studies do not establish a reduction in confirmed fractures from offering the combination in these settings. [Porthouse trial, tables 1 and 2](https://www.bmj.com/content/330/7498/1003) · [Stratum counts and absolute effects](replication.csv)

## Predicting the held-out combination

We trained on the group receiving neither treatment and the two groups receiving one treatment. Each treatment arm had two seeds and two transport settings, using the ALZ Unified v17 formulation on ParticleGAN 0.16.2 for 3,000 updates. Each fitted model generated 4,096 draws. Both the empirical and model-based predictions used the same source arms. An additive rule sums the probability changes for each category. A multiplicative rule sums changes in category log odds. Both impose a specified interaction assumption. The held-out combination supplies the only test arm. [Protocol and amendments](PROTOCOL.md) · [Training receipts](fits)

| Source | Rule | Event forecast | Error (percentage points) | Log loss |
| --- | --- | ---: | ---: | ---: |
| Observed | additive | 13.24% | 0.61 | 0.4554 |
| Observed | multiplicative odds | 13.19% | 0.56 | 0.4561 |
| Observed | neither | 13.46% | 0.83 | 0.4537 |
| Observed | first alone | 12.69% | 0.05 | 0.4537 |
| Observed | second alone | 14.02% | 1.39 | 0.4547 |
| Observed | mean of single agents | 13.35% | 0.72 | 0.4540 |
| ParticleGAN | additive | 9.94% | 2.69 | 0.4592 |
| ParticleGAN | multiplicative odds | 2.92% | 9.71 | 1.5476 |

The closest empirical forecast used **first alone** (error 0.05 percentage points). The closest model forecast used additive (error 2.69). No model rule beat every empirical rule on both primary-risk error and full-distribution log loss. Comparing the lowest-log-loss model and empirical forecasts, the mean paired loss difference was +0.0055 (conditional approximate 95% CI +0.0002 to +0.0107, lower favors the model). The interval covers held-out outcome sampling only, and the pair was selected by its observed score. [All predictions](scores.csv) · [Paired loss differences](loss_differences.csv)

The fits generated 0 draws in the unused category out of 49,152. Predictions exclude that category and renormalize. [Draw counts by checkpoint](draws.csv)

The estimated benefit of adding the second agent was +0.03 events prevented per 100 (95% CI −2.5 to +2.6). The decision analysis shows which rules would choose the combination if it had to prevent more than 0, 1, 2 or 5 events per 100. The thresholds illustrate how the decision changes with the value placed on an extra treatment. [Threshold-specific choices and observed shortfall](thresholds.csv)

The model missed a small but real outcome category. Seventeen of 1,332 placebo participants had a new fracture without a low-trauma fracture, but neither model seed generated that category in the 8,192 pooled primary placebo draws. Dividing by its near-zero smoothed probability gave the multiplicative model a 69.2% forecast for this category on combined supplements. The observed rate was 19/1,306 (1.5%). The model consequently predicted 9.7 low-trauma fractures prevented per 100 when vitamin D was added to calcium. The upper limit of the direct 95% interval was 2.6 prevented per 100. With the same additive rule, observed frequencies missed the primary rate by 0.61 points and ParticleGAN by 2.69. [Model draws](draws.csv) · [Decision thresholds](thresholds.csv)

## Reproduce

Use the [shared study environment](../clinical_response_replication/README.md) and run from the repository root.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/combination/forecast.py
python -B research/combination/score.py
python -B research/combination/thresholds.py
python -B research/combination/replicate.py

# Retrain the neither-treatment arm for one setting and seed in a separate checkout.
python -B research/combination/regimen.py neither primary 22
```
