# Does a score for every drug catch more bone warnings?

**We could finally score all three bone warnings. We still missed them.** A new way to compare RNA expanded the search from 31 drugs to all 79. The first warning ranked 24th. Matching against bone formation directly had put AGK2 first among the 37 with RNA.

![The first low formation reading came 24th of 79. Scriptaid was 64th and AGK2 was 78th. None made our five.](../../../docs/expanded.svg)

## Where did we lose the two warnings we could measure?

The earlier network could never name any of the three warning drugs. Two had usable drug RNA. We passed the measurements through the network and compared their internal patterns with a signal for reduced bone formation. On the full panel **AGK2 ranked 62nd by that match and 78th with both scores**. Scriptaid ranked 75th and 64th. The third, 4-iodo-SAHA, needed an estimated match. [See what changed](expanded/signals.csv.gz)

On the **same 37 measured drugs**, the new combined score placed the first warning 29th. The [direct comparison using 947 genes](FORMATION_BRIDGE.md) put AGK2 first. That earlier check also changed how we scale the tissue measurements, so we cannot attribute the drop entirely to the network. For now we would keep the direct check and measure the cells’ health alongside it.

Our first five were GSKJ2, resveratrol (listed as Resveratol), UNC1215, M 344 and suberohydroxamic acid. The last two used estimates. All five missed the low formation threshold. This does not establish safety. Drug tests used [different concentrations](formation_bridge/checks/levels.csv) and only 18 of 79 had a confirmed level here. None of our five had an individual level in that table.

In a [separate human cell study](https://doi.org/10.1038/s41598-018-34511-7), a warning means the upper reading of alkaline phosphatase per DNA at day 14 reached at most 70% of control. A metabolic reading below 70% at either time raises a separate flag. AGK2 at 3.5 µM, Scriptaid at 7 µM and 4-iodo-SAHA at 1 µM gave formation readings of 63%, 64% and 56%. We lack a matching human product exposure for all three. We cannot infer fracture risk from these lab measurements.

## A fair comparison on the same drugs

We counted **3 signals, 71 misses and 5 unresolved** in 79 compounds. Here a signal means low activity of a bone formation marker. A separate check flagged 13 compounds. The final column repeats the five-pick test on only the 37 drugs with nearby RNA measurements. All rows use the same outcome and number of picks within each column. A dash means a ranking required the smaller group.

| Ranking | Signals in 5 | Unclear in 5 | Flags in 5 | Signals in 10 | Signals in 5 with RNA |
| --- | ---: | ---: | ---: | ---: | ---: |
| Both scores | 0 | 0 | 0 | 0 | 0 |
| Forward model | 0 | 0 | 1 | 0 | 0 |
| Internal RNA match | 0 | 1 | 1 | 0 | 0 |
| Chemical structure | 0 | 0 | 2 | 0 | 0 |
| Three chemical neighbors | 0 | 0 | 2 | 0 | 0 |
| Both with measured tissue | 0 | 0 | 0 | 0 | 0 |
| Both with compressed tissue | 0 | 0 | 0 | 0 | 0 |
| Forward with direct RNA similarity | 0 | 0 | 1 | 0 | 0 |
| Forward with genes shuffled | 0 | 0 | 1 | 1 | 0 |
| Forward with the direction reversed | 0 | 0 | 2 | 0 | 0 |
| Forward with estimates for everyone | 0 | 0 | 1 | 0 | 0 |
| Earlier tissue combination | — | — | — | — | 0 |

Three picks had measured RNA and two needed estimates. One pick was outside the original network’s output list. None of the newly covered drugs passed in our first five. With the [stricter identity filter](../wider_tests/identity.csv), the first signal ranked 24 of 78 compounds. Training with a quarter, half and all available families put the first signal at ranks **44, 18, 24** respectively.

The combined list and forward list shared 0 of five. The difference was 0 signals, with a paired 95% range of 0.000 to 0.000. We held the selections fixed and reweighted whole chemical families together 10,000 times. A zero-width interval here means neither list found a signal. We cannot use it to rule out future differences. We required two additional signals even under unfavorable assumptions about unresolved cases, at least the same number of signal families, no extra flags and a positive lower limit against every main alternative. We also required a tie or better with our earlier method on measured drugs. **This method did not qualify.**

## What did we connect?

1. **Forward model.** Google’s [CellGemma](CONTEXT.md) and chemical structure tell us which drugs resemble each other. We used the existing lab prediction, with the drug’s whole chemical family left out of the lab fit. Training used 72 compounds from a separate signaling study.
2. **Internal RNA match.** The [first reverse search](INVERSE.md) could only name drugs the network already had on its list. Here we compare the patterns it calculates inside the network when it sees drug RNA and when it sees the tissue change we want. We used the three DrugReflector models, their second hidden layer and the difference between a change and its opposite. All 978 gene names were matched after resolving two aliases, [DIPK1A](https://www.ncbi.nlm.nih.gov/gene/388650) and [DMAC2L](https://www.ncbi.nlm.nih.gov/gene/27109). The tissue input covered 948 of these genes. The networks may have encountered these public drug profiles during training.
3. **Combine the ranks.** ParticleGAN 0.19.0 supplies the [generated tissue patterns](INVERSE_PLAN.md). The forward calculation used the earlier breakdown cells. The reverse match opposed the formation change. We averaged the two percentile ranks and used the full chemical identifier to break remaining ties. We repeated this with cell measurements and a simple eight-component compression.

### Could we estimate missing RNA scores?

The real question is whether a forecast helps when a drug has no suitable RNA measurement. We used chemical structure and CellGemma to predict **one similarity score** from drugs in other families. We used actual scores whenever possible. 42 of 79 drugs needed an estimate. The lab outcomes were already measured independently of this calculation. We assigned no invented outcome and did not count extra donors.

We tested this step by hiding existing scores from the same family. Lower absolute error is better. A rank correlation near zero means the estimated order tells us little. The mean varies when a different family is removed. We show only error for the mean.

| Score estimator | Mean absolute error | Rank correlation |
| --- | ---: | ---: |
| Structure and CellGemma | 0.122 | 0.302 |
| Structure alone | 0.124 | 0.240 |
| Training mean | 0.126 | — |

Only 37 measured test drugs were available. Training on 52 measured compounds from the other study gave a small error reduction. It did not recover the three lab warnings.

## Check our work

This is retrospective. We knew past outcomes. We recorded the [plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/0c5d9410f7bb5875ff1cb99a88a9079ae10e48f7) and saved the [new ranks and picks](https://github.com/difflabai/osteoporosis-perturb-gan/commit/9096025220120975e7ff56e32fd66c0a6be5038a) before joining them to the results.

[Plan](EXPANDED_PLAN.md) · [Coverage](expanded/coverage.csv) · [Prediction quality](expanded/accuracy.csv) · [Each method](expanded/results.csv) · [Paired differences](expanded/paired.csv) · [First ten](expanded/first_ten.csv.gz) · [Every lab signal](expanded/signals.csv.gz) · [Decision](expanded/decision.json)

Use the [research environment](../requirements.txt) on CPU. Set LUNG, BONE and NEURON to the three project roots. Set LINCS to the [frozen public metadata](https://github.com/difflabai/copd-perturb-gan/blob/b9e6574a072ba5916f9ee1dea31da56c6ad2c517/research/treatment/lincs/REPLAY.md) directory. Use the [osteoclast inputs](RELEASE.md) for SOURCE and [formation inputs](FORMATION_REPLAY.md) for CACHE.

Set DR to the local directory containing the three [research checkpoints](https://doi.org/10.5281/zenodo.17437512) under the [publisher’s terms](https://github.com/Cellarity/drugreflector/blob/27119b7ac963b142b59894c835223c726afc5fa4/LICENSE.txt). This is a noncommercial comparison with an independent CPU reader. It verifies all three file hashes.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B expanded_infer.py "$DR" "$SOURCE" "$CACHE" --check
python -B expanded_rank.py --check
python -B expanded_eval.py --check
python -B -m unittest test_expanded
```
