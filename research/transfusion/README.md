# Does more postoperative blood transfusion help people walk again after hip fracture?

In FOCUS, routinely maintaining hemoglobin at 10 g/dL used **1,866 red-cell units versus 652** under a strategy allowing transfusion for anemia symptoms or hemoglobin below 8 g/dL. At 60 days, 647/998 versus 654/1,001 people were alive and able to walk across a room without human assistance. The clearest reason to study a different threshold comes from a separate trial in frail nursing-home residents, where survival differed at 90 days. The larger trial enrolled people who could walk independently before fracture and excluded active bleeding, symptoms of anemia at randomization and a recent myocardial infarction. [FOCUS trial](https://doi.org/10.1056/NEJMoa1012452) · [TRIFE trial](https://doi.org/10.3109/17453674.2015.1006980)

![Pilot and model forecasts for walking compared with FOCUS, alongside infarction and mortality contrasts in clinical subgroups](outcomes.png)

## Walking, survival and blood use

FOCUS randomized 2,016 people aged 50 or older who had cardiovascular disease or risk factors and postoperative hemoglobin below 10 g/dL. Walking aids were allowed. In the restrictive group, clinicians could transfuse for cardiac chest pain, heart failure, or persistent tachycardia or hypotension despite fluid replacement. The trial specified transfusion below 8 g/dL for patients with dementia who might be unable to report symptoms. The intervention ended at discharge or day 30. Among those with recorded exposure, 970/1,003 versus 413/1,007 received blood after randomization. The difference was 55.7 percentage points, or about **121 additional units per 100 assessed patients**. [FOCUS methods and table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC3268062/)

| Measured outcome | Liberal | Restrictive | Liberal minus restrictive |
| --- | ---: | ---: | ---: |
| Death or walking dependence at 30 days | 459/995 | 481/1,000 | −2.0 points (published 99% CI −7.7 to +3.8) |
| Death or walking dependence at 60 days | 351/998 | 347/1,001 | +0.5 points (published 95% CI −3.7 to +4.7) |
| Death by 60 days | 76/998 | 66/1,001 | +1.0 point (published 99% CI −1.9 to +4.0) |
| Myocardial infarction in hospital | 23/1,005 | 38/1,008 | −1.5 points (published 99% CI −3.5 to +0.5) |
| Infarction, unstable angina or death in hospital | 43/1,005 | 52/1,008 | −0.9 points (published 99% CI −3.3 to +1.6) |

Seventeen people lacked the 60-day composite. Assigning each missing outcome to maximize benefit or harm gives point differences of −0.3 to +1.4 percentage points across all randomized people. The envelope of the corresponding 95% intervals is −4.5 to +5.5. If walking dependence carries anywhere from zero to the full loss assigned to death, all five prespecified weights give a measured absolute difference of at most 1.1 points in FOCUS. In longer follow-up, 432/999 versus 409/1,003 died, with a hazard ratio of 1.09 (95% CI 0.95–1.25). [FOCUS tables 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3268062/) · [Long-term randomized follow-up](https://doi.org/10.1016/S0140-6736(14)62286-8) · [Missing-data and preference calculations](results.json)

## Who might benefit from a higher threshold?

**Prior coronary artery disease.** A post hoc FOCUS analysis reported in-hospital infarction in 13/401 versus 25/403 coronary patients. Its published p value was 0.048. A two-sided Fisher exact test gives 0.066 using the same counts. In the rest of FOCUS, subtracting those counts from the original endpoint table gives 10/604 versus 13/605. The difference between the two absolute treatment effects is −2.5 points (95% interval −6.0 to +0.9, Wald interaction p = 0.14). The coronary subgroup's own primary cardiac composite, including heart failure, occurred in 37/402 versus 38/403. Endpoint-specific denominators differ, and the reanalysis's day-30 restrictive composite disagrees by one with the sum of its components. The calculations below use the published infarction and 60-day counts. [Coronary reanalysis](https://doi.org/10.1186/s12872-024-04151-z) · [Original trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC3268062/)

At the FOCUS mix of 805/2,016 with prior coronary disease, applying the liberal strategy only to that subgroup projects **48 more red-cell units per 100** than using the restrictive strategy throughout. Per 100 patients the same calculation projects 1.18 fewer in-hospital infarctions (95% interval 2.42 fewer to 0.003 more), 0.92 more deaths by 60 days (0.63 fewer to 2.48 more), and 0.58 more deaths or walking limitations (2.12 fewer to 3.26 more). These are exploratory estimates obtained by weighting randomized subgroup rates to a common population. Individual patients can experience multiple endpoints. The coronary-history signal is too uncertain to support selecting a higher threshold on that basis. Acute myocardial infarction requires its own evidence. The AABB's orthopedic guidance allows an 8 g/dL threshold in stable patients, while its separate acute-infarction guideline conditionally suggests a liberal strategy below 10 g/dL with low-certainty evidence. [Subgroup calculations](score.py) · [AABB orthopedic guidance](https://doi.org/10.1001/jama.2023.12914) · [AABB acute-infarction guidance](https://doi.org/10.7326/annals-25-00706)

**Nursing-home residence.** The Danish TRIFE trial randomized 284 nursing-home and sheltered-housing residents to transfusion below 11.3 or 9.7 g/dL over 30 days. Median blood use was three versus one unit. Residence was a randomization stratum, and the investigators based the power calculation on nursing-home residents. Under the liberal strategy, 18/90 nursing-home residents died by day 90 versus 32/89 under the restrictive strategy, a difference of −16.0 points (95% interval −28.4 to −2.8). In sheltered housing, deaths were 12/50 versus 8/55, a difference of +9.5 points (−5.7 to +24.6). The difference between effects was −25.4 points (−45.0 to −5.4, unadjusted for multiple comparisons). The 30-day interaction was much smaller and uncertain. Overall mortality was 30/140 versus 40/144 at 90 days, and the groups showed no clear difference in daily function. On day 10, 32/140 versus 38/144 were independent or moderately dependent on the modified Barthel scale. The trial assigned zero function to people who died. [TRIFE tables 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC4443456/)

This makes **90-day survival and function in previously dependent nursing-home residents** a concrete replication target. FOCUS used lower triggers, required prefracture independent walking, and its long-term mortality interaction by nursing-home residence had p = 0.84. Neither FOCUS nor the small TRIFE subgroup establishes a general transfusion rule for that population. [FOCUS extended subgroup analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC4498804/) · [TRIFE](https://doi.org/10.3109/17453674.2015.1006980)

## External test of the pilot forecasts

In the earlier 84-person randomized pilot, 23/42 versus 25/41 were observed alive and independently walking at 60 days. Fewer people died in the liberal arm, but more survivors needed help to walk. We trained on the three mutually exclusive states, using the two ALZ Unified v17 configurations and both seeds. The larger FOCUS trial contributed only evaluation outcomes for this test. Aggregate counts suffice for arm-level forecasts and cannot support individual treatment selection. [Pilot study](https://pubmed.ncbi.nlm.nih.gov/9661685/) · [Retrospective protocol](PROTOCOL.md) · [Frozen forecasts](forecasts.json)

| Pilot-only method | FOCUS three-state Brier score | Largest error in death or composite treatment contrast |
| --- | ---: | ---: |
| Observed rate within each arm | 0.51038 | 8.46 points |
| Add half a count to each arm and state | 0.51150 | 8.22 points |
| Pooled pilot rates in both arms | **0.50296** | **1.02 points** |
| Primary ParticleGAN, 3,000 updates | 0.51128 | 1.02 points |
| Challenger ParticleGAN, 3,000 updates | 0.51123 | 1.02 points |

The primary model predicted independent walking in **56.0% of both groups**. In FOCUS the observed rates were 64.8% and 65.3%. The continuous generated values differed between arms, but none of the 4,096 paired draws in any final fit crossed a state boundary when the arm changed. Primary Brier scores after 750 and 1,500 updates were 0.51461 and 0.51167. Assigning the missing pilot survivor either walking outcome gave empirical Brier scores of 0.50996 and 0.51090. Pooling the pilot arms remained the best simple forecast. [Archive of model parameters and draws](weights/) · [External scores](results.json)

## Prospective test in RESULT-Hip

The UK trial compares triggers of 9 and 7.5 g/dL. The live registry lists 30-day mortality and transfusion exposure, both secondary endpoints, and targets 842 participants. On 7 December 2026 its link labelled “results article” pointed to the trial **protocol**. We found no public randomized arm counts. The primary outcome also includes cardiac events and new myocardial injury. The four new fits use FOCUS alone and forecast only the two comparable secondary outcomes. The independent RESULT-NOF feasibility comparison found troponin-defined injury in 14/26 versus 24/34 assessed participants, with a reported 95% difference interval of −41.3 to +7.8 points. That measurement is broader than adjudicated infarction. [RESULT-Hip registry](https://www.isrctn.com/ISRCTN28818784) · [Published protocol](https://pubmed.ncbi.nlm.nih.gov/42893795/) · [RESULT-NOF](https://pubmed.ncbi.nlm.nih.gov/32703548/)

| Forecast, liberal / restrictive | Death by day 30 | Received red cells |
| --- | ---: | ---: |
| Primary ParticleGAN | 6.4% / 6.4% | 100.0% / 31.9% |
| FOCUS arm-specific rates | 5.2% / 4.3% | 96.7% / 41.0% |
| UK protocol mortality assumption and feasibility trial blood use | 7.0% / 7.0% | 96.2% / 41.7% |

The 100% prediction is the observed fraction of generated draws. Compare these forecasts with the randomized groups when a compatible report appears. All models, scoring rules and comparators were fixed before public target counts were available to this analysis. [Evaluation plan](RESULT_HIP.md) · [Frozen probabilities](result_hip_forecasts.json) · [Prospective scoring code](prospective.py)

## Reproduction

Use Python 3.11, the [CPU model environment](../replication_priorities/risk_readout/requirements.txt), SciPy, statsmodels, requests, Beautiful Soup, lxml, matplotlib and Pillow. Run the commands from this directory. Every fit checks the current PyPI release, downloaded wheel and installed package sources, plus the ALZ formulation hash. All eight fits used ParticleGAN 0.16.2, seeds 22 and 251, 3,000 updates and 4,096 final draws per condition per seed. Both sets reproduced all archived arrays on repeat training. [Formulation](../replication_priorities/inputs/formulation.json) · [Release](https://pypi.org/project/particlegan/0.16.2/)

```bash
python -B pilot.py
python -B sources.py
python -B registry.py
for variant in primary challenger; do
  for seed in 22 251; do
    python -B fit.py "$variant" "$seed" || exit 1
    python -B fit.py "$variant" "$seed" --result-hip || exit 1
  done
done
python -B forecast.py
python -B score.py
python -B prospective.py
python -B verify.py
python -B figure.py
```

For a future compatible report, use `prospective.py --target FILE`. The JSON object needs the `trial` value `ISRCTN28818784` and the reported endpoint keys `death30` and/or `transfused`. Each endpoint maps `liberal` and `restrictive` to a pair of integers giving events and assessed people. The scorer leaves the overall advancement decision pending when either endpoint is missing. [Independent numerical checks](verify.py)
