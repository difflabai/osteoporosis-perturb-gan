# Does modeling both sides of bone turnover improve fracture forecasts?

**No. We made the forecast worse for 8 of 9 drugs.** When we knew how much hip bone density changed on treatment, adding CellGemma predictions for cells that build and break down bone raised our average error by **10%**. The biggest setbacks were for risedronate and lasofoxifene.

**Decision** · Keep measured density as the comparison to beat. Do not use this score to choose a drug. We would first check whether a measured change in bone formation adds information that density misses. Cell responses alone cannot show that people will have fewer fractures or tolerate a drug.

![Adding the cell model increased average error from 0.173 to 0.191. Only alendronate improved, by less than 0.001.](../../../docs/hip-forecast.svg)

[Question and rules](HIP_FORECAST_PLAN.md) · [Drug scores saved before fitting the trial results](https://github.com/difflabai/osteoporosis-perturb-gan/commit/214c290318c0524f763fc9fc4482a39939486197) · [Trial sources](../fractures/TRIALS.md) · [First model](../fractures/FOLLOWUP.md)

## What we tested

We tried to predict how often people taking a drug would have a new spine fracture on scans, compared with placebo. We used the difference in **total hip density change at 24 months**. This requires a trial measurement. It cannot tell an individual what to take before treatment.

We used 12 comparisons covering nine drugs from the [SABRE study](https://doi.org/10.1002/jbmr.4433). We removed every trial of one drug, fitted the model on the other eight and predicted the missing drug. We repeated this for all nine drugs. We knew the published outcomes and our previous errors. This is a retrospective comparison.

| Information available to the forecast | Average error ↓ |
| --- | ---: |
| Assume no effect | 0.608 |
| Mean of training drugs | 0.220 |
| Drug class | 0.208 |
| Two modeled cell responses without density | 0.230 |
| **Hip density change alone** | **0.173** |
| Density and chemical similarity | 0.177 |
| Density and the earlier RNA score | 0.193 |
| Density and CellGemma using measured cell profiles | 0.184 |
| Density and CellGemma using compressed profiles | 0.185 |
| Density and CellGemma using ParticleGAN profiles | 0.191 |

We used absolute error in the log odds ratio. Each drug counts once even if it has multiple trials. A 10% increase in forecast error **does not mean a 10% increase in fractures**. The paired difference was +0.0174 (95% interval +0.0077 to +0.0283 across 10,000 resamples of these nine drugs). This describes variation among fixed predictions. It omits the uncertainty of refitting and trial measurement. Removing one drug and repeating the whole comparison increased error with the model in all nine checks.

The order of drugs also got slightly worse, from 75% to 74% of pairs correct when both were left out together. Both methods missed most on the zoledronate trial in men. Across the secondary outcomes, adding the model improved the forecast for all fractures combined by 2.8% and worsened it for hip fractures by 5.1% and nonvertebral fractures by 4.6%. These overlap. They are separate tests.

## What we learned about the model

We made [104 prompts](hip_forecast/diagnostics.csv) for [Google CellGemma](https://huggingface.co/google/cellgemma-e4b) and ran each twice. All 104 results repeated exactly. There were 12 compounds and a blank for each cell type, each with four starting profiles. We scored predicted rises and falls across 13,199 genes against [bone formation](FORMATION.md) and breakdown. We used the original locked inputs, including the ParticleGAN 0.19.0 profiles reproduced by the [0.19.1 release check](RELEASE.md). Each nominal 0.1 µM prompt is an assumption. We do not know how closely the predicted response matches actual free drug levels in bone.

* We weighted the two responses equally. Across the twelve structures, the resulting ranking resembled the breakdown score much more closely than the formation score. Rank correlations were [0.97 and 0.26](hip_forecast/association.csv). Adding formation alone gave an error of 0.182 and adding breakdown alone gave 0.186.
* The model could not settle on whether a higher score predicted more or fewer fractures. The fitted coefficient per training standard deviation went from −0.028 to +0.019 across folds. It was positive in five and negative in four.
* With half the training drugs, error fell from 0.157 to 0.149. With three quarters it rose from 0.174 to 0.180. Holding out a whole class raised error from 0.195 to 0.232. Using only printed ratios, moving the extracted points by two pixels, or using either half of the negative gene predictions did not change the main conclusion.

## Could more follow-up results change the decision?

For the two new drugs we could score, error fell by **1%** (0.144 to 0.142). The small improvement disappeared when we included the repeat drug. These studies used different sites and follow-up periods. See the [counts, rounding and dose checks](../fractures/TRIALS.md).

| Drug | Reported or reconstructed odds ratio | Density | With model | What differed |
| --- | ---: | ---: | ---: | --- |
| Etidronate | 0.448 | 0.539 | 0.538 | Femoral neck, two years |
| Clodronate | ~0.479 | 0.530 | 0.529 | Interpolated hip change, three years, rounded rates |
| Tiludronate | Unresolved | 1.028 | 1.024 | Spine, three years, two dose reports |
| Zoledronate | 0.450 | 0.539 | 0.546 | Repeat drug, six years |

**Even the most favorable missing result would give a 2.3% improvement at best.** Our goal was at least 10% against every comparison. We checked this after scoring. The [tiludronate reports](https://pubmed.ncbi.nlm.nih.gov/11315234/) do not supply a pooled result we could use. We left it missing. Checking each dose separately favored different forecasts.

To check every possible pooled result, let `x` be its log odds ratio. The total errors on three new drugs would be `0.287068 + |x − log(1.027554)|` for density and `0.284125 + |x − log(1.023747)|` with the model. The ratio of those totals is monotone or constant between the two predicted values and on each outer interval. It tends to one at either extreme. We tested both breakpoints and the limit. [The range](hip_forecast/attainable.csv) is **0.27% worse to 2.29% better** for these fixed predictions. This result neither fills in a trial outcome nor caps the value of future trials.

The model without density happened to do better on the two new drugs (0.085). The older score alone did even better (0.016). Both performed poorly on the nine-drug test (0.230 and 0.229). Those two new comparisons cannot establish which approach will travel to a new drug. Safety also matters. See the [trial harms and exclusions](../fractures/README.md).

## Replay

Use the [treatment environment](../requirements.txt) and the [clinical source files](../fractures/README.md#replay). Set `SOURCE` to their folder. The first two checks use the saved predictions and do not need a GPU. Run from this directory.

```bash
python -B hip_infer.py --check
python -B hip_features.py --check
python -B hip_evaluate.py "$SOURCE" --check
python -B hip_limit.py --check
python -B -m unittest test_hip
```

To regenerate each prediction twice, pass the [pinned snapshot](SECOND_GENE.md) to `python -B hip_infer.py "$MODEL" --device cuda:0 --check` with the same GPU environment. Retain the [saved predictions](hip_forecast/prediction.json), [trial scores](hip_forecast/evaluation.json) and [sensitivity results](hip_forecast/sensitivity.csv.gz) for comparison.
