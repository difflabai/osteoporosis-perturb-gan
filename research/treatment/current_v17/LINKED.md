# Can hip density help us pick the drug that prevents more spine fractures?

**We recovered both choices.** After correcting a rounding error in ParticleGAN, our model favored **teriparatide** over risedronate and alendronate. In both direct trials about six fewer people per 100 with follow-up scans had a new spine fracture on teriparatide. A simple comparison of hip density changes picked the same drug.

**What this changes.** Keep hip density as a strong starting point and require fracture results before prioritizing a treatment. Our [cell search](FORMATION.md) had missed both choices when we used cells that break down bone. Switching to cells that form bone recovered both, too. These are checks against known results. We found no new use for a drug.

![Predicted odds relative to risedronate fell from 0.999 to 0.54. The trial estimate was 0.42. Against alendronate they fell from 0.999 to 0.61. The trial estimate was 0.21.](../../../docs/linked.svg)

## What happened to people?

| Who was studied | New spine fracture on teriparatide | On the alternative | Fewer people with a fracture per 100 scanned, 95% interval |
| --- | ---: | ---: | ---: |
| Women with severe postmenopausal osteoporosis, two years | 28/516 | 64/533 on risedronate | 6.6 (3.2 to 10.0) |
| Adults taking glucocorticoids, three years | 3/173 | 13/169 on alendronate | 6.0 (1.4 to 11.1) |

These are unadjusted differences among people with usable images. A spine scan can detect fractures that caused no symptoms. The chart shows odds ratios from the same counts. A ratio of one means a tie. We did not measure restored bone, mobility or recovery after a fracture.

* In [VERO](https://www.clinicaltrialsregister.eu/ctr-search/trial/2012-000123-41/results), new vertebral fractures were the main outcome. Of 683 assigned to each drug, 680 started each one. The analysis lacked usable scans for 167 versus 150 of those assigned. With equal assigned totals, 36 more missed cases on teriparatide than on risedronate would erase the difference in counts. Serious events were reported in 138 versus 117 people. These are all causes.
* In the [glucocorticoid study](https://onlinelibrary.wiley.com/doi/10.1002/art.24879) fractures were a secondary outcome. Of 214 per group, 41 and 45 lacked paired imaging. A difference of ten cases among those missing would erase the lead. More people on teriparatide had raised calcium before dosing (21% vs 7%). The other fracture outcomes did not all favor it.
* A [separate Japanese trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC8563544/) also favored weekly teriparatide over alendronate for the **rate** of new vertebral fractures. It counted 56 versus 96 fractures over 420 versus 554 person-years, rate ratio 0.78 (0.61 to 0.99). The regimen, follow-up and unit of analysis differ. We did not combine this with the two comparisons.

[Trial records](comparators/results.csv) · [Harms](comparators/harms.csv) · [Missing-scan checks](linked/initial_choices.csv)

## How we reproduced the decision

We used hip density changes in separate placebo trials. We left all three drugs out of training together. The model learned from eight others. The difference versus placebo was 5.26 percentage points for teriparatide, 2.18 for risedronate and 2.52 to 3.69 for alendronate. We converted forecasts from those studies into a comparison between drugs. Patients, timing and treatments differ between trials. This comparison does not replace random assignment.

| Teriparatide compared with | Released v17 | Proposed fix | Training with smoothing | Similar real trials | Direct trial |
| --- | ---: | ---: | ---: | ---: | ---: |
| Risedronate | 0.999 | 0.54 | 0.57 | 0.56 | 0.42 |
| Alendronate | 0.999 | 0.61 | 0.62 | 0.62 | 0.21 |

In the two original runs, rounding made the initial variance **35 million and 42 million times too small**. They generated almost the same answer across the entire range of hip density changes. Fixing one distance calculation brought the generated spread back to about 92% of the training spread on both axes. The apparent two correct signs before the fix were effectively ties. The correction still understated the difference against alendronate.

[Density and fracture estimates](linked/pairs.csv) · [SABRE extraction](../fractures/PROTOCOL.md) · [Source study](https://doi.org/10.1002/jbmr.4433) · [Original and corrected spreads](linked/initial_changes.csv)

We also tested all **14 usable comparisons for 11 drugs** in four groups. We omitted two without usable odds ratios. Two estimates came from a figure, so the final digits are approximate. Density was generally measured at 24 months, with exceptions for shorter trials. Fractures can predate the density measurement. This tests a relationship between trial results, with no claim of early prediction.

## Did ParticleGAN improve the forecast?

Error is the average miss in log odds of a new spine fracture. Adding a little variation reduced the original error by **36%**. Its lead over similar real studies was only **2.4%**, a difference of −0.0033 (95% interval −0.0108 to +0.0034). One of the two runs fell slightly behind that simple estimate. **A useful repair, with no clear advantage over a direct calculation.**

| Approach | Average error, lower is better |
| --- | ---: |
| Similar real trials | 0.137 |
| Straight line through zero | 0.143 |
| Straight line with an intercept | 0.149 |
| No difference | 0.717 |
| Average of training drugs | 0.284 |
| ParticleGAN v17, half the training drugs | 0.158 |
| **ParticleGAN v17, original test** | **0.208** |
| ParticleGAN v21, same budget | 0.207 |
| Straight line through v17 generated pairs | 0.185 |
| v17 with the training data choosing when to stop | 0.187 |
| v17 with a different hidden layer activation | 0.233 |
| v17 with direct distances throughout the prototype update | 0.214 |
| v17 with only the first distance fixed | 0.174 |
| v21 with only the first distance fixed | 0.151 |
| **Released v17 with smoothing** | **0.133** |
| Original v17 with the measurements unpaired | 0.295 |
| Smoothed v17 with the measurements unpaired | 0.281 |

### How we tested it

We kept every trial of a drug together and took turns leaving out one of four groups. The model learned two related measurements from the other drugs. Given the first measurement for a drug left out, we averaged the second measurement among similar generated examples. We used the same rule on real training examples. The [original test](LINKED_PLAN.md) gives each drug equal weight and asks for at least 10% less error than the strongest simple method, with both runs ahead, a paired interval excluding zero and worse results after breaking the link. No version established that advantage. Uncertainty comes from 10,000 resamples of fixed drug errors. Training sets overlap and these intervals do not include retraining or the uncertainty within each trial.

* The model learned a [known relationship](linked/synthetic.csv) in a test with artificial data. With the real trials, **3 of eight** original v17 fits retained less than a tenth of the usual variation in at least one measurement at the end. We tested [when to stop](LINKED_REPAIR.md) and [why repeated observations matter](LINKED_DISTANCES.md). Adding noise of one tenth of a training standard deviation on each axis avoided this loss in **all eight** fits. That is a training choice. It adds no new patients.
* We traced a separate rounding problem to the first calculation of distances between examples the model uses as reference points. Exact duplicates can appear slightly different. The [proposed fix](https://github.com/HyperGAN/ParticleGAN/pull/766) at least doubled the starting variance in 2 of eight regular v17 fits and both runs of the additional three-drug test. The [one-call comparison](LINKED_INITIAL.md) used a local change to the 0.19.1 release. Other than the explicitly marked distance tests we used the published package. The [paired results](linked/initial_paired.csv) show both versions.
* We already knew the trial reports. The original split preceded fitting. The additional methods came after inspecting problems with the first results. This new test uses clinical trial summaries only. Our separate CellGemma work uses gene predictions. Neither method estimates individual benefit from these data.

[Every original forecast](linked/trials.csv) · [All methods](linked/errors.csv) · [Learning curves](linked/learning.csv) · [Timing](linked/repair_errors.csv) · [Smoothing](linked/dist_errors.csv) · [First distance](linked/initial_errors.csv)

## Reproduce the comparison

[Inputs](https://github.com/difflabai/osteoporosis-perturb-gan/commit/252d23ca0e2b4893ab83b57ddd71e289dc2f47e6) · [First forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/549a980de3c3bbf5b1929c811268dce0f493c57b) · [Timing forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/15be8bf53c83c4311c73f9d57b7077807446434e) · [Distance and smoothing forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/b5f84391a27ffbf728101d8e13a73de0d93efd36) · [One-call forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/3c0051b2df375af24857c7a4c2838ee3a2061726)

Use the [active environment](RELEASE.md) with Python 3.11 in this directory. We used the [Alzheimer’s settings](../formulation.active.json), two seeds, 3,000 updates per run and 4,096 generated examples at each saved step. The 120 training runs include controls and exact replays. There are still only **14 trial comparisons for 11 drugs** in the main test. To check from the committed files, run

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for script in linked_fit linked_eval linked_repair linked_repair_eval linked_distance linked_distance_eval linked_initial linked_initial_eval
do
    python -B "$script.py" --check || exit 1
done
python -B linked_distance.py --check --replay
python -B -m unittest test_linked test_linked_repair test_linked_distance test_linked_initial
```

For the technical control set `W` to the verified 0.19.1 wheel and run `python -B linked_control.py "$W" --check`. With the matching [SABRE files](../fractures/PROTOCOL.md) in `DATA`, run `python -B linked_data.py "$DATA" --check`. To reproduce training from the saved pairs, give each script a separate empty cache directory, then verify the outputs. The model draws are deterministic in our recorded environment. Different libraries and hardware may affect the last digits.

```bash
set -e
cache=$(mktemp -d)
for spec in fit:40 repair:30 distance:30 initial:20
do
    part=${spec%:*}
    count=${spec#*:}
    python -B "linked_$part.py" "$cache/$part" --wheel "$W" --index $(seq 0 "$((count - 1))")
    python -B "linked_$part.py" "$cache/$part" --check
done
```
