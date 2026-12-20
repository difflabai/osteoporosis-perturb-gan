# Can we spot a misleading bone cell result?

**ParticleGAN found seven of 13 low metabolic readings in 20 checks.** The best rule we started with found six. Regression found three. We would test the combined score in another lab before using it to choose which compounds deserve a closer look.

![Bone cell metabolism. ParticleGAN found seven warnings in 20 choices, the best starting rule six, regression three, the equal average zero and regression on lab and chemical scores four.](../../../docs/cell-warnings.svg)

A high reading for a marker of bone formation can coincide with an unusually low reading for cell activity. We looked for the latter in an [experiment with human stromal cells](../morphology/README.md). The warning was an MTS reading below 70% of untreated control at either the start of differentiation or day 14. A low MTS reading cannot by itself tell us how many cells survived or whether bones got stronger.

**Four of those seven had an above-control formation marker.** Tenovin-6, bromosporine, CAY10603 and chidamide showed day-14 metabolic activity of about 31%, 65%, 66% and 63% of control. The other three had no readable formation result. All seven still had low metabolic activity after allowing two pixels of reading error in both the drug and control bars.

**What to do next.** Keep both metabolic checks. Before advancing a candidate, verify its test concentration and measure viable cell number and mineral deposition across donors at a plausible active exposure. A marker increase does not demonstrate fracture prevention.

[All 20 choices for each rule](warnings/choices.csv) · [All compounds and readings](warnings/outcomes.csv) · [Original screen](../wider_tests/README.md) · [Human stromal cell screen](https://doi.org/10.1038/s41598-018-34511-7)

## What did the extra data buy?

We started with **79 compounds from 50 chemical families**. The images added a measurement for **14** compounds with no close RNA measurement. Requiring all three kinds of measurements would leave only **5**. We kept every compound and recorded each gap. A blank tells us that an input is missing.

| Information from a separate experiment | Compounds | With a warning in our test |
|---|---:|---:|
| RNA within a factor of two of the reference level | 37 | 6 |
| Cell images from JUMP | 34 | 3 |
| A549 counts at two levels | 7 | 1 |
| All three | 5 | 1 |
| At least one | 51 | 6 |
| None | 28 | 7 |

Only full recorded structure matches count. Another 16 records had a unique match on how the atoms connect, but we could not verify the full structure match for JUMP. The same 3D structure, formulation and exposure in two experiments are never guaranteed. [Check each match](warnings/inputs/coverage.csv) · [Count the gaps](warnings/coverage.csv)

## What did ParticleGAN add?

We let [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) propose combinations of 16 scores. They came from chemistry, measured RNA, cell images and [Google’s CellGemma with four different starting profiles](CONTEXT.md). ParticleGAN supplied one of those profiles as well. We kept related compounds together, taught the model with three groups, and asked it to choose five tests in a fourth, unseen group. Each of four groups took its turn. We were looking for **warnings**, so finding more is better. In the shared [score table](../../rounds/2026-12-20-cell-warnings/round.json), “pass” means the model caught a warning.

**Found** counts warnings in 20 choices. **Missed** counts warnings outside those choices. **Ordered correctly** asks how often a warning ranked above a clear reading for a drug from a different family in the same group. A coin flip averages 50%. The 95% ranges come from resampling entire chemical families. They describe a fixed set of predictions in this screen.

| Method | Found | Missed | Ordered correctly | 95% range |
|---|---:|---:|---:|---:|
| ParticleGAN, combined | 7 | 6 | 76.1% | 58.0%–91.4% |
| ParticleGAN, run 1 | 5 | 8 | 68.3% | 48.7%–86.2% |
| ParticleGAN, run 2 | 5 | 8 | 68.9% | 44.9%–88.4% |
| Best starting rule | 6 | 7 | 75.6% | 58.2%–89.8% |
| Average of 24 examples | 6 | 7 | 72.8% | 55.3%–88.3% |
| 24 more random rules | 3 | 10 | 57.2% | 36.1%–78.0% |
| 24 small variations | 6 | 7 | 75.6% | 58.7%–89.6% |
| Regression | 3 | 10 | 55.6% | 35.7%–76.3% |
| Average of 16 inputs | 0 | 13 | 22.2% | 9.7%–37.4% |
| Average of lab inputs | 1 | 12 | 43.9% | 23.9%–64.6% |
| Regression on lab and chemistry | 4 | 9 | 58.1% | 35.8%–79.5% |
| Availability alone | 3 | 10 | 42.8% | 22.8%–61.8% |
| Shuffled training labels | 3 | 10 | 53.3% | 35.8%–71.4% |

Lab and chemistry fits regression to the chemical and measured inputs, leaving out all CellGemma scores. The starting rule was the best of 64 random candidates in training. We kept 24 examples, trained for 1,200 updates per run and selected among 24 new proposals using training scores only. The main rule combines the two selected sets of weights. All 24 fits finished across two seeds, four groups and three sizes.

* **The one extra warning was valproic acid.** It had an initial reading around 55% of control. The lab did not provide its individual test concentration or a formation result. The RNA comparison used 3 µM from a different study as a reference. We cannot infer the amount that reached cells here. The two lists shared 15 choices.
* Suramin was close enough to 70% to change the total from 13 warnings to 12 when we shifted [both bars](../morphology/readings.csv) toward a higher reading. The seven found stayed the same. Using only day 14, the model found six of ten. Four of eight remained when we required a formation result.
* The result depended on training size. At half the available families, ParticleGAN found two warnings, compared with seven at full size. Both individual seeds found five at full size. The combination beat regression by 20.6 percentage points on pairs (95% interval +3.3 to +40.1). Against the best starting rule the gain was just 0.6 points (−10.1 to +11.4).
* Removing CellGemma **after** choosing the weights cut seven to four. Removing only its two generated-profile inputs cut seven to five. Dropping all six lab inputs still found seven. This does not tell us what a new fit without those inputs could learn.
* **The other question remains open.** Scriptaid had low alkaline phosphatase and adequate MTS. A predicted warning would have been wrong for MTS. The [earlier formation test](CONTEXT.md) used another target.

**How much did training size matter?** With a quarter, half and all of the available training families, the combined score ordered 48.9%, 41.1% and 76.1% of pairs correctly, respectively. Giving each family equal weight within each class produced 75.2% with all the training families. Leaving the biggest family out of scoring gave 78.4%.

These are known historical outcomes. We compared 180 pairs, with many uses of each compound. Only 13 families had warnings. This cannot establish performance in a new lab. Late checks on [different definitions](warnings/sensitivity.csv) and [removing inputs after fitting](warnings/removed.csv) are exploratory. Here earlier target means a low formation marker. We have no later confirmation study for these warnings.

[All 33 methods and paired differences](warnings/summary.csv) · [Each held group](warnings/folds.csv) · [Predictions](warnings/predictions.csv.gz) · [Weights](warnings/weights.csv) · [All fits](warnings/fits) · [Alternative readings](warnings/alternate_calls.csv)

## Reproduce the comparison

[First plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/f04b70debb260bcc4ba13b7c35b9517efaf16381) · [Four-group amendment and inputs](https://github.com/difflabai/osteoporosis-perturb-gan/commit/c344376890032b6b3814f3517a6f5446734d7784) · [Predictions frozen before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/commit/120e69898c9bd3e876c675ffeae833b149cac23d) · [Complete plan](WARNING_PLAN.md)

The five-group split put 345 neuron compounds from one family in an otherwise empty group. We changed to four before fitting in any disease. Each training row gets its base predictions from other training groups. For a second stage, we convert these out-of-group scores to ranks using the training distribution. A missing score gets the midpoint. The model cannot use an outcome from a held family. The public source files and upstream normalization can share lab batches. Scores measure transfer across drug families in these experiments.

Use Python 3.11, the [treatment requirements](../requirements.txt) and the [COPD source tree](https://github.com/difflabai/copd-perturb-gan/tree/ebc8219e0aaecc598ec771888647b91d9ce4accb/research/treatment) for the common proposal and chemistry code. Set LUNG to the absolute path of that repository. Run in this directory with assertions enabled.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B warning_fit.py --check
python -B warning_eval.py --check
python -B warning_sensitivity.py --check
python -B warning_chart.py --check
python -B -m unittest test_warning_model test_warning_scores
```

For fresh optimization, use `python -B warning_fit.py --check --refit`. To re-extract the images, set IM to the [A549 archive directory](../image_counts/REPLAY.md) including the original archive and JUMP to the directory with the three [JUMP inputs](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/morphology/INPUTS.md). Run `python -B warning_sources.py "$JUMP" --check`. [JUMP Cell Painting](https://broadinstitute.github.io/jump_hub/howto/notebooks/11_retrieve_profiles.html) supplied the profiles. [LINCS Cell Painting](https://github.com/broadinstitute/lincs-cell-painting) supplied the counts. The committed derived data suffice for fitting and evaluation.
