# How much does baseline fracture risk change predicted benefit?

Across seven trials of four drugs, using the FREEDOM placebo cohort reduced ParticleGAN’s mean absolute error for hip fractures prevented from **8.20 to 5.96 per 1,000**. Predicting zero benefit had an error of **4.50 per 1,000**. This scores forecasts against small, variable hip-fracture counts. Individual trials also measured other fractures relevant to treatment decisions.

| Source of expected hip fractures | Treatment estimate | Error in placebo risk | Error in treated risk | Error in benefit |
| --- | --- | ---: | ---: | ---: |
| Same drug | Earlier randomized risk ratio | 12.82 | 7.13 | 9.15 |
| Same drug | ParticleGAN | 12.82 | 9.12 | 8.20 |
| Median of other programs | ParticleGAN | 12.65 | 8.48 | 8.82 |
| FREEDOM | ParticleGAN | 9.57 | 7.65 | 5.96 |
| Same drug | Zero benefit | 12.82 | 11.33 | 4.50 |

All errors are hip fractures per 1,000 participants over each trial’s horizon. Each drug gets equal weight. FREEDOM recorded 43 hip fractures among 3,906 placebo participants in three years. Projecting a crude risk to a different horizon assumes constant hazard and omits competing mortality. Follow-up also varied within trials. [FREEDOM registry results](https://clinicaltrials.gov/study/NCT00089791?tab=results) · [Protocol and horizons](PROTOCOL.md)

**The same zoledronate model missed in opposite directions.** In women with osteopenia, the earlier same-drug trial projected 45.1 placebo hip fractures per 1,000 over six years. The observed count was 12 per 1,000. ParticleGAN forecast 19.2 prevented, compared with 4 observed. After hip-fracture repair, the two-year projection was 15.3 placebo hip fractures per 1,000, compared with 31.1 observed over a median of 1.9 years. Switching to FREEDOM lowered the post-repair projection further, to 7.4. A new study needs risk estimates from patients with a similar fracture history and follow-up. [Osteopenia trial](https://doi.org/10.1056/NEJMoa1808082) · [Post-repair trial](https://doi.org/10.1056/NEJMoa074941)

For the post-repair treatment decision, HORIZON RFT also measured **any new clinical fracture**. At 24 months the estimated risks were 8.6% with zoledronic acid and 13.9% with placebo, a difference of 53 per 1,000. The hip-specific hazard ratio was 0.70 (95% CI 0.41 to 1.19). The trial design targeted 211 first clinical fractures across fracture sites. [Trial design](https://pubmed.ncbi.nlm.nih.gov/15200749/) · [Randomized results](https://doi.org/10.1056/NEJMoa074941)

## Reproduce the comparison

This retrospective test pairs the frozen ALZ Unified-v17 ParticleGAN efficacy estimates with historical comparison arms. All trial outcomes were public at design time. Forecasts were saved using source data only, before the scoring step. Neither neural variant met the predeclared requirement to outperform all three simple benchmarks on both treated outcome and benefit across the full panel and each drug omission. [Protocol](PROTOCOL.md) · [Model provenance](../manifest.json) · [Benchmark comparisons](advancement.csv)

From the repository root, verify the saved forecasts and scores with Python’s standard library.

```sh
python3 research/replication_priorities/background_risk/forecast.py
python3 research/replication_priorities/background_risk/score.py
```

[Historical comparison arms](historical.csv) · [Forecasts](forecasts.csv) · [Observed trial arms and sources](observed.csv) · [Trial-level errors](trial_errors.csv) · [Errors averaged by drug](scores.csv)
