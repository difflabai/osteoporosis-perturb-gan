# Did predicting the controls save work in the bone screen?

**We doubled the number of bone results that passed all three follow-ups, from three to six in 20.** The starting rule picked the same six. A simpler rule that focused on the weakest test got nine. Just three of the model’s six passed the first screen too.

![In 20 picks the old model got three complete passes, the new model six and the weakest test rule nine.](../../../docs/test-components.svg)

## What happened to the compounds?

Of the new 20 picks, 19 changed the [target reporter](https://pubchem.ncbi.nlm.nih.gov/bioassay/624132). Among those 19, three also changed a [comparison reporter](https://pubchem.ncbi.nlm.nih.gov/bioassay/624133), seven failed the [cell health check](https://pubchem.ncbi.nlm.nih.gov/bioassay/624134) and three failed both controls. Six passed all three measurements. Only three also cleared the first screen. No test measured bone strength or fractures.

The rule that focused on the weakest test found nine complete passes across seven families. Six also cleared the first screen. **Niclosamide** made that list, passed the first and target readings, then failed both controls. Of the seven eligible matches to a phase 4 record or our earlier list, only cortisone acetate passed all three follow-ups. It has an [existing harm concern](RECHECK.md). The extra sample of dicloxacillin sodium in the broader review does not change the ranking denominator.

## Which change mattered?

We kept the [same lab experiments, sample IDs, chemical families and groups](RECHECK.md). This is a retrospective comparison with known results. We made three changes in sequence.

1. **Count every compound during training.** The earlier fit used resolved tests. Now only a documented complete result earns credit, even when we lack a clear reading. We still report unclear tests separately. With the same 16 inputs this gave 3 passes, compared with 3 earlier.
2. **Predict each requirement as well as the complete result.** A drug can produce a large signal and fail a control. We tried five simple models using first measurements, related screens, chemical structure and the [existing networks](RECHECK_FIT_PLAN.md). ParticleGAN learned mixtures of 16 predictions, including the lowest predicted chance of passing an individual test. This gave 6 complete passes. The starting rule picked exactly the same compounds. None of the eight main attempts improved its training score. We cannot credit generated combinations for this increase.
3. **Change how ParticleGAN sees the examples.** We moved the origin to the mean example and used the largest absolute deviation as the scale. Proposal spread went from 0.072 to 0.080 against 0.101 for the examples. The average distance to the nearest example changed from 0.126 to 0.113. The 24 proposals produced 9.4 versus 9.1 distinct shortlists on average. Centering improved the training objective over the best starter in 3 of eight fits, compared with 0 before centering. It changed the held result from 6 to 6 passes. Neither this change nor the full model met the [rule for switching](COMPONENT_PLAN.md).

The weakest-test rule did better in this comparison. It is one of many rules we examined and deserves a fresh test before we choose it. The three extra passes from combining scores came with a variable gain across chemical families.

## What was the comparison?

From **1,476 compounds**, 100 passed the follow-ups, 1,375 failed and one had an unclear result. These numbers describe follow-ups alone. Each rule chose five per group without using outcomes from the held families. A random list would contain 1.36 passes on average. The model got 2, 5 and 6 as we grew the training set from a quarter to half to all available families. The two seeds found 6 and 6 separately. With the largest family removed, the model found 6.

| Rule, 20 picks each | Pass | Unclear | Passing families | Picks shared with combined model | Gain for combined model, 95% range |
|---|---:|---:|---:|---:|---:|
| Earlier model | 3 | 0 | 3 | 7 | -4 to 6 |
| New labels, original inputs | 3 | 0 | 3 | 7 | -4 to 6 |
| First test, regression | 1 | 0 | 1 | 0 | -2 to 8 |
| Original random forest | 2 | 0 | 2 | 8 | -3 to 7 |
| Forest, one result | 2 | 0 | 2 | 9 | -3 to 7 |
| Forest, product of predictions | 3 | 0 | 3 | 9 | -3 to 6 |
| Forest, weakest test | 9 | 0 | 7 | 7 | -8 to 1 |
| Regression on 16 predictions | 1 | 0 | 1 | 2 | -1 to 9 |
| Best starting rule | 6 | 0 | 5 | 20 | 0 to 0 |
| **Combined model** | 6 | 0 | 5 | 20 | — |
| Centered inputs | 6 | 0 | 5 | 20 | -1 to 0 |
| Separate predictions only | 6 | 0 | 5 | 17 | -3 to 2 |
| Combined predictions only | 4 | 0 | 4 | 12 | -3 to 4 |
| Four full model predictions | 1 | 0 | 1 | 10 | -2 to 7 |
| Always use a new proposal | 6 | 0 | 5 | 19 | -2 to 2 |
| New random mixtures | 6 | 0 | 5 | 20 | -3 to 0 |
| Small changes to examples | 5 | 0 | 4 | 19 | -4 to 2 |
| Shuffled training answers | 2 | 0 | 2 | 1 | -1 to 9 |

A negative difference favors the comparison. Ranges use 10,000 paired resamples of chemical families within held groups, keeping scores fixed. They do not account for training variation or repeated exploration. The combined model found 3 more passes than the earlier model. The lower bound on that difference was -4. Shared unclear readings cancel when we calculate how far the choices could differ. In the least favorable resolution, the combined model’s advantage is 3 passes. Agreement on clear comparisons between passing and failing compounds from different families was 66.5%.

<details><summary>Check the selections and reproduce the results</summary>

[Training plan](COMPONENT_PLAN.md) · [Predictions committed before grading](https://github.com/difflabai/osteoporosis-perturb-gan/blob/2f4e918be77511798c34ae61f6816ebb97333c4c/research/treatment/current_v17/components/lock.json) · [Compound results](components/chosen.csv.gz) · [Drug matches](components/registered.csv) · [Every ranking](components/orders.csv.gz) · [Generated weights](components/weights.csv.gz) · [Diagnostics](components/diagnostics.csv) · [Decision](components/decision.json)

Use the environment from [the original retests](RECHECK_REPLAY.md). The updated search uses [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0), Unified v21 with linear output, 64 starters, 24 retained examples and 24 proposals after 1,200 steps per seed. We ran 88 fits, with the original inputs, changes, deletions and negative control. Each supervised prediction used other groups for training. In the combined model the best starting rule stayed when a new proposal did not improve the training objective.

```sh
export PYTHONPATH=..:../trial_effects
python component_data.py --check
python component_fit.py --check
python component_eval.py --check
python component_chart.py --check
python -m unittest test_recheck test_component test_component_chart
```

Run from this directory with LUNG, BONE and NEURON set as in [the three-tissue study](THREE.md). For fresh training, pass --refit --check to the data and fit scripts. The conventional replay uses saved predictions and generated proposals.

</details>
