# Independent walking after hip fracture

At twelve months, 4/8 assessed participants assigned to adaptability treadmill training and 5/12 assigned to conventional treadmill were independent walkers across surfaces (FAC 5). All 20 assessed participants could at least walk independently on level ground. The remaining 27 participants lack a walking score, including at least one death in the intervention arm and two in the comparator arm. The randomized cohort allows a 44-point disadvantage or a 57-point advantage for the adaptability program. [Original trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5198499/) · [Source data](https://figshare.com/ndownloader/files/7276397)

Among assessed people, the intervention-minus-comparator difference in independent walking was 8.3 percentage points. The uncertainty interval is wide even before allowing for the missing scores. The source’s overall daily-activity score provided little information about the held-out difference. The training folds had just seven and thirteen people with paired measures.

## Randomized arm comparison

| Measure | Result |
| --- | --- |
| Participants meeting the goal, intervention / comparator | 4/8 and 5/12 |
| Observed intervention-minus-comparator difference | +8.3 percentage points |
| 95% Newcombe interval among individually known outcomes | -30.5 to +44.5 points |
| Difference allowing all feasible outcomes among the randomized allocations | -44.2 to +57.4 points |

The randomized bounds describe missing outcomes in this sample. The confidence interval describes sampling uncertainty among people with known outcomes. The source data and the separate randomized trials below were already public.

## Held-out forecasts

From the training participants, estimate how the second outcome varies with the original score. Apply this relationship to each arm’s score distribution. Held-out participants supply only their assignment for forecasting and their actual outcome for scoring. The direct baseline uses the goal outcomes observed in the training arm. Lower values are better for both metrics. The Brier score is the mean squared error of a forecast probability against the binary participant outcome. The arm-difference metric gives the two folds equal weight.

| Forecast | Participant Brier score | Mean error in the arm difference, percentage points |
| --- | ---: | ---: |
| ParticleGAN primary and the fitted score-to-goal relationship | 0.2490 | 10.22 |
| ParticleGAN challenger and the fitted relationship | 0.2490 | 10.15 |
| Observed score distributions and the same relationship | 0.2494 | 10.76 |
| Observed goal rate in each arm | 0.2462 | 2.86 |
| Arm rates halfway toward the pooled goal rate | 0.2467 | 4.29 |
| Pooled goal rate | 0.2483 | 8.57 |

The primary model predicted arm differences of -3.3 and +0.0 points. The held-out differences were +7.1 and +10.0. Direct arm rates had the smallest error on both metrics. The comparison provides no basis for prognostic use in individual patients. [Protocol](PROTOCOL.md) · [Fold predictions](results.json) · [Native outcome counts](native_counts.json)

## Independent randomized evidence

The multicenter CAP trial randomized 210 people recovering from hip fracture to multicomponent home physical therapy or an active home program with range-of-motion exercises and transcutaneous electrical nerve stimulation. At 16 weeks, 22/96 versus 18/101 participants could walk 300 m in six minutes. The primary superiority test was inconclusive. Among the 152 scheduled for 40-week follow-up, 15/69 versus 14/65 with determinate status met that threshold (reported difference 0.2 points, 95% CI −14.2 to 13.8). Reportable falls occurred in six versus four participants and femur or hip fractures in two per arm. This trial concerns a different program and measures walking endurance directly. Neither comparison establishes that adding the more complex program improves independent community walking. [Magaziner et al., CAP trial, Tables 2 and 4](https://jamanetwork.com/journals/jama/fullarticle/2749599)

## Reproduce

Use the [parent study environment](../README.md#reproduce-the-comparison) to replay the eight ParticleGAN fits with the checked ALZ formulation. In this directory, run the following commands to download the pinned source, verify the original folds, rebuild the anonymous paired counts and reproduce the goal forecasts. Each command compares its output with the archive by default.

```sh
python -B pair_outcomes.py
python -B evaluate_goals.py
```
