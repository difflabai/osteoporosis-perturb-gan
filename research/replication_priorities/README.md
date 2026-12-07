# Which fracture outcomes should guide review after a hip fracture?

[Can baseline mobility select who benefits from extra rehabilitation after hip fracture?](rehabilitation_offers/README.md)

[Can early mobility identify who still needs assistance after hip-fracture surgery?](functional_checkpoint/README.md)

[How much did a second zoledronate infusion add in early postmenopause?](shorter_course/README.md)

[How many hip-fracture-free days did yearly zoledronic acid add?](time_before_event/README.md) [Uncertainty and timing of the gain](time_before_event/README.md#how-much-gain-is-supported)

[Did extra knee-strength training restore independence with tolerable movement pain?](paired_rehabilitation/README.md)

[How many women avoided both a clinical fracture and a major cardiovascular event?](joint_outcomes/README.md)

[Can a small safety sample resolve cardiovascular risk with romosozumab?](local_outcomes/README.md)

[Which fracture treatment effects carried into another trial?](treatment_forecasts/README.md)

[How do fracture prevention and cardiovascular risk compare in the first year of romosozumab?](cardiovascular_events/README.md)

[Does extra leg-strength training help hip-fracture patients regain basic mobility?](postoperative_strength/README.md)

[Does fracture location change the chance of early pain relief after vertebroplasty?](vertebral_pain/README.md)

[Does fracture case management improve medication adherence?](treatment_adherence/README.md)

[Does a fracture liaison case manager get more people onto treatment?](fracture_liaison/README.md)

[How many extra fracture reviews does adding gait require?](participant_decisions/README.md#what-changed-in-an-independent-swedish-cohort)

[Does gait speed add to age and bone density when prioritising fracture review?](participant_decisions/README.md)

[How well do fracture forecasts transfer between bisphosphonate extensions?](marker_replication/README.md)

[Who had fewer fractures after continuing alendronate beyond five years?](pretreatment/README.md)

[Does concern about healing justify delaying zoledronic acid after hip-fracture repair?](regimen_decisions/README.md)

[Can a post-hip-fracture trial predict clinical fractures in other men with osteoporosis?](clinical_events/README.md)

[Can a rare-fracture forecast from women transfer to men?](external_populations/README.md)

[Predicting one-year vertebral fractures from the HORIZON treatment arms](arm_sharing/README.md)

[How many days of activity did bisphosphonates preserve?](daily_function/README.md)

[How zoledronic acid fracture risk changed between years one and two](early_visits/README.md)

[What the ICU pilot and revised BONE ZONE design can tell us](setting_evidence/README.md)

[Prospective BONE ZONE forecast for vertebral fractures after intensive care](prospective/README.md)

[Forecasts of hip fractures in osteopenia and after hip repair](background_risk/README.md)

[One-year raloxifene benefit for painful vertebral fractures](care_setting/README.md) · [Source-only calibration and later trial results](risk_readout/README.md)

The model’s two-place shortlist captured risedronate, the only program with a favorable hip-specific interval in a separate trial in this panel. A simple Gaussian model did equally well. A narrow focus on repeat hip fracture also misses an important result for zoledronic acid after surgical repair.

## What the randomized trials measured

TOPAZ tested a single home infusion of zoledronate against placebo in older people with Parkinson’s disease or atypical parkinsonism. At the 2026 ASBMR meeting, investigators reported 2,719 randomized participants and median follow-up of 2.3 years. The hazard ratio for any clinical fracture was 1.00. The secondary hip-fracture hazard ratio was 0.80, with an 84% posterior probability of a reduction. The conference abstract gives no arm-specific hip counts or credible interval. The registry still showed no posted results when screened, but the public presentation already disclosed the outcome. This evidence is retrospective and uses a hazard ratio, which cannot directly score the archived hip-fracture risk ratio. [ASBMR abstract 1151, pp. 55–56](https://doi.org/10.1093/jbmr/zjag152) · [TOPAZ registry](https://clinicaltrials.gov/study/NCT03924414)

In HORIZON RFT, participants started yearly zoledronic acid or placebo within 90 days of low-trauma hip-fracture repair. Both groups received calcium and vitamin D. At 24 months, estimated risks of any new clinical fracture were 8.6% and 13.9%, or about five fewer per 100 assigned zoledronic acid. The hip-specific hazard ratio was 0.70 (95% CI 0.41 to 1.19). Fever and musculoskeletal symptoms were more frequent after active infusion. A secondary analysis of the same trial found delayed healing in 3.2% versus 2.7% (odds ratio 1.17, 0.72 to 1.90). The interval allows both less and more delayed healing. Infusion timing within the 90-day window was observational. [HORIZON RFT](https://doi.org/10.1056/NEJMoa074941) · [Adjudicated healing analysis](https://doi.org/10.1007/s00198-010-1473-1)

In the three-year HIP trial, women aged 70–79 recruited for osteoporosis had hip-fracture risks of 1.9% with risedronate and 3.2% with placebo. In women aged 80 or older recruited mainly for nonskeletal risks, the estimates were 4.2% and 5.1% and the difference was uncertain. Eligibility changed with age. For post-repair studies, retain all clinical fractures and ability to walk independently alongside the hip-specific outcome, and measure healing complications by treatment group. [HIP trial](https://doi.org/10.1056/NEJM200102013440503)

## Does age alone identify who benefits from risedronate?

Using each cohort’s observed placebo risk, the model projected 14 and 22 hip fractures prevented per 1,000 over three years. HIP observed 13 and 9. An overlapping subgroup selected for low bone density and a prior vertebral fracture had 36 fewer hip fractures per 1,000. [Patient selection and fracture estimates](subgroups/README.md)

In a Canadian propensity-matched cohort, assuming equal effects for weekly risedronate and alendronate beat the primary model’s hip-fracture projection in both groups of women. The model was closer for Ontario men. [External comparison of the two oral drugs](external/README.md)

## What fits in two review slots

The table counts programs with at least one separate trial whose lower 95% benefit limit cleared zero. Each drug counts once. Each column selects two of four drugs using only the anchor data. Expected counts average ties uniformly. A program with several trials has more opportunities to qualify. [Trial-by-trial counts and all-trials criterion](programs.csv)

| Ranking rule | By forecast effect | By forecast confirmation probability |
| --- | ---: | ---: |
| Same drug’s anchor trial | 0 of 1 | 0 of 1 |
| Zero effect | 0.5 of 1 | 0.5 of 1 |
| Gaussian prior | 1 of 1 | 1 of 1 |
| Empirical prior | 1 of 1 | 1 of 1 |
| ParticleGAN primary | 1 of 1 | 1 of 1 |
| ParticleGAN challenger | 1 of 1 | 1 of 1 |

The model ranked zoledronate then risedronate by confirmation probability and reversed them by effect size. The same-drug probability ranking selected zoledronate and alendronate, missing risedronate. One of two risedronate confirmation trials cleared zero. No drug passed the stricter two-trial hip-specific test after adjustment. Precise individual trial judgments depend on sample size, follow-up and how hip fractures were counted.

## How to reproduce the comparison

The four-program panel was selected retrospectively. The source fits learned from anchor trials for three other drugs and updated the estimate with the target drug’s own anchor. The confirmation trials had distinct participants, and some sister trials ran concurrently. Their outcomes were public by the time this shortlist audit was designed. Here the probability is the chance of a follow-up trial clearing a specified lower confidence bound given a planned standard error. We set that standard error equal to the anchor’s for the table. The effect-ranking scale is negative log hip-fracture risk ratio. The audit uses confidence limits derived from crude arm counts for this endpoint. These can differ from published survival estimates that account for follow-up. [Frozen forecasts and fit instructions](https://github.com/difflabai/osteoporosis-perturb-gan/tree/44e6eacaf4e7dfc086a656d30443b8d6628d51de/research/trial_replication) · [Trial sources and statistical methods](https://github.com/difflabai/osteoporosis-perturb-gan/tree/44e6eacaf4e7dfc086a656d30443b8d6628d51de/research/replicated_benefit)

For the primary margin, results include budgets of one through four programs. At two slots we also vary the benefit margin, allow half or twice the anchor standard error and include additional trial evidence when available. The code enumerates ties to ten decimal places. The stricter two-trial result in the program file includes the anchor and applies a Holm adjustment across drugs. [All budgets and sensitivity results](coverage.csv) · [Individual scores and ranks](rankings.csv)

The 16 source fits used ParticleGAN 0.16.2 with the shared ALZ Unified v17 formulation, two seeds and two transport settings. Run the following from the repository root with Python 3. The audit checks the archived input hashes and reproduces all three tables offline. The manifest identifies the exact source commit and file for each input. [Source manifest](manifest.json) · [Shared formulation](inputs/formulation.json) · [Released wheel](https://pypi.org/project/particlegan/0.16.2/)

```sh
python3 research/replication_priorities/audit.py --check
```
