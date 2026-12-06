# How much does zoledronic acid reduce the burden of fracture?

After hip-fracture repair, 92 of 1,065 patients assigned zoledronic acid and 139 of 1,062 assigned placebo had another clinical fracture during follow-up. The two-year time-to-event estimates were 8.6% and 13.9%. Preventing further fracture has stronger support here than any claim of recovering lost mobility.

The three-year HORIZON Pivotal Fracture Trial (PFT) compared 5 mg intravenous zoledronic acid once a year with placebo in postmenopausal women with osteoporosis. Any clinical fracture occurred in 308/3,875 versus 456/3,861 and hip fracture in 52 versus 88. These efficacy counts differ from the numbers originally randomized, 3,889 and 3,876. The sensitivity analysis includes those 29 additional participants. Serious atrial fibrillation occurred in 50 versus 20 participants. A separate analysis of the same trial found 5.9 versus 9.9 mean days of fracture-related limited activity over three years, a mean difference of −4.0 days (95% CI −5.7 to −2.3). It measured activity directly. [PFT](https://www.nejm.org/doi/10.1056/NEJMoa067312) · [Monograph, Tables 16–17](https://pdf.hres.ca/dpd_pm/00040305.PDF#page=37) · [Activity study, Table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC5104553/)

HORIZON RFT enrolled men and women after low-trauma hip-fracture repair. The first annual infusion was within 90 days of repair, with calcium and vitamin D in both arms. Median follow-up was 1.9 years. The hazard ratio for any clinical fracture was 0.65 (95% CI 0.50–0.84), and for another hip fracture 0.70 (0.41–1.19). There were 101/1,054 versus 141/1,057 deaths in the safety analysis. Our three categories rank a hip fracture below another clinical fracture and then no recorded fracture. Follow-up ends at different times and death precludes later observation. These data cannot measure a person's ability to walk after repair. [RFT, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2324066/#T2)

Reid and colleagues randomized 2,000 women aged 65 years or older with osteopenia. They received four infusions of 5 mg zoledronate or placebo at 18-month intervals. At six years, 163/1,000 and 214/1,000 had a symptomatic fracture, including 8 and 12 with hip fractures. We used counts of women, with hip fracture as a subset of symptomatic fracture. The trial’s primary fragility-fracture endpoint included radiographic vertebral fractures and had different counts. The symptomatic-fracture hazard ratio was 0.73 (0.60–0.90). Dosing schedule, risk profile and observation time differ from both HORIZON trials. [Reid et al., Table 2](https://doi.org/10.1056/NEJMoa1808082)

## What can the two groups tell us about personal benefit?

Each participant experiences only one assigned treatment. For each trial we considered every pairing of potential outcomes that reproduces its two observed distributions. The first range below gives the smallest and largest fraction who could have a strictly better category if assigned active treatment. That can include avoiding deterioration. The range for worse outcomes is optimized separately. The final column answers a different, observable comparison between two independently drawn people, one from each arm. Ties count as neither better nor worse. [Method](https://doi.org/10.3102/1076998618776435) · [Arm counts and thresholds](clinical.csv)

| Comparison | Better category | Sampling envelope for better | Worse category | Better than a separate control patient |
|---|---:|---:|---:|---:|
| HORIZON PFT | 3.9–11.8% | 1.4–13.2% | 0.0–7.9% | 11.0% |
| HORIZON RFT | 4.5–13.1% | 0.0–15.9% | 0.0–8.6% | 12.2% |
| Reid 2018 | 5.1–21.4% | 0.0–24.8% | 0.0–16.3% | 18.1% |

The ranges for better and worse plug in the observed frequencies. Sampling uncertainty is additional. The 95% envelope projects simultaneous exact binomial intervals across both arms and all cumulative thresholds in a trial. It treats participants as independent within arms. Applying the causal interpretation requires comparable randomized populations and comparable outcome ascertainment. Selection into a rated subset can undermine that interpretation. Each range concerns one endpoint, and different pairings can attain different extremes. After hip-fracture repair the observed distributions allow 4.5–13.1% to have a better fracture category with treatment, and 0–8.6% to have a worse category. Moving up two ranks would mean avoiding a hip fracture and having no recorded clinical fracture at all. Its range is 0–3.1%. This describes the observed follow-up process. A fixed-time analysis of fractures before death would require event times and a competing-risk estimand. [All endpoints](bounds.csv)

## Can the first trial forecast the distribution in the next?

Eight new fits use ParticleGAN 0.16.2 and the ALZ Unified v17 formulation. Each source arm has two transport settings and two seeds, with 3,000 updates and 4,096 draws per fit. Each training row represents one recorded person’s category. Both arms use the same rank scale and latent draw seeds. Equal spacing of category labels is a modeling choice. We retained the soft and nearest-rank forecasts, distinct trained weights, optimizer settings, source hashes and learning curves. [Formulation](../patient_outcomes/formulation.json) · [Fit receipts](fits) · [Forecasts before scoring](forecasts.csv)

| Validation | Forecast | Ranked probability score | Log loss |
|---|---|---:|---:|
| HORIZON RFT | ParticleGAN | 0.06104 | 0.40449 |
| HORIZON RFT | Earlier trial, separate arms | 0.06106 | 0.40302 |
| HORIZON RFT | Earlier trial, arms pooled | 0.06132 | 0.40550 |
| Reid 2018 | ParticleGAN | 0.08396 | 0.55475 |
| Reid 2018 | Earlier trial, separate arms | 0.08517 | 0.57188 |
| Reid 2018 | Earlier trial, arms pooled | 0.08548 | 0.57383 |

Smaller scores mean more accurate arm distributions. The rule required both scores to improve against both baselines, with all paired 95% intervals excluding zero. The primary validation missed this rule. The intervals condition on the fitted forecasts and on the validation cohort. The trials and their outcomes were public before selection. At the primary HORIZON RFT validation the model had slightly worse log loss than the source-arm frequencies. In the six-year osteopenia trial it beat both frequency forecasts on both measures, including their paired intervals. We then added an exploratory reference that scales the earlier study’s cumulative fracture hazards to the planned follow-up. At six years it beat the model on both ranked score (0.08152 versus 0.08396) and log loss (0.53667 versus 0.55475). At two nominal years the duration rule did worse than the model in HORIZON RFT. Trial duration explained enough of the six-year change to remove the model’s advantage over that simple reference. [Duration amendment](DURATION.md) · [Paired duration comparisons](duration_scores.csv) [Prespecified rules](PROTOCOL.md) · [All forecasts scored](scores.csv) · [Paired comparisons](comparisons.csv)

From the same two generated sets of ranks, the fraction with better outcomes under active treatment was 11.4% with shared draw indices, 4.3% with ranks aligned, 12.2% with ranks reversed. All three pairings have identical arm frequencies and identical external validation scores. A shared random seed adds no observations about an individual patient. The forecasted endpoints of the possible benefit range can be checked against the validation arm distributions. [Alternative pairings](couplings.csv) · [Bound endpoint errors](forecast_bounds.csv)

To reproduce the tables, install the [treatment research requirements](../patient_outcomes/requirements.txt) and run the following from the repository root.

```sh
python research/ordinal_benefit/forecast.py
python research/ordinal_benefit/analyze.py
python research/ordinal_benefit/duration.py freeze
python research/ordinal_benefit/duration.py score
python research/ordinal_benefit/test_ordinal.py
python research/verify_formulation.py --check-pypi
```
