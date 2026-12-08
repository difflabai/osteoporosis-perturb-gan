# Blood-pressure drug choice and first hip or pelvic fracture hospitalization

For older adults with hypertension who need treatment, ALLHAT supplies a small fracture benefit to weigh when chlorthalidone and another drug are otherwise reasonable choices. Its five-year estimates were **13.3 first hip or pelvic fracture hospitalizations per 1,000 on chlorthalidone and 16.5 on amlodipine or lisinopril**. The separate comparison was clearest against lisinopril. Whether switching from hydrochlorothiazide prevents fractures remains open. In the large randomized switch trial, hypokalemia increased. The evidence gives no basis to start a diuretic as stand-alone osteoporosis treatment. [ALLHAT fracture study](https://doi.org/10.1001/jamainternmed.2016.6821) · [Randomized switch trial](https://doi.org/10.1056/NEJMoa2212270)

![Hospitalized fracture risk over five years and late differences predicted by ParticleGAN and the last four training quarters](fractures.png)

## Absolute benefit and duration in ALLHAT

The post hoc fracture analysis covered 22,180 hypertensive participants with cardiovascular risk factors and linked hospital claims. Mean age was 70.4. Participants were randomized to first-line chlorthalidone 12.5–25 mg, amlodipine 2.5–10 mg or lisinopril 10–40 mg daily with additional agents as needed. Over a mean 4.9 years, 135 of 10,174 assigned chlorthalidone and 203 of 12,006 assigned either comparator had a first hip or pelvic fracture hospitalization. The five-year cumulative rates account for censoring. The adjusted hazard ratio was 0.79 (95% CI 0.63–0.98) against both comparators pooled, 0.75 (0.58–0.98) against lisinopril and 0.82 (0.63–1.08) against amlodipine. The individual intervals overlap. Fracture site, ascertainment and drug assignment matter when transferring these findings. [Trial table, Figure 2 and supplement](https://doi.org/10.1001/jamainternmed.2016.6821)

| Cohort and horizon | Chlorthalidone per 1,000 | Pooled comparator per 1,000 | Fewer per 1,000 | Mean extra days free of the fracture endpoint |
| --- | ---: | ---: | ---: | ---: |
| In trial, 1 year | 1.9 | 2.4 | 0.5 | 0.10 |
| In trial, 2.5 years | 6.0 | 7.1 | 1.1 | 0.40 |
| In trial, 3 years | 6.9 | 8.7 | 1.7 | 0.72 |
| In trial, 4 years | 10.3 | 11.9 | 1.6 | 1.28 |
| In trial, 5 years | 13.4 | 16.5 | 3.2 | 2.07 |
| Extended cohort, 5 years | 15.1 | 18.5 | 3.4 | 1.41 |
| Extended cohort, 7 years | 24.9 | 29.0 | 4.1 | 4.67 |
| Extended cohort, 9 years | 39.5 | 44.7 | 5.2 | 7.45 |

Values above come from the original vector traces. Across the ten annual arm readings, the largest difference from the printed in-trial table was 0.13 per 1,000. In a separately encoded copy of the same figure all quarterly contrasts and integrated differences agreed within 0.001 per 1,000 and 0.001 day. Moving each arm’s reading by up to 0.01 year changes the year-four contrast by up to 0.38 per 1,000 and the year-five contrast by less than 0.01. These are extraction checks. Sampling uncertainty is substantially larger and is represented by the trial hazard-ratio intervals. The two-day estimate averages across everyone, including the many people who had no fracture. The analysis censored deaths. Time alive without fracture would require joint fracture and death information. [Curve estimates, sensitivity and risk sets](curve_outcomes.csv) · [Printed annual rates](table_check.csv) · [Second rendering](render_check.csv)

The extended cohort included 16,622 Medicare participants with continued ascertainment. Mean total follow-up was 7.8 years. Original assignment predicted a lower cumulative rate at nine years, but the adjusted hazard ratio over the full period was 0.87 (0.74–1.03). Treatment after the trial was unrestricted and unmeasured. Even within the trial, 80.5%, 80.4% and 72.6% of the respective chlorthalidone, amlodipine and lisinopril groups reported taking the assigned medication or its class equivalent at five years. Figure 2 lists 5,053 and 5,941 at risk in the randomized curves at five years and 3,692 and 4,330 in the extended curves at nine. The extended cohort cannot establish a lasting effect of continuing chlorthalidone or an effect after stopping. [Original publication and supplementary tables](https://opus.lib.uts.edu.au/bitstream/10453/125448/1/01714638-201701000-00020.pdf)

## What did early fracture rates predict?

We fixed the design, then committed numeric predictions before extracting the late outcomes. The published direction of the overall comparison was already known. The first 2.5 years yielded ten quarterly cumulative-hazard increments per arm. They share patients and risk sets. Every forecast starts from the same observed arm risks at 2.5 years. For each arm we compared recent or long-run means, a common hazard across arms, linear extrapolation, and a fixed absolute difference with a common subsequent risk increment. The two ALZ configurations used conditional draws of the quarterly hazard. The table gives mean absolute errors across years 3, 4 and 5, with each arm and horizon weighted equally. [Protocol](PROTOCOL.md) · [Numeric forecast freeze](https://github.com/difflabai/osteoporosis-perturb-gan/commit/f339ae537e4f848654a9840b51c3d5b7136892e8)

| Frozen method | Arm risk error per 1,000 | Between-arm difference error per 1,000 |
| --- | ---: | ---: |
| Previous four quarters for each arm | **0.37** | **0.48** |
| All early quarters for each arm | 0.94 | 0.53 |
| Arm-specific linear trend | 0.84 | 0.53 |
| Both arms pooled | 0.97 | 1.09 |
| Hold the early risk difference fixed | 0.97 | 1.08 |
| ParticleGAN primary | 0.95 | 1.08 |
| ParticleGAN challenger | 1.00 | 1.07 |

At five years the primary predicted 1.10 fewer fractures per 1,000, the previous-four-quarters forecast predicted 2.43 and the published table showed 3.20. Scoring against the table preserved the winner on both measures. Primary between-arm errors at 750, 1,500 and 3,000 steps were 1.08, 1.06 and 1.08 per 1,000. A second sampling draw gave 1.08 at 3,000 steps. When training only on the first six quarters and evaluating quarters 7–10, the linear trend had the lowest arm and difference errors (0.48 and 0.43). A simple rule chosen using this early validation also beat both final ParticleGAN configurations on later risks and differences. With eight fits, two seeds and thousands of generated draws, there is still only one randomized fracture time course for this forecast comparison. Use observed trial outcomes for the treatment decision. [Locked predictions](late_forecasts.csv) · [All checkpoints, repeats, individual seeds and development results](forecast_errors.csv)

## Independent fracture, harm and bone-density evidence

- **Indapamide in HYVET.** Adults aged 80 or older with sustained systolic pressure of at least 160 mm Hg received indapamide SR 1.5 mg daily, with optional perindopril 2–4 mg, or matching placebo. First validated fractures occurred in 38/1,933 versus 52/1,912, a crude 7.5 fewer per 1,000 (95% interval 17.4 fewer to 2.1 more). The unadjusted time-to-fracture HR was 0.69 (0.46–1.05) and the adjusted HR was 0.58 (0.33–1.00). The trial stopped early for lower mortality after median follow-up of 1.8 years. Its fracture-site table classifies 55 femoral fractures by diagnostic certainty and pools treatment arms. The comparison supports the direction of a fracture benefit for another antihypertensive regimen. The drug, population and comparator differ from ALLHAT. [HYVET fracture report](https://doi.org/10.1093/ageing/afq071) · [Primary trial](https://doi.org/10.1056/NEJMoa0801369) · [Crude absolute contrasts](clinical_counts.csv)
- **Falls during ALLHAT.** A related analysis of 23,964 participants found 267 fall claims over mean follow-up of 4.9 years and no clear cumulative difference between assignments. During year one, amlodipine had more fall claims than chlorthalidone (HR 2.24, 1.06–4.74). The multiple comparisons, wide interval and low number of captured falls limit a causal explanation for the fracture finding. Both analyses come from ALLHAT. [Randomized-assignment fall analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC6739183/)
- **Switching from hydrochlorothiazide in the Diuretic Comparison Project.** In 13,523 older VA patients taking hydrochlorothiazide 25 or 50 mg, switching to chlorthalidone 12.5 or 25 mg gave similar major cardiovascular outcomes over median 2.4 years (10.4% versus 10.0%, HR 1.04, 0.94–1.16). Hypokalemia occurred in 406/6,756 after switching and 298/6,767 with continuation, **16.1 more per 1,000** (95% interval 8.6–23.6 more). The registry reports all-cause hospitalization and mortality as serious events, with no fracture-specific counts among the outcomes or adverse events. A fracture-specific analysis of these randomized groups with linked hospitalization and death times would address whether switching has a bone benefit. The ALLHAT benefit and DCP harm involve different choices and populations. [Trial](https://doi.org/10.1056/NEJMoa2212270) · [Registered outcomes and adverse-event counts](https://clinicaltrials.gov/study/NCT02185417?tab=results)
- **Hydrochlorothiazide in healthy older adults.** In the three-year LaCroix trial (320 normotensive adults aged 60–79), total-hip DXA changed by 0.79 percentage point more than placebo at 12.5 mg (95% CI −0.12 to 1.71) and by 0.92 point more at 25 mg (−0.001 to 1.85). A clinical or vertebral fracture occurred in 9/105 on placebo, 11/108 on 12.5 mg and 12/107 on 25 mg. The exploratory count intervals accommodate benefit and harm. Potassium supplementation was needed in 1, 3 and 22 people, respectively. A modest hip-density effect alone gives little guidance on clinical fracture reduction. [Original trial](https://pubmed.ncbi.nlm.nih.gov/11015164/) · [Count estimates](clinical_counts.csv)
- **Hydrochlorothiazide in NOSTONE.** Paired vertebral CT scans were available in 388/416 recurrent calcium-stone formers (mean age 48, 80% men). Over median 2.92 years mean T12–L3 attenuation fell by 6.4 HU on placebo and by 5.1, 4.1 and 4.8 HU on 12.5, 25 and 50 mg hydrochlorothiazide. The adjusted coefficients versus placebo were +0.37 (−1.74 to 2.47), +0.93 (−1.34 to 3.19) and +0.70 HU (−1.45 to 2.85). The dose-trend P value was 0.71. Figure 1 displays separate baseline and final distributions. The individual responder fraction requires paired values. Hip DXA in healthy older adults and vertebral CT attenuation in younger stone formers answer different questions. [NOSTONE density study, Figure 1 and Tables 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12097187/)

## Reproduction

Use the pinned study runtime, NumPy, Matplotlib and Poppler’s `pdftocairo`. The training entry point compares installed ParticleGAN source files with the current PyPI wheel and verifies the hash of the byte-identical ALZ Unified v17 formulation. The run used ParticleGAN 0.16.2, a common training-prefix standardization, two treatment labels, 3,000 steps, seeds 22 and 251, and 4,096 draws per arm per sampling repeat. Negative generated hazard increments are clipped at zero before taking their conditional mean. Each archive contains weights for the generator, critic and prior, the final standardized draws, checkpoint means, training quarters, arm labels, scaling and training data hash. Count intervals use the Newcombe hybrid Wilson score method for crude independent proportions. [Formulation](../replication_priorities/inputs/formulation.json) · [Runtime](../replication_priorities/risk_readout/requirements.txt) · [Eight fitted states](weights/)

Run from the repository root. Supply `--pdf PATH` to the curve, evaluation or rendering script to use a local copy of the corresponding hash-verified source. Each script checks stored output by default. The plot command regenerates the figure.

```sh
study=research/thiazide_fracture
python -B "$study/curves.py"
for cut in 6 10; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B "$study/fit.py" "$cut" "$variant" "$seed"
    done
  done
done
python -B "$study/forecast.py"
python -B "$study/evaluate.py"
python -B "$study/render_check.py"
python -B "$study/plot.py"
```
