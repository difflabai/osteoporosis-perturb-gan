# Canagliflozin, fracture risk and kidney protection

For people with type 2 diabetes and albuminuric chronic kidney disease matching CREDENCE, 100 mg of canagliflozin daily prevented major kidney or cardiovascular outcomes. The trial recorded 67 people with a first fracture on canagliflozin and 68 on placebo. A history of fracture identified people at higher underlying risk. It did not reliably identify an excess from treatment. The fracture signal in the original CANVAS trial remains relevant to the prescribing warning. These trials give no evidence of improved bone strength, walking or independence. [CREDENCE](https://doi.org/10.1056/NEJMoa1811744) · [Fracture risk analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC9168808/) · [INVOKANA prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b9057d3b-b104-4f09-8a61-c61ef9d4a3f3)

![First fractures over time in three trials and absolute outcome differences in CREDENCE](fracture_and_kidney.png)

## What was gained, and what harm remains plausible?

CREDENCE randomized 4,401 people with eGFR 30 to under 90 mL/min/1.73 m² and urine albumin-to-creatinine ratio above 300 to 5,000 mg/g, already receiving a stable tolerated ACE inhibitor or ARB. Mean age was 63, 34% were women and median follow-up was 2.62 years. The trial stopped early for efficacy. The absolute differences below compare the fractions with recorded events over trial follow-up. They are distinct from fixed-time survival estimates. Intervals are approximate independent-arm Newcombe 95% intervals for risk differences. [Registry and rates](https://clinicaltrials.gov/study/NCT02065791?tab=results) · [Source counts and intervals](clinical_counts.csv)

| Outcome | Canagliflozin / placebo, people | Difference per 1,000, active minus placebo |
|---|---:|---:|
| First kidney failure, doubled creatinine, renal or cardiovascular death | 245/2,202 vs 340/2,199 | −43.4 (−63.4 to −23.3) |
| Kidney failure | 116/2,202 vs 165/2,199 | −22.4 |
| Serum creatinine doubled | 118/2,202 vs 188/2,199 | −31.9 |
| Renal death | 2/2,202 vs 5/2,199 | −1.4 |
| Cardiovascular death | 110/2,202 vs 140/2,199 | −13.7 |
| First adjudicated fracture | 67/2,200 vs 68/2,197 | −0.5 (−10.8 to +9.8) |
| Diabetic ketoacidosis | 11/2,200 vs 1/2,197 | +4.5 (+1.5 to +8.5) |

Primary event rates were 43.21 versus 61.24 per 1,000 person-years, hazard ratio 0.70 (95% CI 0.59–0.82). The renal-specific composite also favored canagliflozin, 153 versus 224 people and HR 0.66 (0.53–0.81). Component counts can overlap. The fracture HR was 0.98 (0.70–1.37). The label reports lower-limb amputation rates of 12.3 versus 11.2 per 1,000 person-years in CREDENCE and higher rates with canagliflozin in both CANVAS trials. Ketoacidosis used an on-treatment safety window, while fractures were collected on study. Risk can differ in advanced kidney disease, on dialysis and in severe osteoporosis; the trial did not select patients by bone density. [Trial and safety windows](https://doi.org/10.1056/NEJMoa1811744) · [Registered efficacy rates](clinical_rates.csv) · [Product label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b9057d3b-b104-4f09-8a61-c61ef9d4a3f3)

**How many different people experienced either outcome?** The overlap between first fracture and the primary kidney/cardiovascular outcome is unpublished. Across every possible overlap, including both possible fracture statuses for the two people per arm outside the safety set, between 245 and 314 active recipients and between 340 and 410 placebo recipients had either recorded outcome. This gives **12.0 to 75.2 fewer people per 1,000** on treatment in the observed cohort. Sampling uncertainty is wider. The outer envelope of approximate 95% risk-difference intervals across those configurations runs from 9.0 more to 96.1 fewer per 1,000. These bounds do not identify an individual who avoided an event, and they describe outcomes during observed follow-up. [Overlap calculation](overlap_bounds.csv)

**If the two outcomes have different consequences.** For an illustrative score, count a primary endpoint as one and a fracture as 0.5, 1, 2, 4 or 10. A person can incur both. At equal weights the point gain was 43.8 weighted outcomes per 1,000. An approximate conservative interval allowing arbitrary outcome dependence and both missing fracture statuses was +8.1 to +79.6. At a fracture weight of two it was −4.2 to +93.0. Its lower bound reaches zero at a weight of 1.66. We paired two 97.5% marginal Newcombe intervals using Bonferroni. These weights express hypothetical preferences. They omit ketoacidosis, amputations and other outcomes, and cannot be applied to a particular person without that person's outcome risks and values. [All weights and uncertainty](preference_weights.csv)

## Why the fracture warning persists

CANVAS found 350 first fractures among 4,327 people, hazard ratio 1.55 (1.21–1.97). CANVAS-R found 146 among 5,807, HR 0.86 (0.62–1.19), interaction P=0.005. Low-trauma fracture HRs were 1.56 (1.18–2.06) and 0.76 (0.52–1.12), interaction P=0.003. The lower-limb estimates were 1.47 (1.02–2.11) and 0.80 (0.49–1.30). A lower-limb category does not isolate hip fractures. CREDENCE recorded 32 lower-limb fractures per arm, 18 versus 21 upper-limb and 3 versus 6 spinal fractures. The randomized exposure and endpoint definitions matter when assessing fracture concerns in patients with osteoporosis. [CANVAS and CANVAS-R](https://pmc.ncbi.nlm.nih.gov/articles/PMC6731200/) · [Trauma, site and fall outcomes](canvas_outcomes.csv) · [CREDENCE sites](fracture_sites.csv)

CANVAS rates per 1,000 person-years were 10.9 on placebo, 15.9 on 100 mg and 17.9 on 300 mg. The between-dose test for all fracture was P=0.34. In CANVAS-R, 73% increased to 300 mg, and mean follow-up was 108 weeks, versus 296 in CANVAS. In the first year alone the CANVAS rates were 21.59 versus 14.93 for pooled active versus placebo, while CANVAS-R had 11.17 versus 16.16. The difference began while both trials still had substantial follow-up. CANVAS recorded more fall adverse events with 300 mg than with 100 mg (between-dose P=0.01), but falls were incompletely ascertained. Volume depletion was more frequent in CANVAS, HR 1.44 (1.09–1.90); CANVAS-R gave 1.02 (0.61–1.70). An independent 104-week trial in older adults found a placebo-adjusted hip BMD decline of 0.9% at 100 mg and 1.2% at 300 mg, without a significant change at other measured sites. These observations do not establish that dose, falls or bone-density changes explain the discrepancy. [Timing and fall analyses](https://pmc.ncbi.nlm.nih.gov/articles/PMC6731200/) · [Randomized bone-density trial](https://pubmed.ncbi.nlm.nih.gov/26580234/)

## Who is at higher risk?

In CREDENCE the model including traditional factors associated a prior fracture with a 2.29-fold hazard of subsequent fracture (1.59–3.29). Older age and female sex were also prognostic. Among people with a prior fracture, the active and placebo rates were 24.93 and 20.78 per 1,000 person-years, HR 1.22 (0.66–2.25), based on 42 first fractures. Without that history the rates were 9.38 and 10.30, HR 0.91 (0.60–1.36), based on 93 fractures. The interaction P value was 0.43. The CANVAS Program reported HR 1.25 in both history groups, interaction P=0.78. A clinically important excess in the prior-fracture subgroup remains compatible with CREDENCE. Absolute kidney benefit in that subgroup was unavailable, limiting a subgroup-specific tradeoff. [CREDENCE subgroup figure](https://pmc-oa-opendata.s3.amazonaws.com/PMC9168808.1/9998891.f2.jpg) · [CANVAS subgroup figure](https://pmc-oa-opendata.s3.amazonaws.com/PMC6731200.1/125_2019_4955_Fig2_HTML.jpg)

One result in the supplement warrants attention. The sex interaction was P=0.01 in CREDENCE, with fracture HR 0.64 (0.40–1.02) for women and 1.55 (0.93–2.56) for men. The CANVAS Program estimates ran in the opposite order, 1.42 (1.08–1.87) for women and 1.14 (0.87–1.48) for men, interaction P=0.18. Applying Holm's procedure to CREDENCE's ten printed interaction P values gives approximately 0.10 for sex. The figure labels some boundaries imprecisely; arm-specific subgroup denominators were not printed. Background fracture risk is relevant to care, and these trials provide insufficient support for a sex- or fracture-history-based rule to withhold kidney-protective treatment. [All CREDENCE strata and rates](renal_subgroups.csv) · [Multiplicity check](interactions.csv)

## Did the frozen CANVAS forecast transfer?

The training input comprised 24 half-year fracture-hazard increments from one trial, covering placebo and both fixed doses over four years. We used the latest PyPI ParticleGAN 0.16.2, exact shared ALZ Unified v17 settings, 3,000 updates and two seeds per variant. We locked numerical predictions for both external trials before measuring their curves. The public headline effects were already known. For CANVAS-R we prespecified the mean of the two fixed-dose hazards as an approximation to its titration policy. The 100-mg forecast matched the randomized CREDENCE dose. Generated draws add no patients. [Protocol](PROTOCOL.md) · [Numerical lock](https://github.com/difflabai/osteoporosis-perturb-gan/tree/6480a52f58260a131f6e8e1929b6874b378f4b71/research/canagliflozin_fracture)

Errors below use absolute differences per 1,000 people, averaged over five half-year readings. The middle measure scores the active-minus-placebo difference. The third supplies the target placebo curve and transfers only the source cumulative hazard ratio. Patient sampling uncertainty is distinct from figure-reading uncertainty. [All forecasts, both doses, checkpoints, seeds and repeats](forecast_errors.csv)

| Source method | CREDENCE arm / difference / anchored error | CANVAS-R arm / difference / anchored error |
|---|---:|---:|
| ParticleGAN primary | 5.97 / 1.91 / 1.84 | 4.95 / 7.37 / 7.39 |
| ParticleGAN challenger | 6.19 / 1.96 / 1.88 | 5.12 / 7.56 / 7.58 |
| Carry over matched source curves | 7.63 / 11.93 / 11.11 | 9.00 / 17.84 / 20.82 |
| Constant four-year source hazards | 4.32 / 7.93 / 7.96 | 7.92 / 15.84 / 18.89 |
| Predict zero added fracture risk | 1.85 / 1.45 / 1.45 | 3.26 / 6.37 / 6.37 |

At 2.5 years for CREDENCE, the primary forecast 3.99% active and 3.82% placebo. Both observed risks were about 2.9%. In two visits the active stroke was obscured by placebo, so we used the shared stroke and allowed two pixels per arm at every visit. The difference in error between the primary and zero-excess model could range from −0.99 to +0.99 per 1,000 within these reading bounds. In CANVAS-R the primary had 1.00 more error per 1,000 under every tested reading perturbation. At 130 weeks CANVAS-R had only 380 active and 360 placebo still at risk. Its last placebo step is sensitive to a shift of approximately one week. Through two years the active curve also lay below placebo. The PDF-native images independently reproduced 34 arm readings within 0.75 per 1,000. The primary missed its prespecified advancement criterion. [Readings](external_curves.csv) · [Independent PDF measurements](pdf_check.csv) · [Reading sensitivity](curve_sensitivity.csv)

## Reproduction

Run these commands from this directory with the shared ALZ environment, the project’s numerical and plotting packages, lxml, Pillow and Poppler’s pdfimages. Commands compare the committed data with fresh extraction or refitting. Add the write flag to recreate outputs. Primary publications, the prescribing information and the registry provide the event counts; the sources of the two manual safety rows are labeled in the table.

```bash
python -B source.py
for variant in primary challenger; do
  for seed in 22 251; do
    python -B fit.py "$variant" "$seed"
  done
done
python -B forecast.py
python -B evaluate.py
python -B decisions.py
python -B sensitivity.py
python -B figure.py
```
