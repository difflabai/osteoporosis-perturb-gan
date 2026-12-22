# The result depends on which medicines train the model

[What happened to people](TARGET_FORECAST.md) · [Study design](TARGET_FORECAST_PLAN.md) · [All drug errors](target_forecast/per_drug.csv) · [New comparisons](target_forecast/added.csv)

**Teriparatide and denosumab closed the coverage gap.** Among the 11 drugs, our model was closer than a hip-density line for six. The models using measured and compressed tissue did slightly better overall. The apparent gain over the simple line depended heavily on odanacatib.

## Which comparisons did we gain?

| Available input | Trials | Drugs |
| --- | ---: | ---: |
| Structure for CellGemma | 12 | 9 |
| Gene target in the tissue profile | 14 | 11 |
| Both inputs | 12 | 9 |
| Either input | 14 | 11 |
| All [paired results](linked/pairs.csv) | 14 | 11 |

We could use PTH1R and TNFSF11 for the two new drugs. The target feature comes from the combined bone tissue profile. The structure comparison used the bone formation and breakdown profiles separately. We repeated 26 CellGemma inputs twice each, covering 12 structures and a blank in each tissue. Nine drugs overlap these comparisons. [Prompt checks](target_forecast/bone/diagnostics.csv)

The [drug list](target_forecast/drugs.csv) distinguishes recorded, added and missing targets. Across the three projects either method could reach **99 of 102** comparisons, up from 78 using structures. We never combined clinical outcomes across diseases. We still needed a measured result from the same trial to make each forecast.

## Did the new information help?

We knew the difference in percentage-point change in total hip bone density. We predicted minus the natural logarithm of the odds ratio for a new spine fracture on imaging. The figure converts a value y to 100 × (1 − exp(−y)) percent lower odds. [SABRE](../fractures/PROTOCOL.md) used hip measurements generally near 24 months and fracture results over study follow-up. Two estimates came from a graph. Fractures could precede the density reading.

We measured the absolute miss for each trial, averaged within each drug, then averaged over drugs. **Smaller is better.** Each row uses the same 14 target-covered comparisons, 11 medicines and 5 drug families.

| Final estimate | Mean error |
| --- | ---: |
| ParticleGAN with the target feature | 0.1108 |
| ParticleGAN with hip density alone | 0.1467 |
| ParticleGAN with the measured tissue feature | 0.1104 |
| ParticleGAN with compressed tissue | 0.1104 |
| ParticleGAN after shifting training features between drugs | 0.1544 |
| Actual trial data with the ParticleGAN tissue feature | 0.1239 |
| Straight line from hip density alone | 0.1275 |
| Average of trials with similar hip density results | 0.1892 |
| Predict no difference | 0.7168 |

On the **2 newly covered comparisons** the target model scored 0.0439, a straight clinical line 0.0433 and nearby studies 0.3625. On the **12 shared comparisons** its error was 0.1257 against 0.1663 for the CellGemma feature and 0.1523 for the same structure subset with the clinical input alone. Restricting the target evaluation to drugs without manual extensions gave 0.1095. [All controls and subsets](target_forecast/errors.csv)

**Decision.** The original model failed the [advancement checks](target_forecast/conditional.csv). It needed a 10% reduction in error against every primary control, an advantage for both starts, after every family omission, on new drugs and without manual extensions. It also had to finish the fits. The two individual errors were 0.1077 and 0.1247. [By start](target_forecast/by_seed.csv) · [Omit one family from scoring](target_forecast/omissions.csv)

We held teriparatide and denosumab out together with odanacatib. The [extra denosumab comparison](OUTSIDE.md) in men used the same held family. Its hip difference was larger than any in the training fold. Its results appear only in the outside panel. We excluded it from every internal score.

## How the networks connect

1. [ParticleGAN 0.19.1](RELEASE.md) with the [Unified v17 settings](FORMULATION_CHECK.md) estimated RNA differences between tissue groups. We took the mean absolute difference at each drug’s available target genes. This single feature cannot tell us drug action, exposure or toxicity. Shared genes can give different drugs the same feature.
2. For each [held family](target_forecast/queries.csv), we trained another ParticleGAN on the remaining clinical pairs. We supplied the known treatment difference, that difference times the centered target feature, and the outcome. We kept shared targets and related drugs together, fitted all scales on training drugs, weighted drugs equally and reversed the signs of all three quantities together. Missing targets receive the clinical estimate and earn no target coverage.
3. We fitted a line through zero to 4,096 generated examples per checkpoint, with a unit penalty on the standardized target coefficient. The **first forecast** averages two final predictions (seeds 22 and 251). [Error across training](target_forecast/learning.csv) at 0, 750, 1,500 and 3,000 steps was 0.6826, 0.1105, 0.1371, 0.1108. Using half the training drugs gave 0.1416. We kept step 3,000 throughout.
4. Separately, [CellGemma](MOLECULE_FORECAST.md) supplied a structure-based feature from v17 tissue profiles. We fitted the same kind of line to observed trials with structures. Models use overlapping data. A second prediction provides no additional patients.

We completed 42 fits in the [original comparison](target_forecast/runs.csv) and 18 in the [refit](target_forecast/quality/runs.csv), including controls. The completion flag also counts half-size fits. For one half-size fold all four training drugs had the same estrogen receptor feature, so both runs fell back to the clinical estimate. Every full-size fit kept its planned inputs. We corrected a row alignment error in the per-seed summaries by matching trial IDs and verified that the two-run averages were unchanged.

## What if we keep real trials in the last step?

We saw very little variation in at least one generated coordinate in **0 of 6** final target runs (standard deviation less than one tenth of the training value). We tried a [second calculation](TARGET_MIX_PLAN.md) after seeing the first results. The **revised forecast** gives real and simulated training trials half the total weight each. Where both routes exist we average it with the CellGemma estimate. Where only one exists, that route stands alone. The two trials in the chart have only the target route.

| Final calculation for the target route, combined with CellGemma where available | Mean error over 11 drugs |
| --- | ---: |
| Simulated trials | 0.1195 |
| Half observed and half simulated | 0.1257 |
| Observed trials only | 0.1312 |
| Half and half with inputs limited to the training range | 0.1500 |
| Observed trials with the same limits | 0.1538 |

The mixed estimate changed error by −0.0055 compared with observed trials alone. The middle 95% of 20,000 whole-family resamples ran from −0.0305 to 0.0074. These are descriptive checks with few families. They do not account for refitting or trying multiple methods. Across five families none of these combinations beat the original target forecast. Limiting the inputs made both the direct and mixed estimates worse.

[Spread](target_forecast/mix/spread.csv) · [Full comparison](target_forecast/mix/errors.csv) · [Paired differences](target_forecast/mix/paired.csv) · [What changed under limits](target_forecast/mix/bounds.csv) · [Checks](target_forecast/mix/conditional.csv)

## What changed after excluding studies and retraining?

Removing only [LOFT](https://pubmed.ncbi.nlm.nih.gov/31676222/) from scoring shrank the target model’s advantage over a clinical line from 0.01663 to 0.00080. We then removed it from training too. Its exclusion was prompted by the result and the drug’s [discontinuation](https://pubmed.ncbi.nlm.nih.gov/33200257/).

We held the original family assignments fixed, removed the selected trials from training and testing, and used the original final calculation. This [separate check](TARGET_QUALITY.md) uses the same 13 retained target comparisons for all rows, covering 10 drugs in 4 families.

| Estimate | Mean error |
| --- | ---: |
| Original model, rescored on these drugs | 0.1160 |
| Target model trained again | 0.2032 |
| Straight clinical line trained again | 0.1151 |
| Similar trials | 0.1928 |
| Observed trials with the ParticleGAN feature | 0.1187 |
| Clinical ParticleGAN | 0.1314 |
| ParticleGAN with measured tissue | 0.1540 |

When predicting the bisphosphonate family, the model now trained on six other drugs instead of seven. Four related drugs account for nearly all of the increase in error. The forecasts for teriparatide, denosumab and the comparison in men stayed the same because LOFT had already been withheld in their fold.

The two individual target runs scored 0.1838 and 0.2343. After retraining, the average prediction changed the error by 0.0881 versus the straight clinical line (family resampling range −0.0284 to 0.1957). Each family omission removes only its scores. We did not change the decision rule or replace the primary result.

[Exclusions and group sizes](target_forecast/quality/eligibility.csv) · [Earlier and refitted estimates](target_forecast/quality/comparisons.csv) · [All errors](target_forecast/quality/errors.csv) · [Starts, omissions and resampling](target_forecast/quality/robustness.csv)

**Next test.** A new test should measure the same fracture outcome in a family excluded from development. The apparent precision of a rounded hip-density estimate does not justify a choice between two treatments.

## Reproduce the comparison

We knew the published trial results. We separated fitting from scoring to catch leakage in the code. The following records document the order of work. They cannot make this an independent clinical validation.

* [Initial plan](https://github.com/difflabai/osteoporosis-perturb-gan/blob/8d85de5bfb2bce00fb6ae43467ffb7386b175bee/research/treatment/current_v17/TARGET_FORECAST_PLAN.md) · [Training inputs](https://github.com/difflabai/osteoporosis-perturb-gan/blob/9f161ed212915cce7f4c5a66f9f0258f20799c49/research/treatment/current_v17/target_forecast/inputs.json) · [Predictions saved before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/blob/aa0eb0f3e1a5c399696e7416330fc3e7e544a56e/research/treatment/current_v17/target_forecast/predictions.json) · [Original score](https://github.com/difflabai/osteoporosis-perturb-gan/blob/6d0f8974f90dd0535965993b2165b8ceda701202/research/treatment/current_v17/target_forecast/evaluation.json)
* [Mixing plan after the first results](https://github.com/difflabai/osteoporosis-perturb-gan/blob/ed220981a7be573957997a68128fbad3a1ea9d2c/research/treatment/current_v17/TARGET_MIX_PLAN.md) · [Refit rules](https://github.com/difflabai/osteoporosis-perturb-gan/blob/e7fdb9c4324c55990065e7e04e806025118e9271/research/treatment/current_v17/TARGET_QUALITY.md) · [Refit predictions before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/blob/9cc25f366b4045a039d38cbaad5985c8dea99a24/research/treatment/current_v17/target_forecast/quality/forecasts.json)

Use Python 3.11 with the [project packages](../requirements.txt). Run in this directory from a checkout of the repository. The [release check](active_release.py) verifies the wheel digest and the 280 installed Python files. Replay uses the saved weights and tissue features. It needs no patient records or new CellGemma inference.

```bash
export PYTHONPATH=..:../trial_effects PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
tmpdir=$(mktemp -d)
python -m pip download --no-deps --only-binary=:all: -d "$tmpdir" particlegan==0.19.1
wheel="$tmpdir/particlegan-0.19.1-py3-none-any.whl"
python -B target_data.py --check
python -B target_predict.py --wheel "$wheel" --root target_forecast/models --check
python -B target_evaluate.py --check
python -B target_mix.py --wheel "$wheel" --root target_forecast/models --check
python -B target_limits.py --check
python -B target_quality.py prepare --check
python -B target_quality.py predict --wheel "$wheel" --root target_forecast/quality/models --check
python -B target_quality.py grade --check
python -B target_robustness.py --check
python -B -m unittest test_target_forecast test_target_mix test_target_quality test_target_robustness
```

To train again in new directories, keep the same environment and wheel. Replay from those directories with the same checks.

```bash
python -B target_fit.py --wheel "$wheel" --root "$tmpdir/first" --part 0 1
python -B target_predict.py --wheel "$wheel" --root "$tmpdir/first" --check
python -B target_mix.py --wheel "$wheel" --root "$tmpdir/first" --check
python -B target_quality.py fit --wheel "$wheel" --root "$tmpdir/refit" --part 0 1
python -B target_quality.py predict --wheel "$wheel" --root "$tmpdir/refit" --check
```

To repeat the structure inputs, first follow the [profile instructions](FORMULATION_CHECK.md). Set `MODEL` to the local CellGemma directory. Run `python -B target_hip.py "$MODEL" --wheel "$wheel" --prepare --check` and repeat without `--prepare` on the inference machine.
