# Did ParticleGAN learn to make better picks from its own results?

[What happened when we allowed negative weights?](SIGNED.md)

**Four rounds still gave six complete bone test results in 20.** ParticleGAN kept the same 20 compounds. A simpler rule that ranked each compound by its least promising test found nine passes. No medicine on our lists made the 20.

![Six of 20 passed after either one or four rounds. Ranking by the weakest predicted test gave nine passes.](../../../docs/iteration.svg)

**Why did so little change?** With only positive weights, 39 of the 100 passes could never enter a top five. Other compounds beat them on every input. [What limited the search?](CHOICE.md)

**The latest release fixed the crash and kept all 20 picks.** With every training family available, 6 passed all three bone lab tests. A simpler rule found 9. [Check the ParticleGAN 0.19.1 replay](RIDGE.md)

## What passed?

Nineteen of 20 changed the [bone target signal](https://pubchem.ncbi.nlm.nih.gov/bioassay/624132). Among those 19, seven failed only the [cell health check](https://pubchem.ncbi.nlm.nih.gov/bioassay/624134), three failed only the [comparison test](https://pubchem.ncbi.nlm.nih.gov/bioassay/624133) and three failed both controls. The remaining six passed. Three also passed the revised first screen, none the original first screen.

Some compounds moved up or down, but all four rounds chose the same 20. **A stronger signal alone would miss why 13 compounds dropped out.**

Of seven matches to an earlier list or phase 4 record, only cortisone acetate passed the later tests. It was outside our 20. This screen cannot tell us whether a treatment makes bone stronger or prevents a fracture. [See outcomes in people](EVERYDAY.md).

## What the extra rounds bought us

We started with 1,476 compounds in 857 families. There were 100 passes and one unclear outcome. Splitting by chemical family gave us four separate groups to predict. With just five places per group, random picks would average 1.36 passes in 20. These are lab tests we already knew about when planning this retrospective comparison. The model could only use later outcomes from other families during training. We [saved the choices](https://github.com/difflabai/osteoporosis-perturb-gan/blob/56f77663babb588870369cf2d1c114aa29dbc663/research/treatment/current_v17/iteration/choices.csv.gz) before grading them.

We gave ParticleGAN 24 good examples of how to weight 16 predictions. Each round, it proposed new weights and we kept the best 24 old or new examples on the training data. We repeated this four times. A separate run used the same number of proposals but always trained on the first 24 examples.

**10 of 32 training runs raised the score. Only 4 raised the number of passes selected in training.** Better ordering below the cutoff could raise a score without improving the first five. We averaged the two winning weight vectors before choosing five compounds for each held group. Of the 20 first-round picks, 20 remained after four rounds.

| Round | New examples retained across 8 runs | Runs with more training passes | Picks replaced since prior round | Held passes |
| --- | ---: | ---: | ---: | ---: |
| 1 | 90 / 192 | 2 / 8 | 0 | 6 / 20 |
| 2 | 90 / 192 | 1 / 8 | 0 | 6 / 20 |
| 3 | 80 / 192 | 1 / 8 | 0 | 6 / 20 |
| 4 | 85 / 192 | 0 / 8 | 0 | 6 / 20 |

Round one is compared with the best starting rule. The eight runs use two seeds for each of four held groups. Reusing data increases the number of computer runs only. Each family is held out once.

## Could we do as well more simply?

The ordinary forest trained to predict a complete pass got two. A forest that predicted each check separately and ranked the compounds by the lowest of their chances got nine, across seven families. That suggests a useful comparison for another screen with several controls. The uncertainty in the difference still spans zero.

| How we chose 20 | Passed | Unclear | Families with a pass | Correct order¹ |
| --- | ---: | ---: | ---: | ---: |
| Starting rule | 6 | 0 | 5 | 66.5% |
| Round 1 | 6 | 0 | 5 | 66.8% |
| Round 2 | 6 | 0 | 5 | 66.6% |
| Round 3 | 6 | 0 | 5 | 66.8% |
| Round 4 | 6 | 0 | 5 | 66.8% |
| Four rounds, no feedback | 6 | 0 | 5 | 66.8% |
| Random weights | 6 | 0 | 5 | 66.8% |
| Small steps | 5 | 0 | 4 | 66.3% |
| Matched spread | 5 | 0 | 4 | 67.2% |
| Original random forest | 2 | 0 | 2 | 59.3% |
| Forest for a complete pass | 2 | 0 | 2 | 59.1% |
| Forest by weakest test | 9 | 0 | 7 | 64.5% |
| Earlier search | 3 | 0 | 3 | 51.0% |
| Earlier 16-input search | 6 | 0 | 5 | 66.5% |
| Shuffled training | 2 | 0 | 2 | 48.8% |
| Seed 22 | 6 | 0 | 5 | 66.1% |
| Seed 251 | 6 | 0 | 5 | 66.7% |

¹ How often a confirmed pass outranked a confirmed failure in another family in the same group, giving half credit for ties. An unclear result earns no pass and stays separate from failures. A family can contribute more than one compound.

**Decision.** Do not promote feedback. It had to gain at least two passes without losing passing families, with a positive lower uncertainty limit and a positive gain even if all unresolved comparisons went against it. It met 0 of 15 [required comparisons](iteration/tests.csv). For the difference in passes between four rounds and one, the middle 95% of 10,000 paired family resamples ran from −2 to +1. Against the weakest-test forest, the range was −7 to +1. These resamples reuse fixed rankings. They cannot tell us how much refitting new data would vary.

**Training size.** With one quarter, one half and all the available training families, the four rounds found 1 pass (0 unclear), 5 passes (0 unclear) and 6 passes (0 unclear), respectively. The same held groups are used each time. Excluding prior network matches left 6 passes. [All methods and subsets](iteration/orders.csv.gz) · [Every pick and outcome](iteration/chosen.csv.gz) · [All changes](iteration/changes.csv)

## Did a software failure explain the result?

**Every full-size run with the real training labels completed on [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0).** Five of 224 fits stopped. Three used a quarter of the families, one used half, and one used shuffled training labels. All completed after the repair. The order changed in one group at half size. The four-round rule kept the same 20 and the same pass count at every size.

We kept the original results above. A [separate diagnostic](PRECISION_PLAN.md) retried a failed matrix calculation in double precision. [Failure details](numerics/README.md) · [All 224 fits](iteration/precision/fits.csv) · [Graded diagnostic](iteration/precision/tests.csv) · [Proposed change for upstream review](https://github.com/HyperGAN/ParticleGAN/pull/760)

**Check with a known answer.** On one shared artificial problem, the right weights picked five correct examples out of five. Both our starting rule and feedback found four. Reversing the true weights found zero. Feedback still found three with shuffled training labels. Of 10,000 random mixtures, 145 found at least four and 1,002 found at least three. Positive weights can capture part of this artificial pattern by chance. [Control results](iteration/control/random.csv)

<details><summary>Reproduce this comparison</summary>

[Plan](ITERATION_PLAN.md) · [Input predictions](components/inputs.json) · [Weights before grading](https://github.com/difflabai/osteoporosis-perturb-gan/blob/56f77663babb588870369cf2d1c114aa29dbc663/research/treatment/current_v17/iteration/weights.csv.gz) · [Scoring code](iteration_eval.py) · [Training progress](iteration/progress.csv) · [Prior comparison](COMPONENT.md)

From this directory, set up [the three projects and the pinned environment](RECHECK_REPLAY.md). Use the released package for the main analysis. The checks use the saved generator draws with the recorded examples and seeds.

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES="" PYTHONHASHSEED=0
python -B iteration_fit.py --check
python -B iteration_control.py --check
python -B iteration_precision.py --check
python -B precision_probe.py --check
python -B iteration_eval.py --check
python -B iteration_chart.py --check
python -B -m unittest test_iteration test_iteration_chart
```

Use the [0.19.0 environment](../requirements-0.19.0.txt) for this archived experiment. Add `--refit` to the first two checks to retrain. For the diagnostic, add `--refit --wheel /path/to/particlegan-0.19.0-py3-none-any.whl` to the third check. It verifies the package, applies the [local patch](numerics/pg019-burg.diff) in a temporary copy and retrains only failed runs or those whose starting examples changed. There are 14 generator fits per training split because the feedback and fixed-example searches share the first round. Each fit uses 1,200 updates when it completes. The separate synthetic check uses no assay data.

</details>
