# How well does preventing clinical fractures predict a second hip fracture?

After hip-fracture repair, annual zoledronic acid reduced the estimated two-year risk of any new clinical fracture from 13.9% to 8.6%. The hip-specific hazard ratio was 0.70 (95% CI 0.41 to 1.19). This trial supports secondary fracture prevention and leaves the size of protection against another hip fracture uncertain.

The HORIZON Pivotal Fracture Trial followed postmenopausal women with osteoporosis for three years. Once-yearly 5 mg intravenous zoledronic acid reduced both any clinical fracture (hazard ratio 0.67, 95% CI 0.58 to 0.77) and hip fracture (0.59, 0.42 to 0.83). Serious atrial fibrillation was reported in 50 treated and 20 placebo participants. For the model’s denominators, the paper’s Table 2 footnote reverses the assignments. Its Table 1, the numbers at risk in Figure 2, and the Canadian monograph all identify 3,875 treated and 3,861 placebo participants. Monograph Tables 16–17 independently confirm both sets of fracture counts. [Pivotal trial](https://doi.org/10.1056/NEJMoa067312) · [Regulatory monograph, Tables 16–17](https://pdf.hres.ca/dpd_pm/00040305.PDF#page=37)

The Recurrent Fracture Trial enrolled men and women after low-trauma hip-fracture repair. The first infusion was within 90 days of repair and both arms received calcium and vitamin D. Median follow-up was 1.9 years. The hazard ratio for any new clinical fracture was 0.65 (95% CI 0.50 to 0.84). The two-year Kaplan–Meier hip-fracture estimates were 2.0% on zoledronic acid and 3.5% on placebo. The safety analysis recorded 101/1,054 versus 141/1,057 deaths (HR 0.72, 95% CI 0.56 to 0.93). These survival analyses account for time under observation. The counts below are crude proportions during available follow-up. [Recurrent Fracture Trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2324066/#T2)

## What the trials measured

Each row counts people with at least one event. Differences are active minus comparator per 100 participants, with pointwise Newcombe 95% confidence intervals. The within-affected fraction describes each observed group. Randomization does not preserve comparability after selecting people who experienced an event.

| Trial | Outcome | Active | Comparator | Difference per 100 (95% CI) |
|---|---|---:|---:|---:|
| HORIZON PFT | Any clinical fracture | 308/3,875 | 456/3,861 | −3.86 (−5.19 to −2.54) |
| HORIZON PFT | Hip fracture | 52/3,875 | 88/3,861 | −0.94 (−1.55 to −0.34) |
| HORIZON PFT | Hip fracture among those with any clinical fracture | 52/308 | 88/456 | −2.42 (−7.82 to +3.27) |
| HORIZON RFT | Any clinical fracture | 92/1,065 | 139/1,062 | −4.45 (−7.11 to −1.81) |
| HORIZON RFT | Hip fracture | 23/1,065 | 33/1,062 | −0.95 (−2.37 to +0.43) |
| HORIZON RFT | Hip fracture among those with any clinical fracture | 23/92 | 33/139 | +1.26 (−9.66 to +12.85) |

## External prediction

The direct model learns hip fracture among all source participants. The conditional model learns its frequency among those with any clinical fracture. In the external update every conditional method receives the broader event count and population size in both target arms. It multiplies each broader-event rate by its source estimate of the fraction with the specific outcome. The target’s specific events are withheld until scoring. The trial results were public at selection. This is a retrospective test. [Frozen rules](PROTOCOL.md) · [Source counts](source.csv) · [Model draws by arm and seed](draws.csv)

| Method | Source-only difference per 100 | Updated difference per 100 | Updated absolute error per 100 | Updated log loss among affected |
|---|---:|---:|---:|---:|
| Conditional ParticleGAN, primary | −1.08 | −1.22 | 0.27 | 0.5703 |
| Conditional ParticleGAN, alternative | −1.00 | −1.13 | 0.18 | 0.5712 |
| Direct ParticleGAN, primary | +0.00 | — | — | — |
| Direct ParticleGAN, alternative | +0.00 | — | — | — |
| Smoothed arm fractions | −0.94 | −1.07 | 0.12 | 0.5683 |
| Observed arm fractions | −0.94 | −1.07 | 0.12 | 0.5687 |
| Pooled fraction | −0.71 | −0.82 | 0.13 | 0.5665 |
| Learned shrinkage | −0.71 | −0.82 | 0.13 | 0.5665 |

The primary model missed the prespecified criteria for preferring it over both benchmarks. With the broader event count available, its absolute error in the treatment difference was 0.27 per 100, compared with 0.12 for smoothed arm fractions and 0.13 for learned shrinkage. Its own source-only conditional error was 0.13 per 100. Leave-one-person-out prediction in the source selected a pooled weight of 1. [Arm-level predictions and both losses](scores.csv) · [Source cross-validation](pooling.csv)

The direct model generated zero hip fractures in both arms across both seeds. Restricting training to participants with a fracture restored hip-fracture draws. In the source, 52/308 treated people with a clinical fracture had a hip fracture. After a recent hip fracture, the corresponding fraction was 23/92. Directly observed recurrent-fracture trial results remain the basis for estimating secondary prevention.

Between the two trials, the crude treatment difference for the specific outcome changed by −0.01 per 100. A symmetric arithmetic decomposition assigns −0.13 to changes in broader-event frequency and +0.12 to changes in the fraction with the specific outcome. The components describe the observed counts and can offset each other. [Arm-specific decomposition](decomposition.csv) · [Paired loss comparisons and 95% intervals](comparisons.csv)

## Reproduce

Use the [shared study environment](../clinical_response_replication/README.md). All 16 fits use ParticleGAN 0.16.2 and the [ALZ Unified v17 formulation](../patient_outcomes/formulation.json), with two seeds per arm, method and transport setting, 3,000 updates per fit and 4,096 draws. Each training row stores observed participant counts. Generated draws add no participants.

```sh
python research/verify_formulation.py --check-pypi
python research/severe_outcomes/train.py prepare
python research/severe_outcomes/analyze.py freeze
python research/severe_outcomes/analyze.py update
python research/severe_outcomes/analyze.py score
```

Refit one model with `python research/severe_outcomes/train.py fit conditional active primary 22`. The [archived fits](fits) include receipts and learning curves.
