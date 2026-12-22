# Checking the contribution of the molecule

22 December 2026 · [What we found](MOLECULE_FORECAST.md) · [Prespecified comparison](https://github.com/difflabai/osteoporosis-perturb-gan/blob/7b06d4ee83758fcec3e91b5d067749232d1a4217/research/treatment/current_v17/MOLECULE_FORECAST_PLAN.md) · [Saved forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/blob/5ed557c6a4c1002b9a55012537069eaba511a0f1/research/treatment/current_v17/molecule_forecast/forecasts.csv)

## What was measured?

We used treatment differences in total hip density change at about two years and the negative log odds ratio for a new spine fracture on imaging. The [SABRE source](https://doi.org/10.1002/jbmr.4433) includes points reconstructed from a figure. Some fractures may occur before the density measurement. This asks how well trial results travel across drugs. It cannot predict the outcome of a person starting treatment. See [extraction details](../fractures/PROTOCOL.md).

Of 14 comparisons of 11 drugs, 12 comparisons of nine drugs had both a matched outcome and a molecular score. Teriparatide and denosumab were [absent](molecule_forecast/unmatched.csv). The test groups were bisphosphonates, selective estrogen receptor modulators and one cathepsin K inhibitor. Two groups had four drugs each. One had a single drug. Training with half the drugs left only three or four.

## What worked?

Mean absolute error on the log odds scale. Lower is better. Each drug counts once, even when several trials were available.

| Clinical and model inputs | Error |
|---|---:|
| Hip density alone, straight line | 0.152 |
| Similar measured trials by hip density | 0.153 |
| Hip density alone, ParticleGAN | 0.174 |
| Add CellGemma with generated tissue | 0.185 |
| Add CellGemma with measured tissue | 0.207 |
| Add CellGemma with compressed tissue | 0.210 |
| Shuffle score assignments among training drugs | 0.218 |
| Expect no benefit | 0.608 |

Compared with a line, the main model was better for three drugs and worse for six. The error difference was +0.032 (95% family resampling range −0.110 to +0.114). The two runs each lost to the line. Leaving out the bisphosphonate family in scoring reversed the result. Compared with the model using measured tissue the difference was −0.023 (−0.054 to −0.002). None of this establishes transfer to a new class with only three groups.

Training the combined model reduced error from 0.606 at initialization to 0.332 at 750 steps, 0.202 at 1,500 and 0.185 at 3,000. At the last step the two seeds gave 0.171 and 0.198 separately. Average signed error was −0.090. Training on half as many drugs gave 0.320. A score or scan exceeded the training range in 3 of 12 cases.

Adding training noise helped with hip density alone (0.158) and hurt the combined estimate (0.202). Fitting a straight line to generated clinical data gave 0.147. That is a small exploratory improvement over the line through real trials. It falls short of 10%. Fitting a line to the generated observations with the molecular score gave 0.225. Four of the 13 required comparisons passed. Neither the alternative calculation nor a favorable comparison against another molecular model replaces the planned test.

The HORIZON entry has reported odds ratio 0.32 and negative log ratio 1.139. For [each estimate](molecule_forecast/errors.csv) we calculated the percentage reduction in odds as 100 × (1 − exp(−estimate)). We rounded only for display.

## How we linked the two models

The [input panel](molecule_forecast/queries.csv) contains 12 comparisons of nine drugs in three classes. Previous publications, clinical results and earlier errors were known. We committed the analysis plan, kept all studies of each drug family out of its fit and saved all predictions before scoring. This is a retrospective check. An omitted family during scoring uses the same trained models. Folds share training data.

1. **Ask for a drug response.** Use [the original tissue profiles](RELEASE.md), reproduced with ParticleGAN 0.19.1 and the Unified v21 settings. We used the existing two-position scores from Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b) at 0.1 µM toward formation and away from breakdown with equal weight. See the [two-tissue comparison](HIP_FORECAST.md). These nominal inputs tell us nothing about dose in patients. The score could reflect an adaptive response, drug recognition or noise. Previous knowledge in a pretrained model cannot be excluded.
2. **Learn the relationship to patient results.** Use [ParticleGAN 0.19.1](https://pypi.org/project/particlegan/0.19.1/) with the [Alzheimer’s Unified v17 settings](../formulation.active.json) for each new fit. Learn a joint distribution of the clinical measurement, the molecular score and the outcome, with one total vote per drug. For comparison remove the molecular coordinate. Fit preprocessing inside each training group. Center scores using the mean across training drugs. Include each training example and its sign reversal with equal weights. The held family’s outcome never enters the fit. The model sees no names or family labels in this step.
3. **Make a forecast.** Draw 4,096 examples per run and average the nearby outcomes at the observed inputs. Reverse the inputs and subtract that forecast from the original, then divide by two. Average the two seeds. Generated examples do not increase the number of drugs or trial participants. Repeat with a line fitted to the generated examples. Also fit simple rules directly on the observed training data. Rotation assigns the next training drug’s score in sorted order while leaving held inputs unchanged.
4. **Check the claim.** Average absolute error across comparisons within drug, then equally across drugs. Require at least 10% lower average error than each required control, better results with each seed, better results after dropping any one family from scoring and a negative upper limit for the difference over 10,000 resamples of whole families. This last range describes variability in this sample. See [every contrast](molecule_forecast/comparisons.csv) and [the final decision](molecule_forecast/evaluation.json).

[Training groups](molecule_forecast/training.csv) · [54 runs](molecule_forecast/runs.csv) · [All predictions by seed](molecule_forecast/individual.csv) · [Learning curves and bias](molecule_forecast/scores.csv) · [Drug errors](molecule_forecast/by_drug.csv) · [Gaps](molecule_forecast/gaps.csv) · [Remove a family](molecule_forecast/removals.csv) · [Coverage](molecule_forecast/support.csv) · [Spread and correlations](molecule_forecast/covariance.csv)

## Replay

Start in this directory using Python 3.11, the same dependencies and the verified wheel from the [release instructions](RELEASE.md). Set WHEEL to the published wheel path. The default prediction command replays the saved states without training. Run the final two commands only for a new fit, setting MODELS to an empty directory outside this checkout.

```sh
export PYTHONPATH=..:../trial_effects PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B molecule_data.py --check
python -B molecule_predict.py --wheel "$WHEEL"
python -B molecule_eval.py --check
python -B -m unittest test_molecule_forecast

python -B molecule_fit.py --wheel "$WHEEL" --root "$MODELS" --fit $(seq 0 53)
python -B molecule_predict.py --wheel "$WHEEL" --root "$MODELS"
```
