# Pain relief and knee strength after hip fracture

In a randomized trial of 50 people undergoing fixation of an intertrochanteric fracture, **18/25 assigned a pericapsular nerve group block (PENG) and 2/25 assigned a fascia iliaca compartment block (FICB) had mild movement pain and normal knee extension at six hours**. The difference was 64 more people per 100 with PENG (95% CI 38 to 79). The trial measured pain when the leg was raised passively. It did not measure walking. The model used baseline pain to predict this joint outcome, but choosing the block separately for each patient gave the same choices as offering PENG to everyone. [Randomized trial](https://doi.org/10.1371/journal.pone.0275793) · [Individual observations](https://doi.org/10.1371/journal.pone.0275793.s002)

## What happened to the same people

The trial’s primary outcome was six-hour movement pain. We defined the joint endpoint before extracting the participant outcomes. Mild pain was a score of 3 or less out of 10 and normal knee extension was grade 0 on the trial’s three-level motor-block scale. Differences are PENG minus FICB with unadjusted Newcombe intervals. All 50 randomized participants had both measurements. [Protocol](PROTOCOL.md) · [Calculated outcomes](results.json)

| Six hours after surgery | FICB, n = 25 | PENG, n = 25 | Difference per 100 (95% CI) |
| --- | ---: | ---: | ---: |
| Movement pain ≤3 | 4 | 18 | +56 (+29 to +73) |
| Normal knee extension | 13 | 25 | +48 (+26 to +67) |
| Both together | 2 | 18 | +64 (+38 to +79) |
| Pain ≤2 and normal extension | 1 | 14 | +52 (+28 to +70) |
| Pain ≤4 and normal extension | 3 | 21 | +72 (+46 to +84) |
| Pain fell at least 2 points from baseline and extension was normal | 10 | 24 | +56 (+31 to +73) |

Median movement pain before the block, at 30 minutes, and at 6, 24, 48 and 72 postoperative hours was **8, 5, 6, 5, 5, 5** for FICB and **9, 3, 2, 3, 3, 5** for PENG. Median fentanyl use during the first 24 hours was 40 versus 0 micrograms and during the next 24 hours it was 40 in both arms. In an exploratory analysis, 11/25 assigned PENG and 0/25 assigned FICB had normal six-hour extension and mild pain at every measurement from 6 through 48 hours. At 72 hours those counts were 6 and 0. In their public response to reviewers, the authors said they also assessed strength at 12 and 24 hours and omitted those results because they did not find a positive result. The workbook contains only the six-hour grade, so the duration of motor benefit cannot be estimated. [Author response](https://doi.org/10.1371/journal.pone.0275793.r002) [Published Tables 2–4](https://doi.org/10.1371/journal.pone.0275793) · [Participant-level calculations](results.json)

The center used general anesthesia and excluded people with cognitive impairment or inability to communicate. Two PENG participants are recorded as 64 despite the stated lower age limit of 65. Keeping all randomized rows is the primary analysis. Restricting to ages 65–85 gives 17/23 versus 2/25 with the joint outcome, a 65.9-point difference (95% CI 39.4 to 80.6). The trial was too small to characterize rare harms. [Eligibility and adverse events](https://doi.org/10.1371/journal.pone.0275793)

## Did baseline pain improve the choice?

Each person was held out once. Each fit used the other 40 participants' baseline movement pain, six-hour movement pain, motor grade and randomized block. The primary readout maps each generated variable to its training arm's observed distribution, then estimates joint success from draws with similar baseline pain. The unadjusted readout used the model outputs directly. A predicted gain of at least ten percentage points triggered a PENG offer. Only the probability under the participant's actual assignment was scored. [Individual predictions under both strategies](predictions.json) · [Fits and training membership](fits)

| Held-out method | Brier score, lower is better | Offered PENG, out of 50 | Estimated success under that rule |
| --- | ---: | ---: | ---: |
| Smoothed trial-arm response rate | 0.1474 | 50 | 72% |
| Responses among people with similar baseline pain | 0.1542 | 50 | 72% |
| Product of the two local component rates | 0.1553 | 50 | 72% |
| ParticleGAN with training-arm marginal distributions | 0.1570 | 50 | 72% |
| ParticleGAN with raw draws | 0.2671 | 0 | 8% |

Both ALZ settings gave the same results to the displayed precision. The calibrated primary model missed its advancement rule. Its estimated policy value equals that of offering PENG to everyone because the choices were identical. In an exploratory baseline split, joint success was 5/7 versus 1/7 for people starting below 8/10 and 13/18 versus 1/18 for those starting at 8 or higher (PENG versus FICB). These groups are too small to establish a treatment interaction. [Cross-validation and policy scores](results.json)

## How far does the finding travel?

- **Acute pain depends on the comparator and timing.** In an Italian emergency-department trial, 28/32 assigned PENG versus 19/32 assigned infra-inguinal fascia iliaca block reached the trial’s threshold for first-hour pain relief. Rescue opioid doses were similar. In a separate trial comparing PENG with a supra-inguinal fascia iliaca block, 91 of 100 enrolled completed assessment and median movement pain at 30 minutes was 3/10 in both groups. [First-hour trial](https://doi.org/10.1111/anae.16695) · [Supra-inguinal comparison](https://doi.org/10.1016/j.injury.2024.111936)
- **Motor strength and pain have independent evidence, with a different intervention.** Among 180 patients with proximal femur fractures randomized across three arms, PENG plus a lateral femoral cutaneous block and supra-inguinal FICB each had 60 participants. At six hours the respective medians were 2 versus 3 for movement pain and 4 versus 0 on the 0–5 Oxford strength scale. The additional block, spinal anesthesia and different strength scale limit comparability. The published medians cannot establish how many people met both criteria. [Randomized trial, Tables 3 and 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC12988447/)
- **Walking has been measured for a different decision.** A three-hospital hip-fracture trial randomized 79 people to a femoral block followed by continuous fascia iliaca analgesia and 82 to conventional analgesia. Mean distance walked in two minutes on postoperative day three was 170.6 versus 100.0 feet, about 21.5 metres farther. The six-week mean locomotion score was 10.3 versus 9.1, with follow-up data available for 51 and 57 participants respectively. This supports a regional analgesia program versus conventional care. The unresolved head-to-head decision is whether PENG improves assisted transfers, walking distance or discharge independence relative to another block. [Walking and follow-up in the randomized trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5173407/)

## Reproduce

Use the shared [training requirements](../replication_priorities/risk_readout/requirements.txt) and install openpyxl to read the published workbook. All 20 fits use ParticleGAN 0.16.2, both settings in the exact ALZ Unified v17 formulation, seeds 22 and 251 and 3,000 updates. Each saved archive contains the generator, critic, prior and 4,096 draws per arm. Running these commands from this directory checks the existing results. The source and verification scripts also accept a downloaded workbook and article XML. [Source workbook and checksum](source.py) · [Model specification](../replication_priorities/inputs/formulation.json)

```bash
python source.py
for fold in 0 1 2 3 4; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python fit.py "$fold" "$setting" "$seed"
    done
  done
done
python predict.py
python score.py
python verify.py
```

The verification masks every held-out postoperative outcome before recomputing predictions, checks the 20 training signatures, and compares the workbook’s twelve movement-pain medians, opioid medians and motor-grade counts with the published tables. The clinical findings were already public when these two strategies were chosen. The joint responder definition and model comparison were recorded before examining joint outcomes.
