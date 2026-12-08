# Which care-home residents should receive an early falls review?

**Recent falls can guide the order of extra reviews. Keep access to routine prevention open to residents with no recent fall.** In 139 early-review slots, a simple Poisson regression reached resident-years accounting for **539 of 882** subsequent falls. Ranking by the most recent year’s fall count reached about **514**, and ParticleGAN reached **501**. Among residents with zero recorded falls in the prior year, 92 of 343 resident-years had a fall the following year, accounting for 215 falls. [Frozen design](PROTOCOL.md) · [Held-out scores](policy_scores.csv) · [History groups](history_groups.csv)

![Observed events covered at different numbers of early reviews, and the effect of a facility-level programme on fall rates by follow-up period](falls_review.png)

The left panel uses observed annual records and expected counts when priorities tie. The right panel shows fully adjusted incidence rate ratios and 95% intervals from a separate randomized trial. Values below one favor the programme. [Allocation by calendar year](annual_scores.csv) · [Trial measurements](randomized_trial.csv)

## What did the models add?

The public cohort contains 1,158 annual records from 242 residents. We trained on earlier years and scored 566 annual decisions for 160 residents, with a median age of 89 at the time of the decision. Each resident was held out of all training and preprocessing for their own predictions. The inputs were age, the most recent year’s fall count and mean annual falls over the resident’s recorded history. The final prediction archive was committed before we scored the 2016–2021 outcomes. The public release does not give fracture outcomes, individual programme assignment, or days at risk for these decisions. [Processed cohort, release v1.0.5](https://doi.org/10.5281/zenodo.21723214) · [Archived forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/8fc5e72)

| Review order | Next-year falls reached / 882 | Share | Resident-years with a fall reached / 236 | Resident-years with ≥4 falls reached / 68 |
| --- | ---: | ---: | ---: | ---: |
| Random order | 216.6 | 24.6% | 58.0 | 16.7 |
| Most recent year’s fall count | 514.0 | 58.3% | 96.1 | 41.5 |
| Mean falls over recorded history | 464.1 | 52.6% | 79.5 | 38.3 |
| Poisson regression | 539 | 61.1% | 96 | 41 |
| Shallow boosted trees | 532 | 60.3% | 96 | 43 |
| ParticleGAN, final primary ensemble | 501 | 56.8% | 92 | 41 |

All methods had the same slots in each calendar year. Repeated falls by one resident count toward event burden. Each resident-year counts once in each faller column. Relative to recent fall count, ParticleGAN’s difference was −1.47 percentage points of events reached (paired resident-bootstrap 95% interval −7.66 to +2.65). Its difference versus Poisson regression was −4.31 points (−11.12 to +1.89). ParticleGAN and recent count reached 62.5% and 62.2% in the first three years, then 52.7% and 55.5% in the last three. The results do not establish a model advantage. [Paired intervals](paired_intervals.csv) · [Period and workload comparisons](policy_scores.csv) · [Individual review probabilities](quarter_allocations.csv)

Latest PyPI ParticleGAN 0.16.2 used the identical ALZ `unified_v17` formulation. We fit four folds, two settings and two seeds, with 3,000 updates per fit. At 750, 1,500 and 3,000 updates, the two-seed primary models reached 435, 465 and 501 subsequent falls. Both settings produced identical final draws for a given fold and seed. They supply one numerical result per seed here. ParticleGAN’s mean absolute count error was 1.50 falls per resident-year, yet it predicted just 0.68 falls on average against 1.56 observed. Even its highest-scored quarter averaged 1.54 predicted versus 3.54 observed. Use observed rates for workload estimates. Of 566 labels, 406 could be checked against the next annual history in the same release, with zero discrepancies. The remaining 160 had no following predictor record. [Count errors](count_accuracy.csv) · [Calibration](calibration.csv) · [Outcome cross-check](outcome_audit.csv)

## What happens to residents without a recent fall?

At the quarter budget, ParticleGAN selected five resident-years without a recent fall. Two subsequently recorded falls. Poisson regression and the recent-count rule selected none. After seeing those results, we tested reserving at least one in four early slots each year for residents without a recent fall. ParticleGAN then selected 37 such records, reaching 10 future fallers in this group versus two originally. Across the whole cohort, its reviews covered 430 subsequent falls versus 501 originally. Recent fall count with the same reservation reached about 10 of those 92 future fallers and 459 falls overall. This tradeoff describes a fixed workload. The records do not tell us how many falls an earlier review would prevent. [Exploratory reservations and allocation tradeoffs](reserved_slots.csv)

## What has actually reduced falls?

The UK FinCH trial randomized **84 care homes** to the Guide to Action for Care Homes programme or usual care. The programme trained staff to assess residents’ modifiable risks and act on them. Training reached 1,051 of 1,480 staff. During days 91–180, the prespecified primary period, the programme group recorded **6.04 falls per 1,000 resident-days** versus **10.38** with usual care (fully adjusted rate ratio 0.63, 95% CI 0.52–0.78). Both later 90-day intervals included one. At 180 days the between-group difference was −0.02 Barthel points (−0.48 to +0.43) and +0.23 activity-score points (−0.28 to +0.75). [FinCH randomized trial, Tables 2–4](https://doi.org/10.1136/bmj-2021-066991)

During days 181–360, 9/600 programme residents and 26/685 usual-care residents had a fracture (secondary outcome, stratification-adjusted odds ratio 0.34, 95% CI 0.15–0.75). The earlier interval counted 33 versus 42 residents with fractures. The paper’s early usual-care denominator and printed percentage disagree, so we retain its counts and report its early adjusted interval (0.70–2.01). Mortality was 233/775 versus 281/882 over 360 days. The trial supports the facility-wide programme and supplies no randomized comparison of withholding it from a low-ranked resident. [Trial source](https://pmc.ncbi.nlm.nih.gov/articles/PMC8649897/) · [Extracted results](randomized_trial.csv)

## Reproduce

From this directory use the project ML environment. The scripts fetch hash-checked public inputs into a cache. They use only the source’s synthetic IDs for within-cohort grouping. There is no resident linkage across studies. The commands compare regenerated files with the archive. The weights include generator, critic, particle prior, training row indices and draws at each checkpoint.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache=/tmp/osteo-care-home-falls
python -B fit.py "$cache" --jobs 5
python -B forecast.py "$cache"
python -B score.py "$cache"
python -B reserved.py "$cache"
python -B audit.py "$cache"
python -B trial.py "$cache"
python -B replay.py "$cache"
python -B figure.py
```
