# Would predicting two readings have caught more bone cell warnings?

**The new model caught four of 13 low readings in its first 20 picks.** A simple model caught five. Our earlier ParticleGAN search caught seven. We’d keep the earlier rule for comparison.

![In 20 checks the paired model caught four low readings, the starting model five and direct training four.](../../../docs/paired-models.svg)

A weak result in the bone cell test can mean low activity or fewer cells. Predicting the two readings separately let us ask which compounds deserve another look. We chose those predicted to have the lowest reading at either time.

**The smaller training sets did better on some tests.** The full fit had between 47 and 52 compounds to learn from in each split, and the 13 warnings produced just 180 eligible pair comparisons. The two runs ordered 45.6% and 54.4% correctly. Adding the generated profile to the model changed the list from three warnings to four, with no reliable advantage in ordering. That is too little evidence to choose a new ranking or to conclude that collecting more observations will solve it.

**Next test.** Use the first measured reading to forecast day 14. A separate measure of bone formation and cell number would help tell whether a drug harms cells or merely changes how they use energy.

## Can it flag a problem before we get excited?

Our first question was whether 20 lab checks could catch unusually low readings. The initial and day-14 MTS readings in human stromal cells. Flag either below 70% of control. The 3 µM input for the gene comparison is a reference level. Individual treatment concentrations are unresolved. Do not infer an effect on bone formation or fractures. We counted a compound once even if it gave two warnings. A low value deserves investigation. It cannot by itself establish toxicity.

| What we measured | Result |
| --- | ---: |
| Compounds from 50 families | 79 |
| Warnings from 13 families | 13 |
| Eligible pairs with exactly one warning | 180 |
| Correctly ordered by paired ParticleGAN | 48.9% (31.7–67.1%) |
| Warnings expected from 20 random choices | 3.33 |
| Warnings found in 20 by paired ParticleGAN | **4** |
| Same test without the generated disease profile inputs | 3 |
| Without any CellGemma inputs | 1 |
| Starting model alone | 5 |
| Direct training to minimize squared error | 4 |
| [Earlier ParticleGAN search](CONTROLLERS.md) | 7 |

With a quarter, half and all of the training families, warning accuracy was 61.7% → 65.0% → 48.9%. Warnings in 20 went 4 → 6 → 4. The two individual full-data runs ordered 45.6%, 54.4% of pairs correctly. The paired model’s change in order relative to its starting model ranged from −29.3 to +5.9 percentage points. At 100 updates it found three warnings. We kept the planned 400 updates for the comparison.

We lack a product match for 18 of 20 choices. One exceeded the estimate and another lacked a known test level. The 3 µM used to compare predicted genes cannot establish actual exposure in these wells.

## What we learned about ParticleGAN

Both the [earlier search](CONTROLLER_PLAN.md) and this test use the same 16 input scores, including CellGemma predictions from the ParticleGAN 0.19.0 Unified v21 profile. The earlier model proposed weights. This time we used the release’s [paired example](https://github.com/HyperGAN/ParticleGAN/blob/v0.19.0/examples/e22_routed_paired.py) to learn a correction to a simple linear prediction of **both lab readings for the same drug**. We also trained directly on prediction error using the same model size and budget. A separate model started without the linear predictions. We left entire chemical families out, used other training families to check proposed changes and used only fitting rows for the initial model. The comparison labelled “Ridge with guard” also fits those extra families.

* **Does the fitting code work on a known answer?** On 128 unseen artificial inputs it reduced error to 8.2% and 8.5% of the zero baseline. Shuffling the target rows gave about 110% and 112%. All 64 paired runs reported gradients on all 16 particles at every update and 1,984 total accepted moves. The 24 squared-error runs bring this to 88 fits. They add no independent biological measurements.
* **How close were the two lab predictions?** The model’s root mean squared error was 0.770. Predicting the middle of the training ranks scored 0.595. Lower is better. These units are percentiles rescaled to [−1, 1]. A good order need not give accurate lab values.
* **Can we credit the new step?** No. The comparison needed a reliable improvement in order and two additional warnings in 20. The 95% ranges use 10,000 resamples of whole families within each held group, with predictions fixed. We compare different families in the same group and give ties half credit. The pairs share drugs. The intervals omit fitting uncertainty. We already knew the earlier results and used these data to develop the methods. A new assay would have to confirm a gain.

## Check the numbers

20 December 2026 · [Rules before fitting](https://github.com/difflabai/osteoporosis-perturb-gan/blob/4f6bdf8314ca4a09173ddfca1dd6922d1da424de/research/treatment/current_v17/PAIRED_PLAN.md) · [Predictions before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/tree/859b9f0d49adf96daa2a59782d497c421617c0b7/research/treatment/current_v17/paired) · [Warning scores](paired/warnings_summary.csv) · [20 choices per method and exposure checks](paired/warnings_result.csv.gz) · [Group counts](paired/warnings_groups.csv) · [Decision](paired/warnings_decision.json) · [Paired errors](paired/errors.csv) · [Training](paired/training.csv) · [Known answer and shuffle](paired/synthetic.json)

Use the [warning study setup](WARNINGS.md) here and point PG at the [ParticleGAN v0.19.0 checkout](https://github.com/HyperGAN/ParticleGAN/tree/v0.19.0). The package and example file are checked separately. The second command reads the saved fits. Add `--refit` to verify all 88 by training again.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B paired_check.py --check
python -B paired_fit.py --check
python -B paired_eval.py --check
python -B paired_chart.py --check
python -B -m unittest test_paired
```
