# Does the early vertebral fracture benefit of raloxifene repeat for painful fractures?

Across two placebo-controlled trials in Japan and China, **0/194** women assigned to raloxifene 60 mg/day and **7/199** assigned to placebo had a new clinical vertebral fracture over 12 months. The crude difference was 35 fewer women with a fracture per 1,000 (approximate 95% CI 9–71 fewer). The primary publication combined the trials post hoc. With zero events in the active arm, the upper Wilson limit for the treated risk was still 19 per 1,000. The analysis excludes the 120 mg arm. The published combined counts cannot establish a separate effect in each country. [Combined Asian trials](https://doi.org/10.1007/s00774-006-0702-3) · [Observed risks and intervals](observed_intervals.csv)

The same dose and one-year horizon in MORE yielded 6/2,259 versus 19/2,292 women with a clinically apparent spinal fracture among those evaluated. This forecast 5.6 fewer per 1,000 in the later population. Four fresh ParticleGAN 0.16.2 fits on MORE alone assigned zero events to both arms when draws were classified at zero. The source-calibrated primary model forecast 0.8 **more** per 1,000. Both trial comparisons favored raloxifene on this painful outcome. The generator missed the benefit and every source-only forecast underestimated its observed size. [MORE, Table 2](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/211433) · [Forecasts fixed from MORE](forecasts.csv) · [All comparisons](scores.csv)

| Forecast | Predicted active / placebo cases per 1,000 | Predicted cases prevented per 1,000 | Absolute error in cases prevented |
| --- | ---: | ---: | ---: |
| MORE arm frequencies | 2.7 / 8.3 | 5.6 | 29.5 |
| Primary model, original readout | 0.0 / 0.0 | 0.0 | 35.2 |
| Primary model, calibrated readout | 5.9 / 5.1 | −0.8 | 36.0 |
| MORE risk ratio applied to observed Asian placebo risk | 11.3 / 35.2 | 23.9 | 11.3 |

The fourth row uses the observed target placebo risk and serves as a diagnostic. Moving the empirical relative effect to a higher baseline risk explains part of the absolute difference. Using everyone randomized in MORE as denominators for documented cases gives 5.0 fewer per 1,000. Few clinical events, incomplete fracture evaluation and differences between populations limit the precision of the benefit. A treatment choice also depends on vascular risk. In the separately randomized RUTH coronary-risk population, raloxifene increased venous thromboembolism and fatal stroke over a median 5.6 years. The two smaller trials provide limited information about these rarer harms. [MORE methods](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/211433) · [RUTH](https://doi.org/10.1056/NEJMoa062462)

## Reproduction

Use the Python 3.11 treatment environment with the pinned dependencies. The fitting command checks the shared ALZ formulation and trains 3,000 updates for each of two seeds and two settings. The subsequent forecasts use only the MORE data. The last command scores the saved predictions on the pooled external counts. Interval calculations use Wilson arm intervals and the unstratified Newcombe difference for the combined counts. The Brier score gives the two arms equal weight. [Design](PROTOCOL.md) · [Training counts](development.csv) · [Source environment and wheel verification](../risk_readout/README.md)

```sh
.venv-treatment/bin/python research/replication_priorities/care_setting/fit_source.py
python3 research/replication_priorities/care_setting/forecast.py
python3 research/replication_priorities/care_setting/evaluate.py
```
