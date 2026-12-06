# Did inviting older women to fracture-risk screening prevent hip fractures?

ROSE randomized women aged 65–80 in southern Denmark before mailing questionnaires to both arms. Among all 17,072 women assigned to screening and 17,157 assigned to usual care, 534 and 532 had a hip fracture by five years, respectively. That is 31.28 versus 31.01 per 1,000, or 0.27 more per 1,000 with the screening offer. The age- and comorbidity-adjusted subhazard ratio was 1.002 (95% CI 0.889–1.130). This comparison yields no positive estimate of hip fractures prevented per invitation. At ten years the incidence rate ratio for major osteoporotic fractures was 1.01 (95% CI 0.95–1.06). [Five-year Tables 3 and 4](https://doi.org/10.1007/s00198-017-4326-3) · [Ten-year follow-up](https://pmc.ncbi.nlm.nih.gov/articles/PMC11024575/)

Only 9,279 women in the screening arm had enough questionnaire data for a FRAX score. Those with a ten-year major osteoporotic fracture probability of at least 15% could be offered DXA, and 5,009 underwent scanning. Women with osteoporosis were advised to discuss treatment with their GP. Usual-care GPs could also order DXA and prescribe treatment. Among scanned women, 27.2% started osteoporosis medication in year one versus 1.0% of high-risk controls. Those groups were selected after randomization. Their hip fracture counts (94/5,009 versus 184/7,026) cannot identify what scanning or starting a drug would do for every woman offered the program. [ROSE follow-up and medication initiation](https://pmc.ncbi.nlm.nih.gov/articles/PMC11024575/)

The UK SCOOP trial enrolled women who agreed to participate. At one year, 15% of the screening arm and 4% of controls used osteoporosis medication. Hip fractures declined (hazard ratio 0.72, 95% CI 0.59–0.89), while the primary osteoporosis-related fracture endpoint was inconclusive (0.94, 0.85–1.03). Investigators found no detectable differences in anxiety or quality of life. These trials leave open whether improving scan attendance, prescribing or adherence would improve outcomes in the Danish invitation population. [SCOOP randomized trial](https://pubmed.ncbi.nlm.nih.gov/29254858/)

## How well did the forecasts transfer?

SCOOP and SALT provided two source effects. Hip fracture was a secondary endpoint in the external ROSE trial. SALT reported its results after the five-year ROSE report, so this is a geographic holdout with public outcomes, not a historical simulation of what was knowable when ROSE began. The prespecified zero-effect baseline was closest. With two source trials, the forecasts cannot identify a superior invitation threshold or which women would benefit from medication.

| Forecast method | Benefit forecast per 1,000 | Absolute error per 1,000 |
| --- | ---: | ---: |
| No effect | 0.00 | 0.27 |
| Study mean | 5.46 | 5.73 |
| Study median | 5.46 | 5.73 |
| Fixed effects | 5.38 | 5.65 |
| Random effects | 5.42 | 5.69 |
| ParticleGAN primary | 2.44 | 2.71 |
| ParticleGAN challenger | 2.41 | 2.68 |

Positive values indicate a more favorable outcome with the intervention. [Source trials](source_trials.csv) · [Frozen forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/d6da9c30543851525abf7ab56b8c718c22e990ca) · [All forecast errors](comparison.csv) · [External denominators](external_trial.csv)

## Reproduce the comparison

The experiment used one observation per source trial. It used the same ALZ `unified_v17` formulation and released ParticleGAN 0.16.2 for both transport settings, with seeds 22 and 251 and 3,000 updates per fit. The forecast is the average of the two seed medians, each based on 512 draws. The protocol and then the numerical forecasts were committed before external scoring. All source and target trial reports were already public when this retrospective exercise was designed. Repeated draws and seeds add no independent trials. [Protocol](PROTOCOL.md) · [Shared formulation](../patient_outcomes/formulation.json) · [Fitted weights and training curves](fits/)

From the repository root, install `research/patient_outcomes/requirements.txt`, then run the commands below to reconstruct the training table, reload all four checkpoints and score the external comparison. To retrain, first run `forecast.py prepare`, then `forecast.py fit VARIANT SEED` in the same directory for each variant and seed listed above.

```sh
python research/prevention_offers/forecast.py freeze
python research/prevention_offers/score.py
```
