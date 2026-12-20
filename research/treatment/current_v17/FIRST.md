# Can we catch later drops in bone cell activity?

**The first reading caught six of ten warnings by day 14. ParticleGAN caught three.** Eight warnings appeared only later. Keep the later check, even when a marker of bone formation looks good.

![In 20 checks, the first reading found six later warnings, ParticleGAN three and the model without the first reading one.](../../../docs/first-reading.svg)

**We would keep both measurements and check bone formation separately.** Only two of the ten late warnings were low initially. Among the eight new ones, the first score picked four in its 20 slots. ParticleGAN picked three. At the same budget we missed five new warnings with the learned rule.

| What to check | What we found |
| --- | --- |
| Has activity fallen since the early test? | ParticleGAN caught Mirin, Tenovin-6 and piceatannol. Their metabolic readings fell from about 87%, 74% and 72% to 53%, 31% and 61% of control. |
| Did the formation marker also fall? | All three had alkaline phosphatase (ALP) per DNA above control on day 14. Seven of the ten warnings had a reported ALP value. All seven were above control. |
| Can a normal metabolic reading hide a low formation marker? | Yes. AGK2, Scriptaid and 4-iodo-SAHA all had day-14 MTS above control. Even allowing for plot error, ALP per DNA was below 70% of control for each. |

The direct list had five missing and one low ALP result. The ParticleGAN list had one missing and no low ALP. We treated five absent values in the full panel as unknown. We did not use day-14 ALP to pick drugs. Our warning required the upper plot reading to be at most 70%.

None of the ten late warnings had a matched product in our earlier exposure table. We lack reliable compound-specific amounts for most of the study. The 3 µM reference for gene predictions only standardizes model inputs. These measurements alone cannot establish toxicity, fracture protection or the effects of changing treatment. To continue with an apparent formation benefit we would want evidence of preserved cell numbers and greater mineral deposition at a plausible active exposure in other donors.

## Can a model tell us which twenty to check?

The [original study](https://doi.org/10.1038/s41598-018-34511-7) measured a metabolic signal called MTS after initial treatment and again on day 14. We ranked lower initial values first to catch results below 70% of control at day 14. Measurements are estimates [read from the published plots](../morphology/README.md). Low activity can reflect fewer cells or a change in metabolism.

We used 79 compounds from 50 chemical families. Of those compounds, 5 met the first threshold and 10 met the second. 2 met both. Each rule chose five compounds in each of four groups. The chart counts the second result regardless of the first. The primary comparison has a known outcome for every compound. We already knew earlier results on this panel when we designed the study.

| Method | Found in 20 |
| --- | ---: |
| Random choices, expected | 2.57 |
| First reading alone | 6 |
| Simple regression using first information | 6 |
| ParticleGAN | 3 |
| Starting winner | 2 |
| Random mixtures | 2 |
| Small changes to starting mixtures | 3 |
| Always use the ParticleGAN proposal | 2 |
| ParticleGAN without the first information | 1 |
| ParticleGAN without the generated profile | 2 |
| ParticleGAN without CellGemma | 3 |
| ParticleGAN with only first information | 4 |

ParticleGAN found 1, 0, 1 and 1 in the four groups. Of its 20 picks, 12 matched the first score, 12 matched the simple regression and 17 matched the starting rule. When we swapped the measurement times, ParticleGAN found 3 of 5 in 20. The reverse test shares observations with the original.

### Does more data help?

With a quarter, half and all training families, ParticleGAN got 4, 4 and 3 in 20. It put a hit ahead of a miss 55.2%, 55.9% and 45.5% of the time in comparisons within each group across different families. Mean within-group rank correlation with the continuous result was −0.07. The direct reading ordered 72.2% correctly. The full model was worse even on this broader measure. With only ten families showing a later warning, the winning training mixture can vary widely. Averaging two sets of weights can also yield a different list from either seed alone. All 64 runs finished.

On the full training splits the 95% range for correct ordering was 21.1–67.3%. Against the first score the difference ranged from −53.0 to −4.5 percentage points and the gain in 20 ranged from −6 to 0 hits. We resampled whole chemical families within group 10,000 times, keeping scores fixed and choosing five again. Repeated copies count toward the budget. These ranges omit variation from refitting and cannot measure uncertainty across patients.

### What did ParticleGAN learn?

The [paired comparison](PAIRED.md) tried to anticipate both measurements. We now give the first reading of each held compound to every rule that uses it. No other compound from that family can enter training. Inputs trained using later outcomes are estimated for training rows by withholding a whole group, then fit again on all training data to predict the test group. We checked that changing the hidden second outcomes leaves the entire input table unchanged.

* The simple model uses logistic regression on the initial metabolic reading. The first six inputs include direct readings, this regression and estimates from nearby first results. The other ten come from chemistry, images, gene measurements, two cell counts and four CellGemma estimates. One of these uses the ParticleGAN-generated profile. The [exact definitions](FIRST_PLAN.md) distinguish observed values from model scores. Removing that profile keeps the generator that learns weights.
* We ranked 64 mixtures of these 16 inputs on training pairs. ParticleGAN 0.19.0 Unified v21 trained on the best 24 for 1,200 steps and proposed 24 new mixtures for each seed. A proposal beat the best starter in 2 of eight full-data fits. We kept the better weights and averaged across seeds 22 and 251. The two seeds found 2 and 2 in 20 separately. Ties follow the full structure key.
* To credit a gain we required two extra hits, both seeds ahead and the lower bound for ordering above zero. We required this against the first reading and simple regression for practical value, then against the starter, random mixtures and local search for search credit. [Neither standard was met](first/decision.json). The whole experiment is about predicting a low day-14 reading.

[All observations](first/observations.csv.gz) · [All picks](first/selected.csv.gz) · [Results and intervals](first/summary.csv) · [Each group](first/groups.csv) · [Weights](first/weights.csv) · [Training record](first/training.csv)

## Reproduce the check

20 December 2026 · [Study design](https://github.com/difflabai/osteoporosis-perturb-gan/commit/9ec15e1db9c73d01ebb85a8e694cbe5689e72c14) · [Input records](https://github.com/difflabai/osteoporosis-perturb-gan/commit/e7ca9fcd2be4417ce424286fb7f66018c9aada22) · [Rankings before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/commit/ee3aaa3ca25f25277039b2b137fe0d0c3385151e) · [Measured results](https://github.com/difflabai/osteoporosis-perturb-gan/commit/4e98a700944afd459761e4d757befbcb29ba43bf)

Use the [same environment](WARNINGS.md) as the earlier study. Set LUNG, BONE and NEURON to the COPD, osteoporosis and Alzheimer’s checkouts, respectively, and PG to [ParticleGAN v0.19.0](https://github.com/HyperGAN/ParticleGAN/tree/v0.19.0). Run in this folder. Add `--refit` to the fit command to verify the stored proposals by training again.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B first_read.py --check
python -B first_fit.py --check
python -B first_eval.py --check
python -B first_chart.py --check
python -B -m unittest test_first
```
