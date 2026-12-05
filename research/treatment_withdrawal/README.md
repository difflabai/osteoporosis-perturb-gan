# What is gained by extending bisphosphonate treatment?

The randomized extensions of alendronate and zoledronic acid answered different patient questions. In FLEX, continuing alendronate after about five years reduced clinically recognized vertebral fractures. In HORIZON, continuing zoledronic acid after three years reduced new vertebral fractures detected on scheduled images. Differences in clinical or hip fractures were uncertain in HORIZON. The observed benefits depended on the drug, the prior duration and how a fracture was detected. [FLEX](https://jamanetwork.com/journals/jama/fullarticle/204789) · [HORIZON extension](https://doi.org/10.1002/jbmr.1494)

## Did the initiation model predict the randomized withdrawal results?

| Extension | Continued treatment | Withdrew treatment | Observed imaging fractures averted per 1,000 | ParticleGAN forecast per 1,000 |
| --- | ---: | ---: | ---: | ---: |
| FLEX, five further years | 9.8% | 11.3% | 15.0 | 51.7 |
| HORIZON, three further years | 14/469 | 30/486 | 31.9 | 28.2 |

Fit data exclude the FIT and HORIZON-PFT studies that supplied participants for the extensions. The model was trained on vertebral fracture effects grouped by class across initiation trials, where fracture ascertainment varied. The scored extension outcome uses radiographs in both trials. FLEX reports 60 and 46 morphometric events among women with follow-up radiographs. The published percentages above use the evaluable group. Its randomized groups contained 662 and 437 people. In HORIZON, 616 and 617 women were randomized, while 469 and 486 had evaluable paired radiographs. [FLEX, fracture table](https://jamanetwork.com/journals/jama/fullarticle/204789) · [HORIZON, Figure 4A](https://pmc-oa-opendata.s3.amazonaws.com/PMC3427916.1/jbmr0027-0243-f4.jpg)

The primary model overestimated the FLEX absolute benefit by 36.7 per 1,000. The pooled initiation median estimated 41.7 per 1,000 there. Across the two cohorts, both models, the pooled median and the shrunken class median all had mean absolute error 0.292 in log risk ratio. Every constant forecast between the two observed log ratios has that same error. These two cohorts cannot choose among those methods. The absolute forecasts also require an externally supplied withdrawal risk. [Frozen forecasts](locked.json) · [Individual errors and absolute effects](scored.csv)

## Decisions that the fracture outcomes support

- **After alendronate.** Clinically recognized vertebral fractures occurred in 16/662 (2.4%) continuing and 23/437 (5.3%) stopping, adjusted RR 0.45 (95% CI 0.24–0.85). Hip fractures occurred in 3.0% of each group. A post hoc FLEX analysis found lower nonvertebral fracture risk with continuation among women without an existing vertebral fracture whose femoral-neck T-score at the extension baseline was at most −2.5 (RR 0.50, 95% CI 0.26–0.96). The interaction across T-score strata was exploratory (p=0.019). Risk at reassessment matters. A personal treatment threshold would require independent validation. [FLEX](https://jamanetwork.com/journals/jama/fullarticle/204789) · [Baseline-risk subgroup analysis](https://pubmed.ncbi.nlm.nih.gov/20200926/)
- **After zoledronic acid.** The adjusted odds ratio for imaging-detected vertebral fractures with continued therapy was 0.51 (95% CI 0.26–0.95). For clinical vertebral fractures the HR was 1.81 (0.53–6.20), and for hip fractures it was 0.90 (0.33–2.49). Extending treatment also increased transient post-infusion creatinine rises above 0.5 mg/dL, 18/612 versus 4/615 with renal measurements (Table 3). Clinical fracture outcomes and renal tolerability deserve separate consideration. [HORIZON extension, safety and fracture results](https://doi.org/10.1002/jbmr.1494)
- **After denosumab.** The bisphosphonate estimates do not establish the effect of interrupting denosumab. Among 1,001 participants who stopped denosumab in a post hoc FREEDOM analysis and had the required follow-up, 56 had a vertebral fracture and 34 of those had multiple vertebral fractures. Discontinuation itself was not randomized. In DAPS, 115 women switched to alendronate after one year of denosumab. Most maintained or gained BMD, while 15.9% lost lumbar-spine BMD and 7.6% lost total-hip BMD by the study definition. This sequence has BMD evidence. Its fracture benefit relative to other transition strategies is unresolved by these data. [FREEDOM discontinuation analysis](https://doi.org/10.1002/jbmr.3337) · [DAPS transition](https://academic.oup.com/jcem/article/105/3/e255/5607536)

## Reproduce the withdrawal analysis

After removing overlapping parent trials, four new checkpoints reproduce the independent development-only forecasts. Both settings and seeds use ParticleGAN 0.16.2 with the byte-identical ALZ Unified v17 formulation. The prediction stage runs without access to withdrawal outcomes. A separate scorer reads the observed arm summaries. The panel was chosen retrospectively. [Design and exclusions](PROTOCOL.md) · [Measured arm values and study sources](withdrawal.csv) · [Configuration](../patient_outcomes/formulation.json) · [Pinned environment](../patient_outcomes/requirements.txt)

From the repository root, run the following commands in the pinned environment.

```sh
python -B research/treatment_withdrawal/models.py
python -B research/treatment_withdrawal/compare.py freeze
python -B research/treatment_withdrawal/compare.py score
git diff --exit-code -- research/patient_outcomes research/treatment_withdrawal
```

Use `models.py --refit` to retrain the four saved checkpoints from initialization.
