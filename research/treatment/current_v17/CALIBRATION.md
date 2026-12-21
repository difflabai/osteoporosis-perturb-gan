# Did training on real drug measurements improve the shortlist?

**The model learned something about the drugs, but couldn’t pick a winner.** Training on more blood measurements improved drug matching from 52% to 60%. Chemical structure alone reached 63%. None of 121 drugs passed all the checks in three donors. This test can’t tell us which drug would prevent a fracture.

![None of 121 drugs passed in all three donors. The model matched 60% of drug pairs, chemistry 63% and lab repeats 84%.](../../../docs/calibration.svg)

## What is worth following up?

**This blood test cannot choose a fracture treatment.** All 121 compounds failed at least one check. Even perfect knowledge of these outcomes would produce zero complete passes in ten. Measuring how well the model recognizes the response still tells us whether there is drug information in the data.

| Material at 1 µM | Rank in block | Donors above RNA noise | Passed plate check | Lowest cell share vs control |
| --- | ---: | ---: | ---: | ---: |
| Raloxifene | 15 of 55 | 0 of 3 | 1 of 3 | 75% |
| Azacitidine | 17 of 66 | 0 of 3 | 2 of 3 | 98% |
| Pitavastatin calcium | 41 of 66 | 1 of 3 | 2 of 3 | 49% |

**Pitavastatin calcium** looks better on average than in its weakest donor. It fails the cell-share check in two people. Relative share can change when other cells change. It cannot tell us how many cells survived. We kept the material label and did not assign a blood limit from a different preparation. The recorded estimate for **azacitidine** covers the nominal level but neither it nor **raloxifene** clears the RNA margin in any donor. For raloxifene that level exceeds the recorded free blood estimate by more than four orders of magnitude.

We would use [bone-forming cells](FORMATION.md) to ask a different question about function and the [actual fracture comparisons](../donor_check/FRACTURES.md) to judge patient benefit. A negative proxy in three people cannot overrule a fracture trial.

## Can a model learn to recognize a drug?

We asked two different questions. If we can follow up only ten choices, how many pass the RNA test? And if someone removes the labels on two measurements, can we match each to the right drug? A real repeat can answer the second question, but it already uses a lab result. Guessing gets 50% right.

We used [GSE279945](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE279945) at 1 µM with [the same three donors](BLOOD_DRUGS.md) in both blocks. For a pass, all three had to move past solvent noise in myeloid cells, beat the plate background and keep at least 80% of the control cell share. The repeat check compares one person to the average of the other two, rotating through all three. Drug positions repeat across donors. This checks new compounds in familiar donors. It cannot estimate performance in a new patient.

| Method | RNA passes in ten | Correct matches |
| --- | ---: | ---: |
| Chemistry + both networks | 0 | 59.9% |
| Chemistry alone | 0 | 63.0% |
| Chemistry + CellGemma on assay controls | 0 | 59.8% |
| Use measured tissue in place of ParticleGAN | 0 | 58.9% |
| Use compressed tissue in place of ParticleGAN | 0 | 59.6% |
| Both networks with assay controls, no fitting | 0 | 55.5% |
| Both networks without assay controls or fitting | 0 | 53.9% |
| Three chemically similar drugs | 0 | 52.9% |
| A second measurement | — | 83.8% |

We matched 3,626 pairs from different chemical families in the same block at the same concentration. The same drug appears in many pairs. We weighted the two blocks equally. The combined model scored **56.4% and 63.5%** in the two blocks. Its difference from chemistry was −3.1 percentage points (95% interval −9.9 to +3.5).

| Training families used | Combined passes | Chemistry passes | Combined matching | Chemistry matching |
| --- | ---: | ---: | ---: | ---: |
| Quarter | 0 | 0 | 52.4% | 57.4% |
| Half | 0 | 0 | 58.4% | 59.1% |
| All | 0 | 0 | 59.9% | 63.0% |

The model and chemistry shared **1 of ten** choices. On the rest, our model found 0 passes and chemistry found 0. With zero passes there is no useful range of possible gains under resampling. The [decision rule](CALIBRATION_PLAN.md) required at least two extra passes with support across blocks and alternative inputs. Neither test met its rule. Intervals use 10,000 random weightings of whole chemical families on fixed lists and predictions. They omit uncertainty from fitting, donor choice and other studies.

## What changed and what stayed fixed?

Following [Google’s caution about using one readout across experiments](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/README.md#5-choosing-an-expressiondecoder), we learned a small mapping from the existing drug predictions to measured changes across 7,818 genes. [ParticleGAN 0.19.0](LABELS.md) supplied the starting tissue pattern alongside untreated cells from the assay. We subtracted CellGemma’s blank prediction from each drug prediction. The main method gave equal weight to chemical similarity and similarity of those predictions. We fitted a separate ridge regression with the same penalty each time. Both networks stayed fixed.

| Test block | Rows to predict | Training rows in the other block | Training families |
| --- | ---: | ---: | ---: |
| Block 1 | 55 | 65 | 62 |
| Block 2 | 66 | 54 | 54 |

We removed training families related to any test drug, learned on the remaining examples and reversed the roles of the two blocks. We chose five in each. These were known experiments. We [recorded the rules](https://github.com/difflabai/osteoporosis-perturb-gan/commit/a8b8bf63f91aa77a9164467e8fc6064d021efa1a) before fitting, then published [all lists](https://github.com/difflabai/osteoporosis-perturb-gan/tree/c8388d52e1fa388cb39c1b6063443c5c1bc04139/research/treatment/current_v17/calibration) before scoring them. Any overlap with the networks’ original training data is unknown.

**Separate growth check.** In the [A549 imaging study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10246468/) we matched 63 of 121 tests by full parent structure and nearby level, with at least two image wells. **25** had median counts below 80% of background at 48 hours. We checked [material identifiers](../image_counts/PLAN.md) and used the nearest amount between 0.8 and 1.25 times the test level. Counts in a lung cancer line can reflect slower growth or cell loss. They cannot establish safety or toxicity in the target cells. Missing matches give no reassurance.

## Reproduce the comparison

21 December 2026 · [Plan](CALIBRATION_PLAN.md) · [Split membership](calibration/splits.csv) · [Inputs and structures](calibration/roster.csv) · [All picks](calibration/picks.csv.gz) · [Checks by drug](calibration/labels.csv) · [Results](calibration/summary.csv) · [Matching](calibration/recognition.csv) · [Paired changes](calibration/paired.csv) · [Image levels](calibration/image_matches.csv) · [Decision](calibration/decision.json)

Use the [project packages](../requirements.txt) and the [OP3 setup](BLOOD_DRUGS.md) with BLOOD_CACHE set to the directory built by blood_vehicle.py. From this directory, with the original three checkouts available and LUNG, BONE and NEURON pointing at their roots, run

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -Bu calibration_fit.py "$BLOOD_CACHE" --check
python -Bu calibration_eval.py "$BLOOD_CACHE" --check
python -B calibration_images.py --check
python -B -W ignore::DeprecationWarning -m unittest test_calibration test_calibration_eval
```

The replay reads the frozen model predictions on CPU. See [numerical checks](calibration/hashes.csv), [model file hashes](calibration/lock.json) and [grading file hashes](calibration/evaluation.json).
