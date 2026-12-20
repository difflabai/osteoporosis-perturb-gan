# Do we have a reason to pursue dabigatran for bone protection?

**No. We checked serious hip fracture reports in 71,442 people across four trials.** For dabigatran, 16 of 12,042 people had this report, compared with 3 of 5,998 on warfarin. The events were too rare to tell whether the difference was real. No comparison clearly favored the newer drug on this measure.

![Each of four comparisons with warfarin includes the possibility of no difference in serious hip fracture reports.](../../../docs/hip-reports.svg)

These were trials in people with atrial fibrillation. We would set this bone lead aside. **These results give no reason to start, stop or switch a blood thinner.** The purpose of anticoagulation here is preventing strokes and blood clots. Serious bleeding is a central risk. We did not establish whether any reported hip fracture followed a minor fall or whether the person had osteoporosis.

## Why we checked

When our [earlier search](../image_counts/MODELS.md) used CellGemma with a ParticleGAN cell profile, it put **dabigatran etexilate** tenth among picks for a cell count warning in a group missing earlier data. A measured profile put it eighth. That was a prediction about the number of cells left in an image. A new [mouse and cell study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13542433/) raised a different possibility. Could **dabigatran** protect bone?

**We found a mismatch.** The [material in our screen](../available_peaks/material.csv) was the precursor, dabigatran etexilate. The body converts it to the active molecule, dabigatran. [Two chemical resources](../active_forms/links.csv) agreed on the product. We couldn't match it to the original RNA experiments. The paper calls its compound dabigatran, but we couldn't verify the exact reagent from a catalog identifier or a measured drug concentration in the animals. We kept those results separate.

* **Precursor.** Our [two lower gene readings](../individual_wells/open_levels.csv) at 0.041 and 0.123 µM each had one plate and fell short. The [48-hour cell count](../image_counts/linked_levels.csv) was 59% of control at 10 µM and 113% at 3.33 µM. That missed our two-level warning rule. These were lung cancer cells. We do not know how much converted to active drug.
* **Active molecule.** Our [calculation](anticoagulants/exposure.csv) puts a typical free plasma peak near **0.24 µM**. That is roughly a quarter of the lower nonzero 1 µM level in the paper's cell viability check. The study's 1.142 µM midpoint measured protein stabilization under heat. It does not give a dose that protects bone. Its binding measurements for two proteins were 4.25 and 7.63 µM. We cannot compare these directly to free exposure in bone. The earlier 0.264 µM blood estimate cannot establish exposure to the precursor.

## What we counted

We went back to each registry table, identified the treatment behind each label, and counted participants with the **exact serious event “Hip fracture”**. We combined different assigned doses within the same trial and used its warfarin arm once. A negative difference means fewer people with a report on the newer drug.

| Trial and drug | People with a report | Warfarin | Difference per 1,000 people (95% interval) |
|---|---:|---:|---:|
| [RE-LY](https://clinicaltrials.gov/study/NCT00262600?tab=results) · dabigatran | 16 / 12,042 | 3 / 5,998 | +0.83 (−0.27 to +1.72) |
| [ROCKET AF](https://clinicaltrials.gov/study/NCT00403767?tab=results) · rivaroxaban | 15 / 7,111 | 16 / 7,125 | −0.14 (−1.76 to +1.48) |
| [ARISTOTLE](https://clinicaltrials.gov/study/NCT00412984?tab=results) · apixaban | 28 / 9,052 | 19 / 9,088 | +1.00 (−0.51 to +2.57) |
| [ENGAGE AF](https://clinicaltrials.gov/study/NCT00781391?tab=results) · edoxaban | 48 / 14,014 | 28 / 7,012 | −0.57 (−2.53 to +1.09) |

**Why we didn't add up all fractures.** The same person can appear under hip, neck of femur and femur. In RE-LY, counting each person once across those labels gives somewhere between 16 and 29 on dabigatran and between 6 and 10 on warfarin. Even before sampling uncertainty, the direction could change. Some femur fractures occur away from the hip. The [146 serious event rows](anticoagulants/terms.csv) include procedures. We retained each row by group. No nonserious fracture terms appeared above the registries’ reporting thresholds. Unreported outcomes remain unknown.

[By arm](anticoagulants/groups.csv) · [All differences and overlap bounds](anticoagulants/differences.csv) · [Registry extracts](anticoagulants/registry.json)

RE-LY lists 36 months in its event module. ENGAGE AF lists time on treatment. The other two lack a window in that field. ROCKET AF describes collection for this term as nonsystematic. The denominators are people at risk in the safety tables, which can omit people who never took the assigned drug. These are crude differences within randomized trials. The intervals use the two Wilson scores. They cannot correct for different follow-up, missing people or incomplete injury reporting. We made no comparison between newer drugs. The other dose-specific hip intervals also span zero.

**Stroke and bleeding matter more for this decision.** In the [separate randomized population](anticoagulants/main_outcomes.csv) of 18,113 in RE-LY, registry rates per 100 participant-years for stroke or systemic embolism were 1.54 and 1.11 in the two dabigatran groups and 1.71 on warfarin. Major bleeding rates were 2.99, 3.55 and 3.81, in that order. These annual rates use a different population and time scale from the fracture counts.

A [matched observational study](https://pubmed.ncbi.nlm.nih.gov/32423351/) associated these drugs with fewer osteoporotic fractures than warfarin. Different treatment selection and a broader endpoint could both matter. Our narrow check cannot settle that question. We would reopen it with verified exposure to the active molecule, measurements of both bone formation and breakdown, and independent evidence on fragility fractures and harms in people at risk.

## How to check the result

We saw the RE-LY counts before writing the [plan](ANTICOAGULANTS_PLAN.md). We fixed the other comparisons before extracting them. This was a follow-up of an existing prediction. No model was trained to predict fracture outcomes.

The [product information](https://www.medicines.org.uk/emc/product/4703/smpc) reports a geometric mean peak around two hours of 175 ng/mL, with 117 and 275 ng/mL at the quartiles, in the 150 mg twice-daily atrial fibrillation group. Divide by [471.51 g/mol](https://precision.fda.gov/ginas/app/ui/substances/I0VM4M70GC) and multiply by 0.65–0.66 for approximate free drug. The quartiles correspond to about 0.16–0.38 µM free. These plasma estimates are for context. Protein binding in the assay, local conversion, drug metabolites and free levels in bone remain unknown.

From this folder, use Python 3.11. The control interval comparison uses statsmodels 0.15.0. For a full replay download the four [source records](anticoagulants/sources.csv) into `SOURCE` as `NCT00262600.json` and so on. The last command checks the full files against their hashes and re-extracts each field. The first three work offline.

```sh
python -B anticoagulant.py --check
python -B anticoagulant_chart.py --check
python -B -m unittest test_anticoagulant
python -B anticoagulant.py --cache "$SOURCE" --check
```
