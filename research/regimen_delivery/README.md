# What does switching oral risedronate from daily to monthly dosing change?

Monthly and daily risedronate produced similar lumbar-spine bone density gains. In the single-day monthly trial, 28/650 versus 25/642 women reported a nonvertebral fracture. Both monthly schedules had more patients with serious adverse events. Fracture equivalence and the cause of the safety difference remain uncertain.

Two double-blind trials in women with postmenopausal osteoporosis compared daily oral risedronate 5 mg with a monthly total of 150 mg taken over two consecutive days or in one day. Each trial followed participants for two years. The source two-day regimen used 75 mg on each day. Its average lumbar-spine bone mineral density gain at month 24 was 4.2%, versus 4.3% with daily dosing. The single-day monthly regimen gained 4.2%, versus 3.9% daily. The prespecified noninferiority tests concerned bone density, with a 1.5-percentage-point margin at one year and 2.0 points at two years. [Two-day schedule](https://pmc.ncbi.nlm.nih.gov/articles/PMC3528955/) · [Single-day schedule](https://pmc.ncbi.nlm.nih.gov/articles/PMC3536944/)

The model endpoint counts women with a clinical nonvertebral fracture reported as an adverse event. In the single-day trial, the 95% interval permits up to 2.64 additional women with this outcome per 100 on monthly dosing. That trial also recorded 4 versus 6 clinical vertebral fractures and 15 versus 14 people with a new radiographic vertebral fracture. The two-day trial recorded 6 versus 5 clinical vertebral fractures and 16 versus 15 people with new radiographic vertebral fractures. Radiographic analyses require follow-up imaging. Each schedule comparison had too few fractures to establish equal fracture prevention. [Two-day trial, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3528955/) · [Single-day trial, Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC3536944/)

## Randomized outcomes

Differences are monthly minus daily per 100 people. Intervals are pointwise Newcombe 95% intervals for crude proportions. Lower event risk is favorable.

| Trial | Outcome | Monthly | Daily | Difference per 100 (95% CI) |
|---|---|---:|---:|---:|
| Two consecutive days monthly | Nonvertebral fracture | 35/616 | 31/613 | +0.62 (−1.94 to +3.20) |
| Two consecutive days monthly | Upper GI adverse event | 162/616 | 169/613 | −1.27 (−6.22 to +3.69) |
| One day monthly | Nonvertebral fracture | 28/650 | 25/642 | +0.41 (−1.81 to +2.64) |
| One day monthly | Upper GI adverse event | 169/650 | 148/642 | +2.95 (−1.75 to +7.62) |

## Serious adverse events and treatment persistence

Serious adverse events occurred in 89/616 versus 66/613 women in the two-consecutive-day trial, and 77/650 versus 51/642 in the single-day trial. An exploratory equal-weight average of the two randomized differences was **+3.79 people per 100** (pointwise 95% CI +1.32 to +6.27). This summary was added after inspecting the two safety tables. In the single-day trial the excess was spread over several organ-system categories. The aggregate data do not identify a common cause or establish that each event was drug-related. [Two-day trial, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3528955/) · [Single-day trial, Table 1 and discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC3536944/)

Withdrawals due to adverse events were 79 versus 85 and 80 versus 84. The equal-trial difference was −0.91 per 100 (95% CI −3.55 to +1.73). The two trials recorded 3 versus 6 and 0 versus 4 deaths. Convenience, treatment persistence, fractures and serious adverse events each require their own evidence. The trials did not compare the two monthly schedules against one another. [Safety denominators](safety.csv) · [Differences and uncertainty](safety_effects.csv)

## How much does a small local sample help?

Each method starts with the same source trial. The generators and empirical methods first estimate the event probability in each arm. The robust methods initially give equal probability to borrowing 25 source-informed observations and using a weak local prior. The local sample updates those weights independently in each arm. The fixed empirical method always borrows. The pooled method gives both arms the same source risk. We also evaluate a wholly local estimate. The final scores average over every possible calibration sample of a given size, drawn without replacement, and score the remaining participants. The number of independent trials stays fixed. [Frozen design](PROTOCOL.md) · [Source probabilities](priors.csv)

The first three columns show expected absolute error in the held-out treatment difference, in percentage points. Lower values are better. At zero local patients the held-out group is the entire trial. At larger calibration sizes the remaining observed treatment difference varies across splits.

| Method | No local patients | 25 per arm | 100 per arm | Log loss at 25 per arm |
|---|---:|---:|---:|---:|
| ParticleGAN, primary | 0.41 | 3.39 | 2.21 | 0.1849 |
| ParticleGAN, alternative | 0.41 | 2.99 | 2.13 | 0.1796 |
| Empirical arm risks, robust | 0.11 | 2.74 | 2.11 | 0.1781 |
| Pooled arm risk, robust | 0.41 | 2.79 | 2.11 | 0.1781 |
| Empirical arm risks, fixed | 0.19 | 2.22 | 2.02 | 0.1765 |
| Local patients only | 0.41 | 4.24 | 2.43 | 0.1853 |

At 25 local participants per arm, the primary generator missed the prespecified comparison against both the robust arm-specific empirical rule and the wholly local rule. Its primary source risk was 0.01% in both arms. In an exploratory label check across all eight fits, 8 produced some different continuous scores when the treatment label changed, with 0 classification changes among 32,768 paired draws. Every fit produced equal positive counts in the two arms. Any predicted treatment difference after calibration therefore came from local participants. [Paired label audit](label_checks.csv) · [Source draw counts](draws.csv) · [All prespecified comparisons](comparisons.csv)

The primary generator produced zero source fracture positives at both seeds in both arms. Its smoothed source risk was 0.0061% despite 35 and 31 observed fractures. Fixed empirical borrowing had lower loss and difference error in the new trial.

The calculation conditions on published aggregate counts. It measures prediction error under repeated splits of these particular trials. It cannot establish individual treatment effects or the expected error in every new clinic. Calibration sizes 10 and 50 and borrowing strengths 5 and 100 are available alongside both endpoints. [Full learning curves and borrowing weights](curves.csv)

## Reproduce

Use the [shared study environment](../clinical_response_replication/README.md). All eight new fits use the [ALZ Unified v17 settings](../patient_outcomes/formulation.json), ParticleGAN 0.16.2, two seeds, two transport settings and 3,000 updates per fit. The source-only freeze uses 4,096 draws per seed and arm. Each draw is synthetic. The independent units for clinical comparisons are trial participants.

```sh
python research/verify_formulation.py --check-pypi
python research/regimen_delivery/train.py prepare
python research/regimen_delivery/analyze.py freeze
python research/regimen_delivery/analyze.py score
python research/regimen_delivery/labels.py
python research/regimen_delivery/safety.py
python research/regimen_delivery/test_borrowing.py
```

Refit the primary endpoint and setting with seed 22 using `python research/regimen_delivery/train.py fit primary primary 22`. The [checkpoint receipts](fits) record the training curves and source hashes.
