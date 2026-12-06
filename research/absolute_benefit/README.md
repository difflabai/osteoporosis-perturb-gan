# How large is the vertebral fracture benefit of raloxifene when vascular risk is high?

Raloxifene reduced painful vertebral fractures in women with osteoporosis and in a separate population selected for coronary disease or cardiovascular risk factors. In the latter setting the absolute reduction was smaller, despite longer follow-up. Venous thromboembolism and fatal stroke weigh against the fracture benefit, while a reduction in invasive breast cancer adds a separate consideration.

In the three-year MORE osteoporosis trial, 47/2,557 women on raloxifene 60 mg daily and 81/2,576 on placebo had a new clinically apparent vertebral fracture. The crude difference was 13.1 per 1,000. The case definition requires symptoms in addition to radiographic evidence. [MORE clinical fracture analysis](https://jamanetwork.com/journals/jamainternalmedicine/fullarticle/211433) · [All-randomized counts](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c9b60ef1-c88b-4363-9a28-5854b7ff8a50)

In RUTH, 64/5,044 versus 97/5,057 women had a clinical vertebral fracture during a median 5.6 years. This corresponds to 6.5 fewer per 1,000 randomized women (95% CI 1.6 to 11.5 fewer) or about 1.3 fewer per 1,000 woman-years in the published time-based analysis. For nonvertebral fractures the hazard ratio was 0.96 (95% CI 0.84 to 1.10), and for hip or femur fractures it was 0.85 (0.64 to 1.13). The crude person risks here describe each trial’s own follow-up. Censoring, clinical ascertainment, population and duration prevent interpreting the cross-trial difference as a causal effect of cardiovascular risk. [RUTH randomized trial](https://doi.org/10.1056/NEJMoa062462) · [Clinical fracture sites](https://pubmed.ncbi.nlm.nih.gov/17892376/)

Per 1,000 randomized RUTH participants there were also **5.9 fewer invasive breast cancers** (40 versus 70), **6.4 more venous thromboembolic events** (103 versus 71) and **4.0 more fatal strokes** (59 versus 39). The original time-to-event estimates were HR 0.56 for invasive breast cancer, 1.44 for thromboembolism and 1.49 for fatal stroke. Total coronary events, total stroke and all-cause death showed no clear difference. [Original event counts and time-to-event comparisons](https://doi.org/10.1056/NEJMoa062462) · [Crude absolute effects and intervals](clinical_effects.csv)

A secondary analysis asked whether the Framingham Stroke Risk Score could identify whom to spare this risk. Among RUTH participants without a prior cerebrovascular event, the fatal stroke hazard ratio was 1.75 (95% CI 1.01 to 3.02) at scores of 13 or higher and 1.08 (0.49 to 2.37) below 13. The treatment-by-score interaction had P=0.33. The score predicted background stroke risk, but the trial did not validate 13 as a cutoff for the drug’s relative harm. [Risk-score analysis of MORE and RUTH](https://pubmed.ncbi.nlm.nih.gov/19540454/)

If preventing a clinical vertebral fracture and avoiding a thromboembolic event are weighted equally, their point estimates nearly cancel (+0.1 event equivalents per 1,000). Giving all four outcomes equal weight yields +2.0 per 1,000. Giving fatal stroke twice the weight of each other outcome changes this to −1.9. Both joint intervals cross zero. These sums describe specified preferences about events. Participants can experience more than one event. With only arm totals, the difference in participants with **none of the four recorded events** ranges from 33.6 fewer to 34.4 more per 1,000. Other causes of death and individual risk factors remain outside that endpoint. [Preference calculations](preferences.csv) · [Overlap bounds](overlap.csv)
For each scenario, net benefit is the weighted sum of marginal differences. Joint 95% uncertainty bounds use simultaneous Bonferroni-adjusted exact binomial limits for every arm and endpoint. They are conservative and allow arbitrary within-person dependence. The overlap ranges show all counts compatible with the observed margins before allowing for sampling uncertainty.


## Can the earlier trial predict the absolute benefit?

We supplied the comparison trial’s observed placebo frequency and withheld its treated outcome from the calculation. The results below use **fewer people with clinical vertebral fractures per 1,000 randomized over the trial**. Each model prediction is the median of the previously frozen distribution after translation to the new baseline. The uncertainty scale assumes the new trial has the index trial’s precision. The observed benefit was **6.49**.

| Forecast | Predicted benefit | Absolute error |
| --- | ---: | ---: |
| No effect | 0.00 | 6.49 |
| Same absolute benefit | 13.06 | 6.57 |
| Same relative effect | 7.97 | 1.48 |
| Half the log relative effect | 4.52 | 1.98 |
| ParticleGAN primary | 8.83 | 2.34 |
| ParticleGAN challenger | 8.57 | 2.07 |

The primary ParticleGAN did not improve on all four simple comparators. One intervention pair cannot establish a general ranking. The patient-outcome weights use the same Alzheimer’s Unified v17 formulation and ParticleGAN 0.16.2. No model was refit or tuned on these outcomes. The public trial data were available during the retrospective design. [Case-level scores](scores.csv) · [Frozen forecasts and sensitivity to placebo frequency and precision](forecasts.csv) · [Decisions at three illustrative benefit thresholds](thresholds.csv) · [Protocol](PROTOCOL.md)

## Reproduction

From the repository root, the integrated replay recreates the original ParticleGAN distributions and then runs this study. The study can also be rerun from the recorded distributions.

```sh
python research/absolute_benefit/forecast.py
python research/absolute_benefit/score.py
python research/absolute_benefit/utility.py
```
