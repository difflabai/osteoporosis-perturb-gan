# Can a model identify when bone-density monitoring matters after denosumab?

**Keep bone-density monitoring in the next treatment comparison.** The two six-month periods selected by ParticleGAN missed all three held-out repeat infusions that the Swiss trial figure attributed to density loss alone. A simpler rule based on the dates of all training repeats retained two. In a separate Danish trial, nine participants received another infusion at month 24 for density loss, while nobody reached the trial’s CTX or fracture criteria for retreatment during year two. Neither study tested the consequences of removing a scan. [Swiss trial and Fig. 2](https://doi.org/10.1007/s00198-026-08115-1) · [Danish two-year randomized study](https://doi.org/10.1002/jbmr.4305) · [Scored decisions](decisions.csv)

![Repeat infusions attributed to density loss alone and lumbar spine changes on two follow-up clocks](timing.png)

## What did inference add?

Among 44 post-menopausal Swiss women previously treated with denosumab for a mean of 4.9 years, 34 were assigned to zoledronate at six months, at nine months, or after a laboratory or bone-density trigger. Ten previously exposed to bisphosphonates entered a separate monitoring group. The initial six-month visit is month zero in the chart. Follow-up criteria included CTX above 644 ng/L, at least 5% spine or hip density loss, or a qualifying fracture. Five women in the nine-month group received an early first infusion. Assignment therefore compares strategies with rescue available. [Trial](https://doi.org/10.1007/s00198-026-08115-1)

We trained 12 ParticleGAN fits on 24 repeat infusions in the scheduled-dose groups, using the ALZ Unified v17 formulation and the current published 0.16.2 wheel. Separate distributions estimated timing by recorded trigger. Only three training repeats were triggered solely by density loss, all in the six-month arm. We froze the two-window forecasts before numeric extraction of reserved events. The figure, its symbols and group results were already public and visible during design. This is retrospective validation across arms of one trial. [Protocol](PROTOCOL.md) · [Source events](source_events.csv) · [Forecasts](window_probabilities.csv) · [Frozen choices](frozen_windows.csv)

| Monitoring rule, with CTX available throughout | Windows in months from baseline | Trigger-based group, density-only repeats retained | Prior-bisphosphonate group, density-only repeats retained |
| --- | --- | ---: | ---: |
| CTX alone | None | 0/2 | 0/1 |
| ParticleGAN, final two-seed ensemble | 0–<6 and 24–<30 | 0/2 | 0/1 |
| Observed density-only dates from training | 0–<6 and 24–<30 | 0/2 | 0/1 |
| Observed dates of all repeats from training | 6–<18 | 1/2 | 1/1 |
| Two windows drawn at random, expected | Any two of five | 0.8/2 | 0.4/1 |
| All windows | Entire trial window | 2/2 | 1/1 |

The final primary seeds agreed, but missed months 14.8 and 18.9 in the randomized monitoring group and month 15.6 in the separate prior-exposure group. Counting every repeat made the rule look better, with 13/15 and 6/7 retained, because CTX was positive for the other events. The final challenger ensemble also missed all three. One challenger seed selected the last two windows and found one. At 750 updates the primary ensemble also found one. Moving the boundaries half a month altered some choices. Uniform timing forecasts had lower density-only Brier error than either final ensemble in both groups. There is no basis here for reducing follow-up to two periods. [Checkpoints, boundaries and ties](decisions.csv) · [Probability errors](brier.csv)

**Source limits.** The two independent figure readings reproduced the 26, 20, 26 and 15 infusions reported by arm and agreed on every square and fill state. The figure shows ten first infusions for eleven women assigned to the nine-month strategy. In the prior-exposure group, eight first plus seven repeat markers match the overall infusion count, but the paper also reports that only three women received multiple infusions and gives a range of one to two per treated woman. Those details cannot all describe the same patient histories. The reported ranges of infusion dates include later hollow markers. Ignoring fill altogether, the selected windows include just two of the six density-only markers in the held-out groups, both early first-dose markers. Visit and scan times varied with strategy and initial infusion. The drawing supplies neither participant identifiers nor each person’s visits without a trigger. It cannot establish the proportion of people safely monitored, a scan count saved, or a causal effect of earlier retreatment. [Figure counts](figure_counts.csv) · [Target events](target_events.csv) · [Swiss trial](https://doi.org/10.1007/s00198-026-08115-1)

## Does the early-switch model predict the size of spine loss?

Four previously trained ParticleGAN fits used paired Italian observations from 44 recoverable participants out of 52. Zoledronate was given six to seven months after denosumab and bone density was measured on average 17 months after denosumab discontinuation. We replayed unconditional spine predictions against the Swiss and Danish early-switch groups. This secondary comparison was specified after the trial summaries were known. Redosing practices and measurement times differed among studies. [Italian cohort](https://doi.org/10.1210/clinem/dgae224) · [Archived training data and fits](../denosumab_ctx_dxa/README.md) · [All seeds and checkpoints](clinical_scores.csv)

| Forecast | Predicted mean change | Error against Danish mean of −4.8% | Average absolute error across Swiss quartiles |
| --- | ---: | ---: | ---: |
| No change | 0.00% | 4.80 points | 4.39 points |
| Italian observations | −4.65% | 0.15 points | 0.45 points |
| Final primary ensemble | −4.59% | 0.21 points | 1.41 points |

Both source-based forecasts anticipated substantial residual loss after the early switch. The empirical cohort better represented the Swiss spread. The reported Swiss quartiles were −6.77%, −4.71% and −1.69%. The ensemble predicted −5.22%, −4.93% and −4.15%. The Danish standard error was 0.7 points, much larger than the difference in mean error between these two forecasts. The matching final challenger ensemble in this secondary analysis adds no independent evidence. None of these scores estimates which woman benefits from another infusion. [Swiss supplemental Tables 1 and 2](swiss_bmd.csv) · [Danish registry outcomes](danish_outcomes.csv)

## Does waiting until month nine improve the treatment choice?

At one year after the **common baseline** (actual follow-up 10–15 months), median Swiss lumbar density had changed by −4.71% in the six-month arm, −8.25% in the nine-month arm and −8.13% in the trigger-based arm. The corresponding values one year after the **first infusion** were −4.71%, −4.77% and −3.15%. The common-clock medians favored the early strategy by 3.54 and 3.42 percentage points. Between-group differences were statistically inconclusive. Subtracting medians on different clocks would not recover an individual’s loss while waiting. The trial detected no vertebral or clinical fracture. Of 44 participants, 22 had at least one adverse event considered possibly, probably or definitely drug-related, and 34% experienced flu-like symptoms. [Swiss outcomes](swiss_bmd.csv) · [Swiss trial](https://doi.org/10.1007/s00198-026-08115-1)

In Denmark, 61 patients were randomized to analogous strategies. The one-year **post-infusion** mean spine changes from trial baseline were −4.8%, −4.1% and −4.7%. At two years they were −4.0%, −4.1% and −4.3%. Two morphometric vertebral fractures were recorded in the nine-month arm. Few events and different monitoring thresholds limit comparison of fracture benefit. These data support retaining an early-switch comparator and measuring loss from the same starting date in every group. They do not establish that a particular follow-up schedule prevents fractures. [Danish randomized trial](https://doi.org/10.1002/jbmr.4098) · [Second year](https://doi.org/10.1002/jbmr.4305) · [Posted results](https://clinicaltrials.gov/study/NCT03087851?tab=results)

## Replay

From this directory, use the repository’s ParticleGAN 0.16.2 training environment plus OpenCV, NumPy, SciPy, pandas, Pillow, Matplotlib and Poppler. The source readers download and hash-check the original files. Default commands compare recovered records and outputs with the committed versions.

```sh
mkdir -p /tmp/zoledronate-timing
python -B events.py /tmp/zoledronate-timing/swiss.pdf source
python -B events.py /tmp/zoledronate-timing/swiss.pdf target
python -B forecast.py
python -B score.py
python -B clinical.py /tmp/zoledronate-timing
python -B verify.py /tmp/zoledronate-timing/swiss.pdf
python -B figure.py
```

To reproduce a saved fit, run `python -B fit.py density primary 22` or substitute another recorded trigger, setting and seed. The fit checks the current published wheel and ALZ specification, then compares every saved array. Two fresh refits covered different triggers, settings and seeds. The independent full-page render agreed on the dates of all 87 symbols within 0.021 months. An independent calculation from the simulated dates reproduced final ensemble window probabilities and retained triggers at all three boundary offsets. [Training](fit.py) · [Independent verification](verify.py)
