# Would predicting misleading bone signals first help?

**Keep the simpler rule.** Of 20 compounds it chose, **nine** passed all three follow-up tests. The version of ParticleGAN trained to predict the two control tests found **three**. Even among the compounds those controls ruled in, the target could still fail.

**The one improvement doesn't justify a treatment.** When we reserved five places for compounds with previous human use or development records, cortisone acetate rose from eighth to fourth of 12. It was the only complete lab pass. Equal weighting and our starting rule also found it. Its [label lists osteoporosis and vertebral compression fractures](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cc158d11-f356-4696-8b73-5d2681dcbcf2). We would set it aside.

![In 20 choices, using the lowest predicted chance of passing the three tests found nine complete passes. Earlier ParticleGAN found six and the version focused on control tests found three. In five separate choices from 12 compounds, the new version found one.](../../../docs/control-filter.svg)

## Why change the model?

In the [earlier set of 12](PRIOR_USE.md), every compound gave the desired reading on the [Shn3 reporter](https://pubchem.ncbi.nlm.nih.gov/bioassay/624132), which uses light to indicate activity. A compound can alter the light or harm cells. We trained a search specifically to find those that passed the [comparison test](https://pubchem.ncbi.nlm.nih.gov/bioassay/624133) **and** the [cell health test](https://pubchem.ncbi.nlm.nih.gov/bioassay/624134). We still graded all three together. Passing these lab checks cannot tell us whether bone gets stronger or fractures become less common.

| Among 20 choices from 1,476 compounds | Target | Comparison | Cell health | Both controls | All three | Distinct families passing all three |
|---|---:|---:|---:|---:|---:|---:|
| Lowest of three predictions | 17 | 13 | 13 | 11 | **9** | 7 |
| [Earlier ParticleGAN](RIDGE.md) | 19 | 14 | 10 | 7 | **6** | 5 |
| ParticleGAN trained on control tests | 15 | 12 | 9 | 5 | **3** | 3 |
| Same inputs with equal weights | 17 | 14 | 13 | 8 | **7** | 6 |
| Target prediction alone | 20 | 1 | 3 | 1 | **1** | 1 |

The simpler rule used the lowest of three probabilities from the [full random forest](COMPONENT.md). It beat the new ranking in **all four groups of unrelated compounds**. The new model tied its starting rule and a version trained with shuffled answers at three complete passes. No missing lab outcome could reverse these comparisons. Resampling whole chemical families gave a difference of **−6** passes (95% range −9 to 0) against the simpler rule and **−3** (−5 to +2) against the earlier ParticleGAN.

## Which compounds entered the list?

The five picks among the 12 were lovastatin, astemizole, niclosamide, cortisone acetate and cycloheximide. Only one passed the comparison test and three passed the cell health test. We gained one complete pass over either main comparison with a resampling range from 0 to 3. Our starting order already had the same five. [Every rank and test result](control_filter/prior.csv)

Cortisone acetate had a later half-response at **28.29 µM**. We lack a comparable unbound concentration of this form in human bone. The [initial measurements](RECHECK.md) were a pair of readings in the same screen. The 12 overlap the larger group and include compounds with a development record, regardless of current availability. [History, form and exposure](prior_use/context.csv)

## Did more data help?

| Training families used | One quarter | Half | All |
|---|---:|---:|---:|
| Lowest of three predictions | 4 | 5 | 9 |
| Earlier ParticleGAN | 1 | 5 | 6 |
| Control tests only | 4 | 3 | 3 |

The full screen always had five choices in each of four held-out groups. None of the three complete passes in the last cell also passed the [revised first screen](RECHECK.md). Requiring that screen **before** ranking left 959 eligible compounds. Then the new method got **five** complete passes of 20, the earlier model four and the simpler rule six. Equal weights did better still with nine across eight families. That is a useful comparison to retain for a fresh test. We have seen these results and cannot count them again as validation.

## How we checked

We reused the [component predictions](COMPONENT_PLAN.md) with chemical families excluded as groups. Five models contributed probabilities for the two controls and their products. A final product of their averages made 16 inputs. We ranked these against training data. ParticleGAN proposed weights using the top 24 examples, two seeds, four rounds and 1,200 steps per fit. In the full training run it improved its training objective in 16 of 32 rounds across the four splits and two seeds. All **280 fits** finished on [ParticleGAN 0.19.1](RELEASE.md). Two required a total of four numerical retries.

The [plan](CONTROL_PLAN.md) and [registered choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/1867aaba2345ed58d765472d8155ee6a05624081) preceded the new scoring. We knew the earlier results. We held out all families related to the 12 for that separate comparison. All ranges come from 10,000 paired resamples with families kept together within groups. These measure uncertainty in which compounds are selected.

[All comparisons](control_filter/summary.csv) · [By group](control_filter/groups.csv) · [Training](control_filter/training.csv) · [Fits and retries](control_filter/fits.csv) · [Decision](control_filter/decision.json)

Use the [screen setup](PRIOR_REPLAY.md) from this directory. Set `W` to the [0.19.1 wheel](RELEASE.md) and keep the CPU and thread settings there.

```sh
python -B control_train.py "$W" --inspect
python -B control_rank.py --check
python -B control_evaluate.py --check
python -B -m unittest test_control
```

To repeat all fits and check the proposals against the archive, run `python -B control_train.py "$W" --check`. Individual parts are `--part 0 1 2 3 reserved`.
