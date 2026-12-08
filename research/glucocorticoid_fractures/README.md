# Fracture prevention during long-term systemic glucocorticoid treatment

For people with established osteoporosis taking systemic glucocorticoids, the clearest measured advantage of daily teriparatide over oral alendronate was fewer new spine fractures on X-ray. Among participants with readable films, the 18-month difference was **5.5 fewer people with a new vertebral fracture per 100 treated** (95% interval 1.7 to 10.2 fewer). Fractures elsewhere occurred in 12 of 214 people on teriparatide and 8 of 214 on alendronate. Elevated predose calcium was more common on teriparatide. The randomized comparison supplies these estimates. The model brought no demonstrated improvement over the simpler forecasts. [18-month trial, Table 2](https://doi.org/10.1056/NEJMoa071408) · [Fracture differences and intervals](fractures.csv)

## What the model predicted

We trained 16 ParticleGAN fits on the two arms of VERO, a 24-month trial of teriparatide versus risedronate in postmenopausal women with severe osteoporosis. The input was the number of people in each of three fracture categories for each arm and site. There were no linked individual records. The model can forecast group risks. These counts cannot tell us which individual would benefit more from one drug. The target trial enrolled women and men on long-term systemic steroids, used alendronate as the comparator, and had a lower observed spine fracture risk. [VERO registered outcomes](https://clinicaltrials.gov/study/NCT01709110?tab=results) · [Source category distributions](source_mass.csv)

Before extracting the target counts, we committed both arms' forecasts at 18, 24 and 36 months. The primary analysis converted the source risks to the target duration assuming constant hazards. The general direction of the spine result was already public and known. Absolute errors below are percentage points. Positive benefits mean fewer people with fractures on teriparatide. [Frozen forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/cc981011dc9ec85d475977d8127e9a00c4437dfa) · [Protocol](PROTOCOL.md)

| 18-month comparison | ParticleGAN | Direct source rates, duration-adjusted | Observed on teriparatide vs alendronate | Observed benefit per 100 (95% interval) |
| --- | ---: | ---: | --- | ---: |
| New vertebral fracture on X-ray | +5.03 | +5.05 | 1/171 vs 10/165 | +5.48 (+1.67 to +10.24) |
| New nonvertebral fracture | +1.75 | +1.91 | 12/214 vs 8/214 | −1.87 (−6.21 to +2.33) |

For spine fractures, ParticleGAN predicted absolute risks of 4.30% and 9.33%. The trial measured 0.58% and 6.06%. Overestimation in both arms made the predicted difference look accurate. For fractures elsewhere, a forecast of zero added benefit was closer than either source-based forecast. Across all four arm risks the mean absolute error was 2.65 points for ParticleGAN and 2.59 for direct source rates. The model missed the prespecified requirement to improve on all three simple rules at both sites. The archived results include both training settings, three checkpoints and an alternative using the original 24-month risks. [Decision scores](decision.csv) · [All errors and duration sensitivities](forecast_errors.csv)

![Observed and forecast differences in vertebral and other fractures at 18 and 36 months.](fracture_forecasts.png)

## Who and what the trial measured

Saag and colleagues studied people with osteoporosis taking at least 5 mg/day of prednisone-equivalent for at least three months. Of 429 randomized, 428 received treatment. Each arm had 214 people. They received teriparatide 20 µg by daily injection or alendronate 10 mg by mouth daily, with matching placebos, plus calcium and vitamin D. Lumbar spine bone density was the primary outcome. Fractures were secondary. This comparison concerns long-term systemic exposure. It does not directly answer a question about short steroid courses or inhaled treatment for COPD. [Randomized trial](https://doi.org/10.1056/NEJMoa071408)

At 18 months, one teriparatide recipient and six alendronate recipients had moderate or severe new spine deformities. Symptomatic, radiographically confirmed vertebral fractures occurred in zero versus three. Paired films were unavailable for 43 teriparatide recipients and 49 alendronate recipients. Nine additional unobserved teriparatide cases would tie the documented totals if no missing alendronate recipient had a fracture. Under all possible missing outcomes, the full-group difference ranges from 15.9 more to 27.1 fewer per 100. The trial also recorded one alendronate hip fracture only as an adverse event. If it added a distinct person to the fracture endpoint, the difference outside the spine would become 1.40 more per 100 on teriparatide. [Trial definitions and footnotes](https://doi.org/10.1056/NEJMoa071408) · [Missing-film calculation](missing_films.csv)

At 36 months in the **same participants**, new vertebral fractures had occurred in 3/173 versus 13/169 people with readable films (5.96 fewer per 100, 95% interval 1.45 to 11.11 fewer). Nonvertebral fractures occurred in 16/214 versus 15/214. We used the publication's radiograph denominators and checked the numerators against the registry. The registry's overall group size would understate fracture risk among those assessed. Our intervals use independent-arm Newcombe score intervals and do not adjust for region or multiple comparisons. [36-month follow-up](https://doi.org/10.1002/art.24879) · [Registered fracture counts](https://clinicaltrials.gov/study/NCT00051558?tab=results)

The separate open-label EuroGIOPs trial enrolled men on long-term systemic steroids and compared teriparatide with weekly risedronate. New clinical fractures occurred in 0/45 versus 5/47 men (reported Fisher p = 0.056). Five people accounted for 11 fractures, eight at the ribs. The trial recorded no clinical vertebral fractures and used spine bone density as its primary outcome. This comparison used a different oral drug, a different fracture definition and a different population. Its result was known before the forecasts. [EuroGIOPs trial](https://doi.org/10.1002/jbmr.1870)

## Safety and treatment burden

At least one predose calcium measurement above 10.5 mg/dL occurred in 38/211 people on teriparatide versus 12/209 on alendronate (12.3 additional people per 100, 95% interval 6.2 to 18.5). Repeated elevations occurred in 10/195 versus 4/196. Nausea occurred in 30/214 versus 15/214, and serious adverse events in 45/214 versus 39/214. Neither the study design nor these marginal counts provide a personal trade-off between a spine fracture and a laboratory elevation. The route of administration also matters outside a trial in which both groups received injections. [Safety and completion counts](safety.csv) · [Trial safety table](https://doi.org/10.1056/NEJMoa071408)

## Reproduction

The training command verifies the newest PyPI wheel against its hash and checks the ALZ Unified v17 formulation. This experiment used ParticleGAN 0.16.2, two settings, two seeds and 3,000 updates per fit. An independent registry download and refit reproduced all 16 archives' arrays. Restoring the generators reproduced the saved primary and challenger forecasts. The fresh-noise forecasts show the variability due to sampling. The 18-month target counts were transcribed from the published table and fracture results. The 36-month counts are read from the registry API. [Formulation](../replication_priorities/inputs/formulation.json) · [Fresh generator draws](fresh_effects.csv)

From this directory, using the project's Python environment, verify the frozen weights and outputs with:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
fracture_cache=/tmp/glucocorticoid-fractures
python -B fit_steroid.py "$fracture_cache" --jobs 4
python -B forecast.py "$fracture_cache"
python -B evaluate.py "$fracture_cache"
python -B replay.py
python -B figure.py
```
