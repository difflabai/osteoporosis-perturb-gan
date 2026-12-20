# Can we spot a misleading change in bone cells?

**Yes, often enough to prioritize a second check.** In a test of 1,139 compounds, a simple model using measured RNA found 16 low cell activity readings in its first 20 choices. ParticleGAN found seven. Random choices would find about one. The best result came from a comparison of many methods and needs a fresh test.

A drug can change a bone marker because there are fewer active cells left. We want to catch that before we spend effort on a treatment lead. This screen cannot tell us which medicine protects against fractures or whether a drug is safe for a person.

![In the same bone assay with chemical families held out, regression on all inputs got 11 warnings, six lab scores averaged got 8, ParticleGAN and its starting winner 7, RNA regression 16.](../../../docs/osteoblasts.svg)

## What finally made comparison possible?

**We used the control cells from a much larger study.** [Parrales and colleagues](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0194224) measured a human osteoblast line alongside cancer cells. We used the [whole first sheet](https://doi.org/10.1371/journal.pone.0194224.s001) and checked it against the sorted copy. We counted 2,214 named positions and linked 2,082 to 1,414 parent structures. Some links rely on names or on removing salts. A name match cannot establish what was in the vial. [All mappings](osteoblasts/mapping.csv)

Only **four** parents also appeared in the earlier 79-compound study. Three changed warning status. The assays, cells, timing and concentrations differ. For example, gemcitabine had 63% inhibition at one position and 6% at another in the new study. We excluded the four overlaps and 271 relatives. That left 1,139 compounds in 608 chemical families. The earlier study supplied 79 training examples whichever way we counted the wells.

Here a warning means the ATP reading in hFOB 1.19 cells fell by more than 30% after 48 hours at 2.5 µM, at least once. That happened for **48 compounds in 25 families**. Of those, 39 exceeded 50%. Of 442 compounds with repeated positions, seven disagreed on the warning. Metabolism, cell number and interference with the test can all change this reading. [Source wells](osteoblasts/plates.csv) · [Four overlaps](osteoblasts/same.csv) · [Coverage](osteoblasts/coverage.csv)

## Three ways to use the new data

**1. Would our old result travel?** We locked the predictions before counting the new warnings. The strongest reversal we saw in the [small study](REPEATS.md) did poorly here. Training the search on the old stromal cell test found **one in 20** on the new plates (44% of warning versus non-warning pairs ordered correctly, 95% range 33–55%). Combining six lab scores by averaging found **13 in 20** from eight families (78%, 69–86%). A single cell count at 3.33 µM found 11. This comparison spent all 20 places on one ranked list. [Plan](OSTEOBLAST_PLAN.md) · [Locked scores](osteoblasts/lock.json) · [All methods](osteoblasts/summary.csv)

**2. Can other cells fill the gaps?** We matched 587 compounds in these plates to both the airway and neuron tests by full chemical identifier. They include 14 bone warnings from just seven families. We asked which existing result would help us catch a warning.

| Existing reading at 5 µM | Flagged | Also low in bone | Flagged without a matching bone warning | Bone warnings in first 20 |
|---|---:|---:|---:|---:|
| Low energy in neurons | 65 | 12 | 53 | 5 |
| Low growth in airways | 23 | 2 | 21 | 1 |

The neuron reading ordered 91% of pairs correctly (68–99%). The ParticleGAN search trained on other cells got 42% (15–74%) and one hit in 20. Too few families met our minimum for a conclusion. For 521 of the 587 we lacked an active exposure estimate. None of the eight within the lower estimate at 5 µM had a bone warning. Do not transfer these concentrations to people. [Plan and cutoffs](TRANSFER_PLAN.md) · [Results](transfer/summary.csv) · [Exposure](transfer/exposure.csv)

**3. What if training and test measure the same thing?** We already knew the bone outcomes by this point. To diagnose what was learnable, we split the 608 families into four groups. For each group we trained on the others and picked five. No close relative crossed the split under our grouping rule. This is internal validation on the same assay. The first two checks also reuse some of the same data.

| What we used to rank compounds | Correct order | Warnings in 20 | Warning families found |
|---|---:|---:|---:|
| Availability of measurements alone | 68% | 1 | 1 |
| Average of six lab scores | 69% | 8 | 6 |
| Best starting rule | 76% | 7 | 5 |
| ParticleGAN search | 78% | 7 | 5 |
| Regression on all inputs | 80% | 11 | 7 |
| Regression on measured RNA | 67% | 16 | 9 |

**Why the last two columns matter.** Overall order and making a short list are different skills. The RNA model concentrated 16 warnings in 20 places even though it had a nearby measurement for just 539 drugs, 39 at exactly 2.5 µM. Fourteen of the 16 exceeded the stricter 50% threshold. It can still miss the 24 warnings without a matching RNA measurement. Images and counts covered another 191 compounds and missed 409 across all three data types. We kept missing inputs neutral and compared against availability alone. [Selections and names](within/results.csv.gz) · [Ranking results](within/summary.csv)

## What did ParticleGAN add?

We computed 4,560 [CellGemma](CONTEXT.md) prompts including blanks, using four views of the bone cells at the same compound level. The [16 inputs](WITHIN_PLAN.md) combine chemistry, cell images, counts, expression and model predictions. We used ParticleGAN 0.19.0 Unified v21 to learn combinations from the top 24 of 64 starts, for 1,200 steps per seed. We tested mixtures that keep the direction of each warning, and a version that can reverse it.

* With a quarter, half and all training families the mixture search found **5, 7 and 7** warnings. The proposals beat the starting rule during training in five of eight full runs. On held compounds both seeds found seven, tying the starting rule. Allowing reversed weights found eight.
* The main search’s 78% ordering had a 95% range of 66–87%. The gain over the lab average ranged from −3 to +20 percentage points. Removing one plate at a time gave 75–83% and removing one warning family at a time gave 76–80%. Intervals resample entire families 10,000 times with fixed scores.
* Dropping the generated cell view found ten in 20. Dropping all CellGemma inputs found six. We have no clear advantage for either component. [Training](within/training.csv) · [Sensitivity checks](within/sensitivity.csv.gz) · [Decision](within/decision.json)

**Next decision.** Keep the RNA prediction and measured counts as comparison methods for a new lab. For a promising bone marker change, check actual cell number and mineral deposition at a realistic active exposure before inferring that bone formation is preserved. Keep the [original drug decisions](../../../README.md) unchanged.

## Reproduce the checks

Use the [earlier warning setup](WARNINGS.md) including the pinned CellGemma snapshot (GEMMA), the LINCS image archive directory (IM) and the JUMP inputs (JUMP). Set OH to the folder with the [PLOS S1 workbook](https://doi.org/10.1371/journal.pone.0194224.s001) named `pone.0194224.s001.xlsx`. The saved features and checkpoints support offline replay of the fit and evaluation commands. From this directory run

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B osteoblast_data.py "$OH" --check
python -B osteoblast_forward.py "$GEMMA" --check
python -B osteoblast_inputs.py all --jump "$JUMP" --check
python -B transfer_data.py --check
for task in osteoblast transfer within
do
    python -B "${task}_fit.py" --check
    python -B "${task}_eval.py" "$OH" --check
done
python -B osteoblast_chart.py --check
python -B -m unittest test_mixtures
```

For fresh optimization add `--refit` to the fit commands. The [first](osteoblasts/lock.json), [cross-cell](transfer/lock.json) and [same-assay](within/lock.json) records identify each ranking before evaluation.
