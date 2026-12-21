# How we counted improvement and tested the predictions

[Patient results](RESPONDERS.md) · [Study plan and first screen](https://github.com/difflabai/osteoporosis-perturb-gan/commit/e96b3f2e8612da76d6e5ff9c44c97ebb9e92f70e) · [Arm and visit choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/10bf220e3d1189e13a0619278d5085db34594f62) · [Training inputs](https://github.com/difflabai/osteoporosis-perturb-gan/commit/14ac76756bfaaa54ac4515ee9d4aba78ddf84b68) · [Separate extension](RESPONDERS_EXTRA_PLAN.md)

## Which trials count?

We screened 418 interventional studies with posted results in the [21 December 2026 ClinicalTrials.gov snapshot](responders/screen.json). The [search by headings](responder_screen.py) led to [18 records](responders/screen.csv). [Our decisions](responders/review.csv) left 7 usable trials. This search can miss studies using other wording or reporting results only in articles. We had seen related results and trial summaries before drawing up the plan. The test is retrospective.

Use the difference in percentage change from baseline in lumbar spine mineral density. Then compare the percentage gaining density or maintaining or gaining, according to each study’s definition. We retain both definitions and check them separately. Small shifts near zero may reflect measurement noise. We never infer a change in fracture risk from these shares.

Each [pair](responders/pairs.csv) compares two arms of the same trial at one time. We give positive values to advantages for the first arm. Check [the two analysis populations](responders/readings.csv). Equal numbers do not guarantee the same people contributed. Adjusted arm means need not be simple averages of the responses. Studies use different rules for missing visits, different background treatments and different eligibility criteria.

The [extension](RESPONDERS_EXTRA_PLAN.md) adds two independent placebo comparisons from published reports. [Sources](responders/extra/sources.csv) record both articles, checksums, denominators where known and page references. The tool reads the scale and bar edges in one figure with a check on the tick spacing, then rounds to whole percentages. It does not recover exact counts. Moving each arm by one percentage point in opposite directions gives the [fixed-prediction check](responders/extra/rounding.csv). We separately reran the entire procedure after omitting the graph. The primary registry set has only three drug groups and cannot be fitted under the plan. The eight-study check without the graph can be fitted but cannot meet the minimum of five groups for a positive decision.

## What is directly observed?

* For [actual counts](responders/counts.csv), we use unadjusted differences per 100 and descriptive 95% Newcombe intervals with Wilson limits. Rounded rates stay rounded. We use the trial’s own adjusted analysis when interpreting efficacy. The descriptive intervals do not adjust for selection or multiple comparisons. The prediction table keeps one comparison per trial.
* [Other outcomes](responders/outcomes.csv) keep the original scales, sign and reported precision. Outcome and row numbers start at one. Group indices in the review start at zero. [People who did not finish](responders/flow.csv) and [people with a serious event](responders/events.csv) are distinct measures. The [comparison file](responders/comparison.csv) records the group mapping and uses the original denominators for each. A serious event during follow-up can be unrelated to the medicine. The totals cannot identify people who both benefited and had an event.
* **How much can the mean tell us by itself?** Spine density cannot fall by more than 100%. We imposed no arbitrary upper limit on percentage gains. If the mean m is nonnegative the closure spans 0 to 100%. If m is negative, the upper bound is 100 + m percent. For a continuous normal model the probability at the zero boundary itself is zero. This is an assumption that matters when scans are rounded. Check standard deviations from 0.5 through 20 in steps of 0.5. The [limits](responder_models.py) show how little one or two numbers may determine. They ignore finite denominators, rounding, different analysis sets and adjustment. For a difference we subtract the opposite limits. Treat them as examples under shared populations and simple means.

## What did ParticleGAN see?

1. We held out one of 5 groups at a time, including every other contrast connected by a tested ingredient. Shared background drugs given equally to both arms do not connect trials. We gave each training group equal weight and each trial in it an equal share. All preprocessing used training data only. Changing the direction of comparison reverses the sign, so training includes both directions at half weight. These are still the same trials.
2. [ParticleGAN 0.19.1](RELEASE.md) learned pairs of differences, one in mean change and one in the fraction responding. The [same formulation as in the Alzheimer’s project](../formulation.active.json) uses unified_v17 with 64 particles and batches of 64. The training prior noise is 0.15 and draw noise is 0.25. We used the published wheel without local edits. [Settings and sampling](linked_fit.py). There are 30 fits across two seeds (22, 251) and three runs per seed in each split. The main run adds independent training noise with standard deviation 0.1 after standardization and rescales the result. A second uses unaltered pairs. A third breaks the association by resampling the second coordinate independently before adding noise. [All fits](responders/extra/runs.csv) record each generator and learned prior together, dispersion, correlation and a digest of 4,096 draws after 750, 1,500 and 3,000 updates.
3. For the [main forecast](responder_fit.py), the only numeric input at test time is the held difference in mean change. Each draw contributes in proportion to exp(−2 × squared distance) on that standardized first coordinate. We predict in both directions, subtract the reversed prediction, divide by two and average the two seeds at 3,000 steps. The same sign convention applies to controls. A synthetic draw counts as **zero** new trials.
4. Controls include zero difference, a line through zero, nearby observations with the same weighting, a line through generated pairs, and a normal approximation. The distribution models have the additional information of both means. In every split the normal model chooses a common spread to minimize weighted absolute error in the training arms, with ties going to smaller spreads. All forecasts are limited to ±100. We never supply held-out proportions to the predictor.
5. [Errors](responders/extra/errors.csv) average absolute misses within each held group, then over groups. Units are people per 100. Counts for direction, false alarms and misses are per trial. Five more people improving per 100 illustrates a decision. It has no special clinical status. We show tests inside and outside the training range. The signed error column is prediction minus observation. [Group resampling](responder_eval.py) draws 10,000 times with replacement and compares the primary fit with each control. Negative differences favor ParticleGAN. This is a rough stability check with fitted predictions fixed. Training sets overlap. It ignores within-trial uncertainty.
6. We require 10% less error than the best comparator, an interval entirely below zero for the difference, lower error at both seeds and after every [group omission](responders/extra/omission.csv), better performance than broken pairs, and at least five groups. Predicting a missing response would still need independent validation. See the [trial predictions](responders/extra/graded.csv) and [decision by subset](responders/extra/evaluation.json). Only the full model comparison is the primary forecasting check in the separate extension.

## Does splitting the two groups help?

The first test gave the normal model both group averages. In a [follow-up planned after early results](https://github.com/difflabai/osteoporosis-perturb-gan/commit/085cdc7386636816657aeb795602c6d2d4e2028f), we gave [ParticleGAN](responder_arms.py) the same two inputs. We retrained on each group average paired with its own response rate, giving each side half a trial’s weight. We predict each percentage separately, limit it to 0–100 and subtract. Switching groups reverses the sign. The test contains the same trials.

The [follow-up comparison](RESPONDERS_ARMS_PLAN.md) adds three alternatives that use both averages directly. We fit a straight line, an increasing curve that can have flat sections, and a weighted average of nearby measured groups. The curve interpolates linearly with constant tails. We also compare to the earlier ParticleGAN forecast. We score the two percentages separately to see when their errors cancel. See [the follow-up scores](responders/extra/arms/evaluation.json).

## Reading the score tables

A false alarm means a predicted advantage of at least five per 100 when the observed advantage was below five. A miss is the opposite. Direction in **errors.csv** scores each forecast against the observed sign. The direction field in **evaluation.json** counts agreement between the input difference and the observed sign. Ties receive no credit. A comparison using both averages can be listed alongside a model using the difference.

Inside the training range means the absolute difference does not exceed the largest in training, including reversed pairs. Inside the absolute range also excludes differences smaller in magnitude than the smallest training example. With the two averages, both must be within the training bounds. Sizes refer to the analysis sets. The subsets reuse the fitted predictions. The best comparison in each subset is selected there and can change from row to row. None of these small sensitivity checks replaces the full comparison.

<!-- begin score tables -->

## Nine comparisons in the extension

### ParticleGAN given the difference alone

The strongest comparison is **Normal distribution**. The model’s average error minus this comparison is **4.64** per 100. The middle 95% of group resamples run from 0.55 to 9.21. ParticleGAN had a smaller average miss in 0 of 5 groups. **Did not pass the decision rule.**

| Method | Average miss | Right direction | False alarms at five | Misses at five |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 12.15 | 9/9 | 0 | 2 |
| ParticleGAN with broken pairs | 30.39 | 6/9 | 0 | 9 |
| ParticleGAN without added noise | 25.56 | 8/9 | 0 | 3 |
| Line through generated pairs | 15.11 | 9/9 | 0 | 2 |
| Line through zero | 15.24 | 9/9 | 0 | 2 |
| Nearby trial differences | 12.44 | 9/9 | 0 | 2 |
| Normal distribution | 7.51 | 9/9 | 0 | 4 |
| Predict no difference | 31.00 | 0/9 | 0 | 9 |

After 750, 1,500 and 3,000 updates the average misses were 12.22, 12.18, 12.15 per 100, respectively. At 3,000 updates the two seeds alone scored 12.08 and 12.27. See [all methods](responders/extra/errors.csv), [trial forecasts](responders/extra/graded.csv), [groups](responders/extra/by_group.csv) and [omissions](responders/extra/omission.csv).

Across the 10 final fits, the median standard deviation of the generated response was 0.98 on a scale with training standard deviation 1. Median correlation was 0.93 in generated pairs and 0.94 in training pairs. [Fit diagnostics](responders/extra/runs.csv)

| Subset | Trials | Groups | ParticleGAN | Best comparison in subset | Its error |
| --- | ---: | ---: | ---: | --- | ---: |
| Different or unknown sample sizes | 5 | 4 | 15.99 | Normal distribution | 9.69 |
| Matching sample sizes | 4 | 2 | 1.78 | Line through generated pairs | 2.06 |
| Maintain or gain | 5 | 2 | 12.42 | Normal distribution | 11.50 |
| Inside absolute range | 7 | 4 | 11.62 | Normal distribution | 8.12 |
| Outside training range | 1 | 1 | 11.92 | Normal distribution | 3.12 |
| Strict gain | 4 | 3 | 11.96 | Normal distribution | 4.84 |
| Inside training range | 8 | 4 | 12.20 | Normal distribution | 8.60 |

### ParticleGAN given both group averages

The strongest comparison is **Increasing curve through measured arms**. The model’s average error minus this comparison is **3.69** per 100. The middle 95% of group resamples run from −1.52 to 10.38. ParticleGAN had a smaller average miss in 2 of 5 groups. **Did not pass the decision rule.**

| Method | Average miss | Right direction | False alarms at five | Misses at five |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 10.57 | 9/9 | 0 | 2 |
| ParticleGAN with broken pairs | 31.33 | 3/9 | 0 | 9 |
| ParticleGAN without added noise | 16.51 | 9/9 | 0 | 2 |
| Line through generated pairs | 10.37 | 9/9 | 0 | 2 |
| Nearby measured arms | 10.87 | 9/9 | 0 | 2 |
| Line through measured arms | 10.31 | 9/9 | 0 | 2 |
| Increasing curve through measured arms | 6.88 | 9/9 | 0 | 2 |
| Line through zero | 15.24 | 9/9 | 0 | 2 |
| Nearby trial differences | 12.44 | 9/9 | 0 | 2 |
| Normal distribution | 7.51 | 9/9 | 0 | 4 |
| Predict no difference | 31.00 | 0/9 | 0 | 9 |

After 750, 1,500 and 3,000 updates the average misses were 10.76, 10.73, 10.57 per 100, respectively. At 3,000 updates the two seeds alone scored 10.54 and 10.59. See [all methods](responders/extra/arms/errors.csv), [trial forecasts](responders/extra/arms/graded.csv), [groups](responders/extra/arms/by_group.csv) and [omissions](responders/extra/arms/omission.csv).

Across the 10 final fits, the median standard deviation of the generated response was 0.98 on a scale with training standard deviation 1. Median correlation was 0.91 in generated pairs and 0.92 in training pairs. [Fit diagnostics](responders/extra/arms/runs.csv)

The [individual arm estimates](responders/extra/arms/arms.csv) missed by 7.52 people per 100 on average. In 2 of 9 trials the subtraction missed by less than either arm alone, an indication of how often the two errors canceled in part.

| Subset | Trials | Groups | ParticleGAN | Best comparison in subset | Its error |
| --- | ---: | ---: | ---: | --- | ---: |
| Outside training range | 2 | 2 | 10.34 | Increasing curve through measured arms | 3.39 |
| Inside training range | 7 | 3 | 10.72 | Normal distribution | 8.43 |

## Eight comparisons after omitting the chart

### ParticleGAN given the difference alone

The strongest comparison is **Normal distribution**. The model’s average error minus this comparison is **6.52** per 100. The middle 95% of group resamples run from 1.65 to 16.19. ParticleGAN had a smaller average miss in 0 of 4 groups. **Did not pass the decision rule.**

| Method | Average miss | Right direction | False alarms at five | Misses at five |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 13.74 | 8/8 | 0 | 4 |
| ParticleGAN with broken pairs | 28.97 | 1/8 | 0 | 8 |
| ParticleGAN without added noise | 12.17 | 8/8 | 0 | 2 |
| Line through generated pairs | 8.04 | 8/8 | 0 | 2 |
| Line through zero | 8.33 | 8/8 | 0 | 2 |
| Nearby trial differences | 13.94 | 8/8 | 0 | 4 |
| Normal distribution | 7.22 | 8/8 | 0 | 4 |
| Predict no difference | 28.50 | 0/8 | 0 | 8 |

After 750, 1,500 and 3,000 updates the average misses were 13.79, 13.59, 13.74 per 100, respectively. At 3,000 updates the two seeds alone scored 13.82 and 13.65. See [all methods](responders/extra/no_figure/errors.csv), [trial forecasts](responders/extra/no_figure/graded.csv), [groups](responders/extra/no_figure/by_group.csv) and [omissions](responders/extra/no_figure/omission.csv).

Across the 8 final fits, the median standard deviation of the generated response was 0.98 on a scale with training standard deviation 1. Median correlation was 0.94 in generated pairs and 0.96 in training pairs. [Fit diagnostics](responders/extra/no_figure/runs.csv)

| Subset | Trials | Groups | ParticleGAN | Best comparison in subset | Its error |
| --- | ---: | ---: | ---: | --- | ---: |
| Different or unknown sample sizes | 4 | 3 | 18.53 | Normal distribution | 9.96 |
| Matching sample sizes | 4 | 2 | 3.72 | Normal distribution | 2.70 |
| Maintain or gain | 5 | 2 | 13.15 | Normal distribution | 11.50 |
| Inside absolute range | 6 | 3 | 9.92 | Normal distribution | 7.96 |
| Outside training range | 1 | 1 | 24.38 | Line through generated pairs | 0.26 |
| Strict gain | 3 | 2 | 14.32 | Normal distribution | 2.94 |
| Inside training range | 7 | 3 | 10.19 | Normal distribution | 8.50 |

### ParticleGAN given both group averages

The strongest comparison is **Increasing curve through measured arms**. The model’s average error minus this comparison is **4.87** per 100. The middle 95% of group resamples run from 0.74 to 10.34. ParticleGAN had a smaller average miss in 1 of 4 groups. **Did not pass the decision rule.**

| Method | Average miss | Right direction | False alarms at five | Misses at five |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 12.04 | 8/8 | 0 | 4 |
| ParticleGAN with broken pairs | 28.80 | 3/8 | 0 | 8 |
| ParticleGAN without added noise | 18.55 | 8/8 | 0 | 4 |
| Line through generated pairs | 8.38 | 8/8 | 0 | 2 |
| Nearby measured arms | 12.05 | 8/8 | 0 | 4 |
| Line through measured arms | 8.37 | 8/8 | 0 | 2 |
| Increasing curve through measured arms | 7.17 | 8/8 | 0 | 2 |
| Line through zero | 8.33 | 8/8 | 0 | 2 |
| Nearby trial differences | 13.94 | 8/8 | 0 | 4 |
| Normal distribution | 7.22 | 8/8 | 0 | 4 |
| Predict no difference | 28.50 | 0/8 | 0 | 8 |

After 750, 1,500 and 3,000 updates the average misses were 12.08, 12.20, 12.04 per 100, respectively. At 3,000 updates the two seeds alone scored 12.07 and 12.01. See [all methods](responders/extra/no_figure/arms/errors.csv), [trial forecasts](responders/extra/no_figure/arms/graded.csv), [groups](responders/extra/no_figure/arms/by_group.csv) and [omissions](responders/extra/no_figure/arms/omission.csv).

Across the 8 final fits, the median standard deviation of the generated response was 1.00 on a scale with training standard deviation 1. Median correlation was 0.92 in generated pairs and 0.94 in training pairs. [Fit diagnostics](responders/extra/no_figure/arms/runs.csv)

The [individual arm estimates](responders/extra/no_figure/arms/arms.csv) missed by 7.23 people per 100 on average. In 1 of 8 trials the subtraction missed by less than either arm alone, an indication of how often the two errors canceled in part.

| Subset | Trials | Groups | ParticleGAN | Best comparison in subset | Its error |
| --- | ---: | ---: | ---: | --- | ---: |
| Outside training range | 2 | 2 | 9.18 | Increasing curve through measured arms | 1.01 |
| Inside training range | 6 | 3 | 11.76 | Normal distribution | 8.95 |

<!-- end score tables -->

## What happens with a different definition of improvement?

[Exploratory plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/0f45a9bb2ce80e58319e863929088744dbebaef8) · [Source and file hashes](responders/thresholds.json) · [Code](responder_thresholds.py) · [Results](responders/thresholds.csv)

For the extra scan comparison we verify the scale and bars for three cutoffs against the same publication. With a reported fraction p among n scans and N randomized, the full fraction can be as low as np/N and as high as (np + N − n)/N. Use opposite assignments across arms, also moving each percentage one point up or down within 0–100. No fracture count is imputed. This later analysis does not enter training or scoring.

## Can a combination of drugs leak into training?

A regression test exposed a potential error when a single combination joins two existing sets of drugs. The earlier version could lose a name in the combined label. [The corrected grouping](responder_data.py) collects all connected ingredients before updating any label. We tested indirect connections, changed the order of trials, and deliberately inserted overlap to check rejection. All actual groups and patient tables stayed identical. We repeated all 54 original fits including those without the chart after the change. The forecasts, baseline tables and run diagnostics matched byte for byte. This includes the digests of model parameters and draws at all three checkpoints. The additional 54 fits using both averages are a separate experiment. See [the regression tests](test_responders.py).

## Replay

Run from this directory in Python 3.11 with the [active dependencies](../requirements.txt) and [release setup](RELEASE.md). No network requests or training are needed to check the committed results.

```bash
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B responder_screen.py --check
python -B responder_data.py --check
python -B responder_extra.py --check
python -B responder_check.py --check
python -B responder_fit.py --check
python -B responder_eval.py --check
python -B responder_fit.py --no-figure --check
python -B responder_eval.py --no-figure --check
python -B responder_arms.py --check
python -B responder_arm_eval.py --check
python -B responder_arms.py --no-figure --check
python -B responder_arm_eval.py --no-figure --check
python -B responder_thresholds.py --check
python -B responder_tables.py --check
python -B -m unittest test_responders test_responder_arms
```

To repeat training, set `WHEEL` to the [0.19.1 wheel](https://pypi.org/project/particlegan/0.19.1/) and `MODELS` to a new scratch directory. Use the same environment for exact replay. The code verifies the installed release against the wheel and reloads every saved generator and prior before comparing the generated values.

```bash
python -B responder_fit.py "$MODELS" --wheel "$WHEEL" --index $(seq 0 29)
python -B responder_fit.py "$MODELS" --check
python -B responder_fit.py --no-figure "$MODELS-text" --wheel "$WHEEL" --index $(seq 0 23)
python -B responder_fit.py --no-figure "$MODELS-text" --check
python -B responder_arms.py "$MODELS-arms" --wheel "$WHEEL" --index $(seq 0 29)
python -B responder_arms.py "$MODELS-arms" --check
python -B responder_arms.py --no-figure "$MODELS-arms-text" --wheel "$WHEEL" --index $(seq 0 23)
python -B responder_arms.py --no-figure "$MODELS-arms-text" --check
```

For independent source checks, `DATA` is the archived API directory containing query.json, headings.json and the [listed files](responders/records.csv) under outcomes. The large source files remain outside the repository. `responder_screen.py "$DATA" --refresh` and `responder_fetch.py "$DATA" --download` can retrieve a matching snapshot from the [registry](https://clinicaltrials.gov/data-api/about-api) while that release is current. A later version needs a new screen. Set THRESHOLD_FILE to the original PDF named in [the source manifest](responders/thresholds.json). Install Poppler for pdftotext. The two extra records go in additional. Set `DOCS` to a directory with the two PDF reports named deno.pdf and abaloresponse.pdf per the [article list](responders/extra/sources.csv). Figure extraction requires Poppler pdfimages.

```bash
python -B responder_screen.py "$DATA" --check
python -B responder_fetch.py "$DATA" --check
python -B responder_data.py "$DATA" --check
python -B responder_people.py "$DATA" --check
python -B responder_extra.py "$DATA" "$DOCS" --check
python -B responder_check.py "$DATA" --check
python -B responder_thresholds.py "$THRESHOLD_FILE" --check
```
