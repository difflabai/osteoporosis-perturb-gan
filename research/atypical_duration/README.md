# Atypical femur fractures during longer bisphosphonate treatment

Among 94,542 women who started an oral bisphosphonate in Northern California, reviewers identified 107 complete atypical femur fractures (AFF) during treatment or within one year of stopping. At eight or more years of exposure there were 40 fractures in 20,460 person-years, or **195.5 per 100,000 person-years** (exact 95% CI 139.7–266.2). Forecasts trained in Southern California substantially underestimated that crude incidence. A separate audit found that an English study's released AFF definition includes upper-arm fracture codes. Those observations affect how much weight to give competing safety estimates when considering longer treatment. [Northern study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7449240/) · [Southern study, Table 1](https://doi.org/10.1002/jbmr.1719) · [English study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13110635/)

## Continuing after five years

In FLEX, women who had already taken about five years of alendronate were randomized to continue or stop for another five. Clinically recognized vertebral fractures occurred in 2.4% continuing and 5.3% stopping, about **29 fewer per 1,000 women over five years**. In a separate observational study of 29,685 women, the estimated five-year hip fracture difference for continuing through year ten was +3.8 per 1,000 (95% CI −7.4 to +15.0). The clearest measured extension benefit in these studies concerns clinical vertebral fractures. [FLEX randomized trial](https://pubmed.ncbi.nlm.nih.gov/17190893/) · [Hip fracture strategy comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC8436954/)

A Northern California observational comparison estimated 93 additional AFFs per 100,000 women at year five under a strategy of at least three years of treatment versus shorter use (95% CI 30–160). It draws from the same health system as the geographic test. In Denmark, blinded reviewers adjudicated 189 AFFs among 4,769 X-rays of fracture events. The Danish study estimated 56 people treated for five years per hip fracture prevented and 1,424 per additional AFF. That comparison concerns five years of exposure. The marginal benefit of years six to ten requires its own comparator. Combining these numbers into a single extension trade-off would also require comparable patients and time horizons. In a surgical series, only 64% of patients reported returning to baseline function within one year of an AFF. [Duration strategies](https://pmc.ncbi.nlm.nih.gov/articles/PMC7713036/) · [Danish study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11479699/) · [Functional recovery](https://pubmed.ncbi.nlm.nih.gov/23604648/)

## Geographic forecast

Eight archived fits used ParticleGAN 0.16.2 and the identical ALZ Unified v17 trainer, primary and challenger settings, seeds and update counts. The released southern table reports 128 exposed cases and rounded crude rates. We reconstructed approximate person-time, oversampled rare cases in one training arm, and undid the oversampling in forecast odds. Direct training produced zero positive final draws. Enrichment recovered the first increase but predicted approximately 25 per 100,000 at every duration above two years. The northern table uniquely determines six integer counts from its person-times, rounded rates and total. The protocol records prior access to the southern table and northern abstract. [Protocol](PROTOCOL.md) · [Source inputs](development.json) · [All forecasts and uncertainty](forecasts.csv)

| Source-only method | Deviance across six northern groups, lower is better | Predicted rate at ≥8 years, per 100,000 person-years |
| --- | ---: | ---: |
| Raw southern rates | 79.9 | 47.4 |
| Southern log-linear duration trend | 87.9 | 53.5 |
| ParticleGAN with case enrichment | 135.9 | 25.2 |
| Direct ParticleGAN with half-count smoothing | 344.2 | 6.1 |

![Observed and predicted crude incidence by duration](incidence.png)

The observed late-to-early crude rate ratio (≥8 versus <4 years) was 18.5 in the north and 6.6 in the south. Calibrating raw rates to the first four northern years raised the late forecast to 68.4. In an exploratory analysis chosen after scoring, shrinking a local duration slope toward the southern slope yielded late forecasts of 134, 258 and 291 as two, three and four local bins became available. With four bins it predicted 206 at years 8–<10 and 467 at ≥10, where the observed rates were 196 and 194. These fits do not establish an individual stopping rule. The south included incomplete fractures and classified people by total exposure. The north followed women from initiation as they entered successive duration categories. Age-adjusted late rates were much closer, about 112–113 in the two studies, despite the crude difference. [Northern methods and discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC7449240/) · [Exploratory estimates and midpoint sensitivities](sensitivity.json)

## English outcome definition and chart review

After three and five years of prescribing, respectively, the English study recorded 78 candidate events in 40,381 person-years and 55 in 21,984 over the next two years. Its public hospital AFF list includes two humeral-shaft codes, S42.3 and S42.30, among six distinct codes. Six of 11 primary-care codes also name the humerus. The femoral location codes alone cannot establish the defining fracture pattern on X-ray. Published counts do not identify which codes triggered events or how many would pass radiographic review. The separate fragility-fracture analysis estimated odds ratios of 1.02 (0.85–1.24) and 0.92 (0.75–1.13) for interrupted versus continued prescriptions. [English outcomes and methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13110635/) · [Archived code lists](https://doi.org/10.5281/zenodo.18770532) · [Original US validation of location codes](https://pmc.ncbi.nlm.nih.gov/articles/PMC4112756/)

A sensitivity calculation holds the English person-time fixed and asks how many flagged cases would yield a rate inside the two adjacent northern duration estimates. The answers are **8–17 of 78** after year three and **10–20 of 55** after year five. Using the outer limits of the adjacent marginal northern 95% intervals widens the ranges to 4–26 and 6–30. These are comparison ranges. Actual English incidence also depends on population, exposure, missed cases and eligibility.

For a random review of 20 distinct flagged records in the five-year cohort, 12 confirmed AFFs would give an exact finite-population 95% interval of 23–42 among the 55, above the point-estimate comparison range. No confirmations would put the upper limit below ten. This specifies what a small review could resolve. To estimate incidence, match event codes to femur images, search for missed eligible events and reconstruct follow-up and pre-index exclusions using the adjudicated definition. [Review calculations](sensitivity.json)

## Reproduction

From the repository root, use the environment specified by the [shared trainer](../replication_priorities/risk_readout/train.py). The source check downloads public primary articles and the versioned code archive. The eight refits verify the current release wheel and compare every stored network array, checkpoint readout and sampled output.

```bash
python -B research/atypical_duration/sources.py
python -B research/atypical_duration/score.py
python -B research/atypical_duration/sensitivity.py
python -B research/atypical_duration/verify.py
python -B research/atypical_duration/figure.py
for encoding in direct enriched; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B research/atypical_duration/fit.py "$encoding" "$variant" "$seed"
    done
  done
done
python -B research/build.py --check
```
