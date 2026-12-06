# Does offering hip protectors prevent fractures in residential care?

An early Finnish study reported fewer hip fractures with protectors. In an independently randomized Australian trial, **eight hip fractures occurred among 86 women offered protectors and seven among 88 controls**. A 72-week facility-wide offer in Belfast also showed little difference. Whether residents wear the protector during a fall matters to the implementation decision.

## What changed when facilities offered the device?

The Finnish study enrolled ambulatory older adults with fracture risk factors and randomized treatment units. Hip fractures occurred at 21.3 versus 46.0 per 1,000 person-years, with a reported hazard ratio of 0.40 (95% CI 0.20–0.80). After units were assigned, 31% in intervention units and 9% in control units initially declined. The analysis did not account for clustering. Fifteen recipients reported skin irritation or abrasion. These features limit how confidently the measured benefit transfers to another facility. [Kannus trial and methods](https://doi.org/10.1056/NEJM200011233432101)

Cameron and colleagues randomized 174 women aged at least 75 with recent falls in 32 Australian aged-care facilities. Protectors were in place during 54% of falls in the intervention arm. The **unadjusted hip-fracture HR was 1.46 (95% CI 0.51–4.20)** over 18 months. There were 28 deaths in each arm. The full results pair an adjusted HR of 1.55 with the interval 0.53–4.51. The abstract combines the unadjusted estimate with the adjusted interval. We use the matching estimate and bounds in the full results. The study leaves substantial uncertainty in either direction. Comparisons between falls with and without a protector are subject to differences in who wore it and when. [Cameron, full results](https://doi.org/10.1093/ageing/30.6.477)

Belfast randomized 127 nursing and residential homes to usual practice or a free-protector offer supported by a nurse facilitator. Over 72 weeks the corresponding fracture rates were 6.22 per 100 in intervention homes and 5.92 in controls. The cluster-adjusted rate ratio was 1.05 (0.77–1.43). Holding the observed control rate fixed gives a difference of **3 more fractures per 1,000**, with bounds from 14 fewer to 25 more. These bounds propagate uncertainty in the ratio alone. Use fell from 37.2% initially to 19.9% at 72 weeks. The trial provides direct evidence about a facility-wide offer with this level of uptake. A head-to-head comparison of two feasible ways to sustain wear would need to measure wear during falls, skin injury and hip fractures. [Belfast trial](https://pubmed.ncbi.nlm.nih.gov/15381506/) · [Absolute rate calculation](absolute.csv)

## Did the range check catch a misleading forecast?

It withheld the earlier high-dose vitamin D forecast of a fall-rate ratio of 0.87. The measured ratios were 1.13 (0.89–1.43) in the D-Health diaries and 2.33 (1.49–3.63) in the separate Colorado long-term-care trial. The latter was a secondary outcome. For the hip protector the Finnish signal fell **inside** the training range. ParticleGAN returned an HR of **0.48** and the Australian trial observed 1.46. A forecast of no effect was closer. A check on the size and precision of the earlier effect cannot detect a change in how a device is offered or worn. [Vitamin D trials and model audit](../vitamin_d_transfer/README.md)

## How often did the range check return a forecast?

The check accepted 4 of five historical programs in this repository. The table shows mean absolute error in units of the earlier estimate’s standard error. Every method is scored on the same accepted cases in the middle column. The last column uses the earlier measured estimate wherever the method abstained. Each program contributes once. A blank in the returned-prediction column means abstention. [Coverage and errors](coverage.csv) · [New clinical estimates in original units](clinical.csv)

| Method | All five | Accepted programs only | All five with fallback |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 2.21 | 1.69 | 1.41 |
| ParticleGAN challenger | 2.21 | 1.69 | 1.41 |
| Earlier estimate | 1.17 | 1.39 | 1.17 |
| Half the earlier effect | 0.94 | 0.96 | 0.82 |
| No effect | 1.45 | 1.32 | 1.11 |
| Linear regression | 2.03 | 1.83 | 1.52 |
| Kernel on observed programs | 2.38 | 1.83 | 1.52 |

The four checkpoints use ParticleGAN 0.16.2 and the ALZ Unified v17 training code. Eight drug programs from the other two diseases supplied the original training data. This analysis reuses their weights and evaluates the two seeds per setting on a new program. The primary and challenger gave the same predictions. This check is retrospective, and the range rule was motivated by a known error. Synthetic draws add no clinical observations. [Protocol](PROTOCOL.md) · [Source estimate](anchor.csv) · [Validation estimates](outcomes.csv) · [Original training and checkpoints](../vitamin_d_transfer/README.md)

## Reproduce the analysis

Run these commands from the repository root in the participant-model environment. The first replay verifies the original checkpoint receipts and reads only earlier estimates and development data to produce the forecasts.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B research/forecast_support/forecast.py
python -B research/forecast_support/score.py
python -B research/forecast_support/absolute.py
python -B research/verify_formulation.py --check-pypi
```
