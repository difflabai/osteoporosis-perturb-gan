# Osteoporosis · Which existing medicines might prevent fractures and keep people mobile?

Our machine learning models simulate gene activity in cells that break down bone.

**161 of 329 medicines** had two usable lab readings. Six medicines moved closer at both levels on average. Two raised a cell growth warning. The other four had incomplete growth data.

[Explore every medicine in this test](https://difflabai.github.io/osteoporosis-perturb-gan/simulation.html#explore) · [Simulation code](levels.py) · [Reproduce the numbers](REPLAY.md)

## How the simulation works

We used drug responses in THP1 leukemia cells. We asked whether they could shift simulated cells that break down bone toward a less mature state. These cells also have a role in healthy bone remodeling. The comparison follows normal maturation. It cannot show how osteoporosis progresses in a patient.

1. **Model the starting point.** ParticleGAN learned sets of gene activity patterns from human samples. Each model represents each group with 64 points. We ran both groups through six saved models, covering three training splits and two random seeds. These points describe patterns. They add no independent samples.
2. **Apply a measured direction.** We took the genes that rose or fell after exposing cells to a medicine for 24 hours. We moved every simulated starting point in that direction. A smaller average distance to the reference group counts as closer.
3. **Change one assumption.** The lab data give us a direction in cultured cells. We don’t know how much of it would transfer to human tissue. Our standard step is 10% of the gap between the two observed group averages. We also tried 5% and 20% at the same concentrations. The drugs and the measurements stayed fixed.

Gemcitabine, penicillin V, pralatrexate, duvelisib, labetalol and thioridazine moved the model closer at both concentrations. **Two had a cell growth warning. Four lacked complete growth measurements.** All six lost the signal when we doubled the assumed size of the change.

| Simulated step | Higher level | Lower level | Both |
|:--|--:|--:|--:|
| Half | 39 | 41 | 11 |
| Planned | 21 | 18 | 6 |
| Double | 0 | 1 | 0 |

Each count is out of 161 medicines. A change in the model’s assumed step is separate from a change in drug concentration. A larger step can move the points too far or sideways, even when a smaller one brings them closer. **Moving cells toward an earlier stage is a proxy. It does not establish slower bone loss or fewer fractures.**

[Exact measurements and shifts](levels/paired.csv) · [Per-model calculations](levels/high/runs.csv.gz) · [Lower concentration](levels/low/runs.csv.gz)

## Checks

**ParticleGAN picked hydroxyurea, gemcitabine and penicillin V.** We [published the choices](https://github.com/difflabai/osteoporosis-perturb-gan/tree/0a281b6d0cdc3a37627e580dc05450fa66762d66/research/treatment/simulation/levels/high) using the higher concentration before checking the lower reading. None of the original three picks passed the external RNA check. The simple average scored 0 of 3. Across all 161 medicines, 5 met that RNA rule.

We compared the drug responses with eight precursor and eight osteoclast-like samples in the separate GSE225974 study, without assuming they are paired. We checked whether the same genes rose and fell in the drug response and the separate reference. Both levels had to score above 0.05 on a scale from −1 (opposite) to 1 (same direction). The two drug directions also had to agree with each other, with a score above zero. These comparisons used independent tissue samples. **We did not observe a patient responding to a medicine.**

Duvelisib was the only one of the six to pass the external RNA rule. It ranked seventh at the higher concentration. We lack a complete growth check, and the larger simulated step erased the signal. For gemcitabine the two drug responses were almost identical, but the lower reading missed the external cutoff and a growth check raised a warning.

**Did the simulated populations add anything?** The observed group averages also flagged five of the six. Only **penicillin V** appeared with ParticleGAN alone, and only **2 of 6 models** moved closer at both levels for that drug. Gemcitabine and pralatrexate were the only two with agreement across all six. Both raised cell growth warnings. Moving in the opposite direction gave five signals for other medicines.

For this extra check we went back to the saved runs and counted how often the *same* model moved closer at both levels. The six models share training samples. These counts show sensitivity to training choices. They do not give six independent confirmations. We kept the original three picks unchanged.

[Results for every medicine](levels/consistency.csv) · [Comparison totals](levels/controls.csv) · [How we counted](consistency.py)

We used the highest lab concentration no greater than an estimate of free drug in blood and another at most half as high. This screen excludes 168 medicines without two qualifying measurements. The estimate cannot establish a safe dose, duration or active level in the tissue. Listings in US or Canadian product records can miss drugs used elsewhere.

[Rules fixed before scoring](LEVEL_PLAN.md) · [All lists and scores](levels/methods.csv) · [External checks and uncertainty](levels/external.csv) · [All 329 eligibility decisions](levels/high/inventory.csv)

## Shortlist

**Before the two-concentration test, we tried predicting drug responses from chemical structure.** We trained a new model on 280 other compounds. We held out all 76 listed medicines and their chemical families. We used each predicted response to change the simulated profiles. The tissue models used bone-forming cultures from 20 people followed from day 0 to day 21 in GSE200492.

Here we asked a different question about **forming** bone. Could our simulation recover drugs selected for follow-up in a mouse bone-cell screen? The source reported eleven positions. Only one matched a medicine in this panel. A miss means absence from that list. It cannot establish inactivity.

| First five picks | Predicted rank | Rank with measured RNA | Matched the list |
|:--|--:|--:|:--|
| Citalopram | 1 | 59 | No |
| Ranolazine | 2 | 72 | No |
| Pindolol | 3 | 60 | No |
| Trimethoprim | 4 | 25 | No |
| Metoclopramide | 5 | 41 | No |

Our original list scored **0 of 5**. A simple average found **0 of 5**. Both rules had the same test budget and picked 4 of the same medicines. We then repeated the simulation using gene responses measured in other cells. That replaced all five picks. ParticleGAN found **1 of 5** with those inputs. The average found **1 of 5**.

The chemical model predicted RNA less accurately than assigning every medicine the same average response. A constant response cannot rank medicines, but it exposed a weakness in our model. Two unrelated lists this short can easily have no picks in common. These were retrospective checks using existing data.

[Original forecast](https://github.com/difflabai/osteoporosis-perturb-gan/tree/c10d56d18869760fbe6f1869285ef5b211cd3137/research/treatment/simulation/predicted) · [Measured-input replay](https://github.com/difflabai/osteoporosis-perturb-gan/tree/56668ac9f3e27afcfe6722c5388bd19a4b10e605/research/treatment/simulation/measured) · [Prediction errors](comparison/response.csv) · [All 76 ranks and lab results](comparison/assay.csv)

## Misses

**Leflunomide rose from 10th to 2nd** with the measured response. The simple average also put it second. The initial top drug, citalopram, fell from 1st to 59th. Even a correct match in this test tells us little about fracture prevention.

The screen used 10 µM. We have no suitable peak estimate here for leflunomide itself. The active metabolite [teriflunomide](https://www.dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=006b5bf4-97c0-48dc-8e5e-3c6f64d7bdc1) is a different chemical. We cannot credit a result for one to the other.

The labels warn of [serious infections with duvelisib](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=47547f93-489c-4298-aeea-d6a37ca6cb1d) and [bone marrow suppression with gemcitabine](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=73ae04d8-38f9-4d3d-b0c2-71d22af1fc86). The model cannot assess whether a person could tolerate treatment.

[Full benchmark](comparison/methods.csv) · [Original test rules](PLAN.md) · [Scoring code](assays.py)

## Next test

None of the medicines met all the criteria we set for this simulation. The next question needs a measurement of cell function.

Measure actual bone breakdown, new mineral deposits and survival together in human cells from independent donors. Keep only changes that preserve formation without harming the cells. To establish benefit for people we need fewer fractures with acceptable harms.

We reran **10 existing generators** for the first screen, trained on ParticleGAN 0.19.1. The new code selects Unified v17 on version 0.20.0 and recomputes every learned point. The separate bone breakdown question used six more ParticleGAN models trained on day 0 and day 9 profiles from GSE246769 with version 0.19.0. Eight people contributed final samples, five also contributed baseline samples. We tested both tissues separately.

[Run the calculations](REPLAY.md) · [Earlier patient comparison](https://difflabai.github.io/osteoporosis-perturb-gan/clinical-fractures.html) · [Compare all three projects](https://difflabai.github.io/copd-perturb-gan/findings.html)
