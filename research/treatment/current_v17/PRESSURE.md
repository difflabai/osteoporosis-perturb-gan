# Does one blood pressure medicine prevent more fractures?

**We still can’t tell. Our model picked amlodipine. In a large trial, 22 people on it had a serious hip fracture recorded, compared with 20 on hydrochlorothiazide (HCTZ).** A gap of two people tells us very little. In a separate survey, HCTZ users had denser hip bones. We could not confirm fewer fractures. Neither medicine earns a new use from this test.

![Serious hip fractures were recorded for 20 of 5,757 people on HCTZ and 22 of 5,740 on amlodipine. The small apparent difference is uncertain.](../../../docs/pressure.svg)

## What the models contributed

We predicted which of two drugs would look better for bone, then checked the same pair in three public sources. Our [plan](PRESSURE_PLAN.md) and [choices](https://github.com/difflabai/osteoporosis-perturb-gan/blob/86097761f6d71f97f7e91bd865f92fcd43213361/research/treatment/current_v17/pressure/calls.csv) preceded retrieval of these counts. This is a retrospective check. We knew the publications and several related trial results.

* Google CellGemma used [five verified structures](pressure/panel.csv) and two descriptions of bone cells from [ParticleGAN 0.19.1](RELEASE.md). We predicted changes in gene activity. The profile for building bone favored HCTZ. The one for breaking down bone favored amlodipine by a larger margin. Their average picked amlodipine. Using measured profiles directly made the same choice.
* The first position of CellGemma’s answer alone picked HCTZ. Giving equal weight to predicted increases and decreases changed the answer. [All calls](pressure/checked.csv) · [Predictions](pressure/scores.csv)
* A simpler rule favored the thiazide family. We cannot score a win for either rule. On a related question we already knew, the combined model also picked lisinopril over **chlorthalidone**. [ALLHAT](https://pubmed.ncbi.nlm.nih.gov/27893045/) found fewer hip or pelvic fracture admissions with chlorthalidone during the trial. Its comparison with amlodipine was unclear. A result for chlorthalidone cannot establish one for HCTZ.

## How much can we learn from 42 people?

In [ACCOMPLISH](https://clinicaltrials.gov/study/NCT00170950?tab=results) both groups took benazepril. We used people affected by the exact serious event “Hip fracture” in the double-blind period. The registry lists 5,757 and 5,740 at risk, five and four fewer than randomized. The odds ratio for HCTZ versus amlodipine was **0.91** with an exact 95% interval from **0.47 to 1.74**. That leaves room for a large benefit or harm. These are safety reports in a cardiovascular trial. We do not know whether the fractures were caused by osteoporosis.

Counting “Femoral neck fracture” as well might count some people twice. With every possible overlap, the difference ranges from **1.06 fewer to 0.34 more people per 1,000** on HCTZ. Including pelvic fractures widens this to 1.75 fewer to 0.68 more. Even the direction is uncertain before sampling error. A separate [12-week trial with olmesartan](https://clinicaltrials.gov/study/NCT00649389?tab=results) recorded zero in both groups (580 and 596 people). [Overlap calculations](pressure/unions.csv) · [All terms](pressure/terms.csv)

## Did the surveys agree?

We compared people with diagnosed hypertension who used one named medicine at the start. We adjusted for differences such as age, other treatment and health using survey and overlap weights. Each row compares HCTZ with the named drug. The ranges are pointwise 95% intervals.

| Source and outcome | Other drug | People compared | Adjusted difference |
|---|---|---|---|
| MEPS, a fracture on record the next year | Amlodipine | 850 and 1,598 | +0.14 per 100 (−1.73 to +2.01) |
| MEPS, same question | Lisinopril | 850 and 1,960 | +0.10 per 100 (−2.01 to +2.21) |
| NHANES, femoral neck density | Amlodipine | 348 and 450 | +0.029 g/cm² (+0.006 to +0.053) |
| NHANES, same question | Lisinopril | 348 and 703 | +0.012 g/cm² (−0.009 to +0.032) |

[MEPS](../follow_up_groups/PLAN.md) followed adults aged 65 or older with no fracture record in year one. In the first comparison 23 and 42 had a record in year two. These can include old injuries. The adjusted rates were 3.15 and 3.01 per 100. We started with 890 and 1,750 people. Incomplete follow-up could matter. [See follow-up, location of fracture, sex, time period, repeat purchases and stair climbing](pressure/fractures.csv)

[NHANES](../bone_exposure/PROTOCOL.md) measured adults aged 50 or older reporting at least a year of use. Of 450 and 568 eligible users, 348 and 450 had usable scans. The weighted difference fell from 0.047 to 0.029 g/cm² after adjustment. Accounting for all four comparisons gave **p = 0.056**. The estimate was smaller and unclear in women. A single scan cannot establish that anyone regained bone. Even good balance on recorded characteristics cannot remove all differences in why people received each drug. [Scans and checks](pressure/density.csv) · [Four comparisons](pressure/survey.csv)

We excluded combination products containing an index drug and overlapping use of the five panel drugs, perindopril, metolazone, chlorothiazide, bendroflumethiazide, polythiazide, methyclothiazide, trichlormethiazide, quinethazone or hydroflumethiazide. Other medicines were possible. Each survey uses its own population. We never link participants between them.

## What would change the decision?

We would need an advantage on actual fractures with acceptable harms. In ACCOMPLISH, 2,026 versus 1,844 people had any serious event, including reports of low sodium (17 versus 3) and low potassium (12 versus 2). Neither individual term cleared correction for 35 comparisons. Serious falls were 13 versus 13. These are reports during treatment and cannot establish causation. The registry event table did not supply comparable death counts.

The amlodipine combination already did better on the trial’s [main cardiovascular outcome](https://pubmed.ncbi.nlm.nih.gov/19052124/) (9.6% versus 11.8%) and [kidney disease progression](https://pubmed.ncbi.nlm.nih.gov/20170948/) (2.0% versus 3.7%). We would look for a trial that tracks fractures and falls directly for the exact medicines of interest. This comparison gives no reason to switch blood pressure treatment for bone health.

## Replay

Use the [release environment](RELEASE.md) and [trial receipts](pressure/trials.csv). From this directory, with the documented public survey files and the archived registry responses available, run the checks below. To retrieve the registry responses, run the trial command once with `--fetch` in place of `--check`. [Decision](pressure/decision.json) · [Input hashes](pressure/evaluation.json)

```bash
python pressure_panel.py --check
python pressure_infer.py --check
python pressure_rank.py --check
python pressure_trial.py "$EVENTS" --check
python pressure_nhanes.py "$NHANES" --check
python pressure_meps.py "$MEPS" --check
python pressure_evaluate.py --check
python -m unittest test_pressure
```

To repeat inference with the pinned CellGemma snapshot, compare the results with `python pressure_infer.py "$GEMMA" --wheel "$WHEEL" --check` on the recorded hardware. The common 1 µM input describes a comparison in a model. It does not estimate exposure in bone or prescribe a dose.
