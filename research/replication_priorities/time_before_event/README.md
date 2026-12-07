# How many hip-fracture-free days did yearly zoledronic acid add?

HORIZON PFT randomized 7,765 postmenopausal women with osteoporosis (mean age 73) to annual IV zoledronic acid or placebo. The published label curves imply **about four additional hip-fracture-free days per participant over three years**. The trial recorded 52 first hip fractures on zoledronic acid and 88 on placebo, with estimated three-year risks of 1.4% and 2.5% and a hazard ratio of 0.59 (95% CI 0.42–0.83). The absolute difference corresponds to about 11 fewer first hip fractures per 1,000 women over three years. [Trial report](https://www.nejm.org/doi/full/10.1056/NEJMoa067312) · [FDA label, Figure 1](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021817s032lbl.pdf#page=27)

Most participants in both groups completed follow-up without a hip fracture. That makes the average gain small even when preventing a fracture matters greatly to an individual. Treatment involved 15-minute infusions at baseline, 12 and 24 months. Serious atrial fibrillation was recorded in 50 treated participants and 20 controls. Other fracture types and time spent recovering from fractures are outside this estimate. [HORIZON PFT outcomes and harms](https://www.nejm.org/doi/full/10.1056/NEJMoa067312)

## Days before the first event

| Follow-up window | Treatment days | Comparison days | Difference in days |
| --- | ---: | ---: | ---: |
| First half | 545.2 | 544.2 | 0.9 |
| Second half | 541.4 | 538.4 | 3.0 |
| Full follow-up | 1,086.6 | 1,082.7 | 3.9 |

For each arm, we integrated the published event-free probability over the specified window. Everyone contributes to the average from randomization. The later half includes the chance of already having had an event in the first half. On a four-times finer grid the full-window difference was 3.96 days. Left and right rectangles on the main grid gave a range of 3.60 to 4.28 days for the difference. Moving the traces one vertical pixel each in opposite directions would change it by up to 0.97 days. These checks describe numerical sensitivity. The risk-set analysis below additionally accounts for sampling uncertainty under independent censoring. [Area calculations](areas.csv)

The grayscale FDA plot yields 1.52% versus 2.46% hip fracture risk at month 36. The active-arm reading differs from the reported 1.4% by about three image pixels. The dotted and solid curves overlap early. As a separate check after scoring, we integrated the journal’s vector artwork in Figure 2B using its six-month tick marks. It gave 3.59 additional days and risks of 1.41% and 2.33% at the 36-month tick. A placebo step at its right edge makes the exact endpoint reading sensitive to horizontal placement. Retain the reported 1.4% and 2.5% for endpoint risk and quote the curve areas to whole days. Each plot comes from the same trial. A death precludes subsequent hip fracture. These censored curves cannot establish how long participants were both alive and free of fracture. [Journal Figure 2B](https://www.nejm.org/doi/full/10.1056/NEJMoa067312) · [Independent reading](journal_figure.csv)

## Could the first half predict the second?

We froze numeric forecasts at the midpoint before tracing later follow-up. The published results and plots were already available and had been viewed. Each arm supplied eight early hazard increments. These are repeated measurements of a single trial curve. Both ParticleGAN settings used the same ALZ Unified v17 formulation, ParticleGAN 0.16.2, 3,000 updates and seeds 22 and 251. A third forecast applied the earlier HORIZON Recurrent Fracture Trial trial’s fitted rate relative to its early mean. The corresponding simple transfer used that trial’s observed change in hazard across halves. [Protocol](https://github.com/difflabai/alz-perturb-gan/blob/beb9a1e3d5310c25f8b73c397c6dba1e88c034e2/research/replication_priorities/time_before_event/PROTOCOL.md) · [Frozen forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/blob/a58d8e35c67c2b4bfcba07d4e1b06c540a1b63fb/research/replication_priorities/time_before_event/forecasts.csv) · [Historical inputs](https://github.com/difflabai/osteoporosis-perturb-gan/tree/5742479d336f0cf20c71fdd760ab7ebd28da7111/research/event_free_time)

| Forecast | Arm error (percentage points) | Forecast gain (days) | Absolute gain error (days) |
| --- | ---: | ---: | ---: |
| Mean of all eight early intervals | 0.09 | 2.53 | 0.46 |
| Mean of four recent intervals | 0.04 | 2.88 | 0.11 |
| No future events | 0.45 | 1.70 | 1.30 |
| Weibull from early follow-up | 0.15 | 1.38 | 1.62 |
| Transfer of observed historical rates | 0.06 | 3.43 | 0.44 |
| ParticleGAN primary | 0.11 | 1.85 | 1.14 |
| ParticleGAN challenger | 0.11 | 1.86 | 1.13 |
| Transfer of historical ParticleGAN rates | 0.11 | 1.87 | 1.12 |

Using the four most recent early intervals gave the smallest errors on both measures. The difference between that forecast and the observed later-half gain was 0.11 days, smaller than the resolution of the plotted data. None of the three ParticleGAN forecasts beat every simple comparator on both measures. The decision rule therefore gives no reason to prefer the model for extrapolating this trial. Differences in absolute days across diseases depend on the event and follow-up window. [Scores](scores.csv)

## How much gain is supported?

| Through 36 months | Estimate |
| --- | ---: |
| Additional days before first event | 4.0 |
| Approximate 95% sampling interval (days) | −0.2 to 8.1 |
| Sampling interval allowing for risk-table and tracing choices (days) | −1.2 to 9.1 |

The trial supports fewer first hip fractures with yearly zoledronic acid. An average gain of one week in hip-fracture-free time remains uncertain. The event-time calculation weights an early fracture more heavily because it removes more fracture-free days within three years. The trial’s hazard ratio of 0.59 (95% CI 0.42–0.83) and three-year risks of 1.4% versus 2.5% answer different questions. A censored hip-fracture endpoint also leaves time alive, later disability and recovery after fracture unresolved. [HORIZON PFT](https://www.nejm.org/doi/full/10.1056/NEJMoa067312)

The risk counts come from the hip-fracture panel in the original journal figure. Pairing those counts with a second reading of the journal’s own vector curves gave 3.6 extra days, with an approximate interval of −0.3 to 7.5. Both readings use the same women. [Journal Figure 2B](https://www.nejm.org/doi/full/10.1056/NEJMoa067312) · [FDA Figure 1](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021817s032lbl.pdf#page=27) · [Journal figure sensitivity](journal_precision.csv)

### How much of the later gain was already present?

| From 18 to 36 months | Days |
| --- | ---: |
| Additional event-free time averaged over the original groups | 3.0 |
| Contribution from the difference in event-free proportions at the midpoint | 1.7 |
| Contribution from subsequent differences among those still event-free | 1.3 |
| Mean remaining time in the active arm among midpoint survivors | 546.1 |
| Mean remaining time in the comparison arm among midpoint survivors | 544.8 |

Of the 3.0 additional days during months 18–36, 1.7 came from the difference in the proportion still hip-fracture-free at month 18 and 1.3 from the subsequent shapes of the curves. The frozen primary ParticleGAN forecast assigned 0.2 days to the subsequent shapes. Extrapolating the four most recent early intervals gave 1.2 days. Those discrepancies are small relative to the sampling uncertainty.

The conditional difference among survivors was 1.3 days (approximate 95% interval −0.0 to 2.7). A prior event removes a person from this comparison. Randomization at baseline does not make these two survivor groups comparable at the midpoint. We computed each contribution symmetrically using the average of the two arms’ conditional remaining times or midpoint survival probabilities, respectively. The two contributions sum to the randomized groups’ later difference. All eight frozen forecasts appear alongside the observed figures. [Decomposition and forecasts](later_components.csv) · [Conditional intervals](midpoint_survivors.csv)

### Does extending annual treatment beyond three years prevent more hip fractures?

HORIZON rerandomized 1,233 women who had already received three years of zoledronic acid. Another three years of active treatment versus placebo gave a hip-fracture hazard ratio of 0.90 (95% CI about 0.3 to 2.5). The comparison leaves substantial uncertainty in both directions. Continuing treatment reduced new vertebral fractures identified on radiographs, with 14 of 469 versus 30 of 486 among women assessed. These are the outcomes most directly relevant to the continuation decision. Extrapolating the original three-year gain in hip-fracture-free days would assume a benefit the extension could not establish. [Randomized extension, Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3427916/)

### How the uncertainty was estimated

We combined the traced survival decrements with each arm’s published number still at risk. We approximated Greenwood’s restricted-mean variance using the area remaining after each decrement and added the two independent arm variances. The estimate assumes noninformative censoring and a normal approximation. Individual event and censoring times were unavailable. We repeated the calculations with each bracketing risk count and both digitization grids. The last row of the first table uses the wider count assumption on both grids and allows opposing vertical shifts of one pixel. It describes sensitivity to these choices and has no guaranteed coverage. The 0-, 7-, 30- and 60-day benchmarks are illustrative. [Methods and formula](https://journals.sagepub.com/doi/10.1177/17407745241254995) · [Analysis plan](https://github.com/difflabai/alz-perturb-gan/blob/89125fd445603dd3c5a57ade6c4f8801ffd8ee44/research/replication_priorities/time_before_event/PRECISION_PROTOCOL.md) · [Variance and endpoint results](precision.csv) · [Source counts](at_risk.csv) · [Benchmark comparisons](day_benchmarks.csv)

## Reproduction

Run from the repository root in the shared training environment with pandas and Pillow. Install Poppler for the FDA figure and PyMuPDF for the journal check. Figure extraction verifies the original image digest and also accepts a local copy through `--image`. The figure coordinates and endpoint definitions are in the design file. The training command checks the installed package against the current PyPI wheel and the ALZ settings against the pinned formulation. The separate figure check uses PyMuPDF and accepts the downloaded journal PDF through `--pdf`. [Study design](design.json) · [Training environment](../risk_readout/README.md) · [Formulation](../inputs/formulation.json)

```sh
study=research/replication_priorities/time_before_event
python3 -B "$study/read_curve.py" early
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$study/fit_hazards.py" "$setting" "$seed" --check-pypi || exit 1
  done
done
python3 -B "$study/forecast.py"
python3 -B "$study/read_curve.py" later
python3 -B "$study/read_curve.py" dense
python3 -B "$study/score.py"
python3 -B "$study/precision.py"
python3 -B "$study/check_precision.py"
python3 -B "$study/check_journal_figure.py"
```
