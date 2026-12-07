# Can a clinic reduce late denosumab doses and prevent fractures?

Two US clinics reported fewer late repeat doses after changing who took responsibility for scheduling. In Colorado, structured orders and renewal reminders were followed by **114 fewer late doses per 1,000 completed repeat intervals**. In Pennsylvania, a pharmacist maintained a list of patients due, contacted them about laboratory work at month five, and notified the clinical team to schedule the next injection. Its reported late-dose fraction fell from 20.8% to 4.9%. Neither study established how many fractures the scheduling change prevented. [Colorado study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8842832/) · [Pennsylvania study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13447343/)

![Proportion of repeat doses that were late at two clinics and excess vertebral fractures associated with short and long delays in the separate UK cohort](timing.png)

## What a clinic can act on

A registry of all patients coming due would let staff follow a missed appointment through to a completed dose, a documented clinical decision to stop or switch, a transfer of care, or an unresolved delay. Both clinic studies mostly captured people who returned. Colorado excluded 195 one-dose recipients and 276 intervals straddling the rollout. Among completed intervals, 227/944 before and 60/475 after were over 214 days. Under a sensitivity calculation, 72 additional missed post-rollout intervals with no corresponding omissions before rollout would erase the measured timing improvement. Those 72 are hypothetical. Pennsylvania used a 210-day threshold and excluded people whose outside injections lacked dates.

A planned stop requires its own clinical review. Among women with follow-up spine imaging after discontinuing trial treatment, 34/475 had multiple vertebral fractures after denosumab and 12/327 after placebo. Selection for imaging, treatment duration and follow-up differed. In a smaller randomized switch trial, three of 76 assigned zoledronate and none of 25 continuing denosumab had a documented vertebral fracture. The comparison leaves substantial uncertainty about fracture protection after switching. NOGG recommends planning subsequent antiresorptive therapy before stopping denosumab. [Discontinuation analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC10092421/) · [Randomized switch study](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2825942) · [NOGG guidance](https://www.nogg.org.uk/full-guideline/section-6-pharmacological-treatment-options)

## How much difference might shorter delays make?

The UK study followed 2,594 patients contributing 6,144 eligible injections. It compared timing strategies using weighted records and followed people for six months from the due date. Delays of 4–16 weeks were associated with 1.4 additional vertebral fractures per 1,000 relative to on-time dosing (95% CI −0.6 to +2.4). For delays over 16 weeks the excess was 7.9 per 1,000 (+1.1 to +16.6). Estimated hip-fracture excess with long delay was +3.7 (−2.3 to +11.9). The long-delay group included people who had yet to receive the next dose by the end of follow-up. [UK cohort, table 2](https://livrepository.liverpool.ac.uk/3095578/1/authors%20copy.pdf)

Korean claims from 149,199 women gave vertebral fracture rates of 1.04 per 100 case-years at 181–210 days between injections, 1.41 at 211–270 days, 2.31 at 271–360 days and 2.59 at 361 days or later. The study followed fracture diagnoses up to six months after the subsequent administration. The claims definitions, population and timing differ from the UK comparison. These are observational associations. [Korean cohort, table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11695474/)

If all 114 fewer late intervals per 1,000 reflected a scheduling effect and the UK differences were causal and transferable, moving exclusively short delays would imply **0.16 fewer vertebral fractures per 1,000 eligible appointments** over six months. Moving exclusively long delays would imply **0.90**. A separate scenario uses the Pennsylvania distribution of 26 late doses. Interpreting the plotted bin labels as upper limits, 9–11 exceeded the UK long-delay threshold, allowing for calendar months and the reported range and mean. If the appointments moved in Colorado had that mixture and the remainder were UK short delays, the projection is **0.42–0.47 per 1,000**. These are scenarios using point estimates. The true scheduling effect could be zero. [Reconstructed source counts](clinic.json) · [Impact calculations](results.json)

Colorado reported 10 affected patients in 609 person-years before rollout and five in 322 after, giving 16.4 and 15.5 per 1,000 person-years. The rate ratio was 0.95 (interval 0.25–3.04 under independent Poisson sampling). The same 197 patients contributed to both periods. The summary counts five and two fracture occurrences after a late dose, while the case listing flags eight and four patients as delay-related. The paper gives no reconciliation. It lists 18 and seven individual fractures among the ten and five affected people. Counts of individual fractures, affected people and temporally associated events answer different questions. [Colorado tables 2 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8842832/)

## Did ML improve the forecast?

Four fits used the latest ParticleGAN 0.16.2 wheel and the identical ALZ Unified v17 formulation. Both variants and both seeds assigned the same binary late-dose fraction before and after Colorado's program at 3,000 updates. The primary forecast therefore carried Pennsylvania's local baseline forward. Each dose was the unit for the timing metric. Repeated doses, generated draws and seeds add no independent patients. This was a retrospective comparison across different programs and calendar periods. The protocol discloses earlier source access. All fitted states and transfer rules were archived before extracting the Pennsylvania numbers. [Protocol](PROTOCOL.md) · [Frozen estimates](forecasts.json)

| Prediction for Pennsylvania after rollout | Late doses | Absolute error vs reported 4.9% |
| --- | ---: | ---: |
| Primary ParticleGAN using local baseline | 20.8% | 15.9 points |
| Apply Colorado's observed post/pre risk ratio | 10.9% | 6.0 points |
| Use Colorado's observed post rate directly | 12.6% | 7.7 points |

Pennsylvania's text describes its baseline both as the fraction of patients ever missing a dose and as an administration rate. The paper gives no matched pre/post numerators and denominators for 20.8% and 4.9%. We also read all 26 completed runs from its process chart. Baseline fractions were 9/57 using the displayed 2021 runs and 15/87 using all runs before the visible process shift. Subsequent fractions were 11/160 through the last delayed dose and 11/238 including the final 78 on-time administrations. These are chart-based sensitivity analyses. The empirical risk ratio beat ParticleGAN in all four combinations. The counseling table's 2/108 and 24/343 are different groups with different exposure to counseling and both had access to subsequent outreach. [Verified chart inputs](clinic.json) · [Scores under each denominator](results.json)

## Reproduce

From this directory, use the shared training environment with NumPy, SciPy, Pillow, Matplotlib and Poppler. The original images, articles and UK author manuscript are fetched by hash. Running each training command again checks every archived model array and draw.

```bash
python -B sources.py
python -B clinic.py
for variant in primary challenger; do
  for seed in 22 251; do python -B fit.py "$variant" "$seed"; done
done
python -B forecast.py
python -B score.py
python -B verify.py
python -B figure.py
```
