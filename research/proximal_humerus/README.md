# Does plate fixation improve daily arm function enough to justify another operation?

In older adults with a displaced three- or four-part proximal humerus fracture in the NITEP trial, 11/49 patients assigned a locking plate needed further surgery, compared with 2/52 assigned nonsurgical care. The excess was 18.6 percentage points (95% Newcombe interval 5.5 to 32.3). At two years, average arm disability was similar. The DASH score was 31.4 with a plate and 30.4 with nonsurgical care on a scale from 0 (best) to 100. The adjusted difference of +1.07 points (95% CI −9.5 to +11.7) fell short of the trial's ten-point target for a benefit from plating. [NITEP, Tables 2–3](https://doi.org/10.1371/journal.pmed.1004308)

This comparison applies when both treatments are reasonable options. NICE recommends nonsurgical care for uncomplicated displaced low-energy proximal humerus fractures in adults. A fracture-dislocation, a split humeral head, an open wound, threatened skin or vascular injury can change the decision. A fragility fracture also warrants assessment of future fracture risk. [NICE fracture guidance](https://www.nice.org.uk/guidance/ng38/chapter/Recommendations#definitive-treatment-of-proximal-humerus-fractures-in-adults-skeletally-mature) · [NICE osteoporosis quality standard](https://www.nice.org.uk/guidance/qs149/chapter/quality-statement-1-assessment-of-fragility-fracture-risk)

![Further surgery after plate or nonsurgical treatment and timing in the Swedish trial](further_surgery.png)

## Who needed another operation?

| Population | Plate allocation | Nonsurgical allocation | Excess with plate, percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| NITEP, displaced two-part | 3/44 (6.8%) | 0/44 (0.0%) | +6.8 (−2.4 to +18.2) |
| NITEP, displaced three- or four-part | 11/49 (22.4%) | 2/52 (3.8%) | +18.6 (+5.5 to +32.3) |
| Sweden, displaced three-part, authors' window | 9/30 (30.0%) | 1/29 (3.4%) | +26.6 (+7.4 to +44.6) |
| Same Swedish patients, through exactly 24 months | 8/30 (26.7%) | 1/29 (3.4%) | +23.2 (+4.7 to +41.2) |

The two-part NITEP trial recorded one peri-implant fracture and two screw migrations requiring surgery. Average DASH at two years was 18.5 with plating and 17.4 with nonsurgical care. In the more complex NITEP stratum, implant-related complications occurred in 12/49 assigned plating. Severe pain occurred in 7/49 assigned plating, 3/52 assigned nonsurgical care and 6/49 assigned hemiarthroplasty. Five patients assigned plating received a hemiarthroplasty during the initial operation because of fracture comminution. They remained in the plate group. Differences between strata also include patient mix and follow-up. [Two-part trial](https://doi.org/10.1371/journal.pmed.1002855) · [Complex fracture trial](https://doi.org/10.1371/journal.pmed.1004308)

The complex stratum randomized 52 to plate and 54 to nonsurgical care. Even assigning all two unreported nonsurgical outcomes a further operation and none of the three unreported plate outcomes one leaves an excess of 13.7 points. The opposite assignments give 23.2 points. Ten additional nonsurgical cases would be required to erase the observed ordering if the plate count remained 11. These bounds address missing outcomes within the trial. Sampling uncertainty is shown separately in the table. [Randomized counts and adverse-event denominators](https://doi.org/10.1371/journal.pmed.1004308) · [Enumeration](score.py)

## What a satisfactory postoperative X-ray could miss

The Swedish three-part study has published records for every participant who had another operation. Of 30 assigned a plate, 29 received one and 25 had a reduction the investigators classified as good. Their criteria included both the frontal head–shaft angle (135° ±20°) and dorsal/ventral angle (0° ±25°). On the published rounded angles, seven of nine plate recipients with another operation met both limits. Six were strictly inside them, and one was exactly on the frontal boundary. Checking only patients outside the inclusive limits would have identified two of the nine cases. These are retrospective counts in a small trial. [Olerud thesis, Tables 8–9](https://figshare.com/articles/thesis/Treatment_of_displaced_proximal_humeral_fractures_in_elderly_patients/26910916) · [Swedish randomized trial](https://pubmed.ncbi.nlm.nih.gov/21435907/)

Seven of nine further operations followed month 12. Five of those seven patients met both alignment limits. One procedure occurred at 24.8 months, which explains the two Swedish rows above. The operations addressed infection, nonunion, stiffness, impingement, screw penetration or avascular necrosis. One patient could undergo several procedures and is counted once. Average two-year DASH favored the plate numerically (26 versus 35, p=0.19). Good early alignment and a difference in mean disability both leave substantial uncertainty about who returns to surgery. [Original patient records and operative indications](https://figshare.com/articles/thesis/Treatment_of_displaced_proximal_humeral_fractures_in_elderly_patients/26910916)

## What ParticleGAN predicted in held-out patients

Training on two-part fractures, the primary assigned a 0% further-operation forecast to both arms at 750, 1,500 and 3,000 updates. This means no simulated value exceeded the binary event cutoff in either seed. Three of the 44 people in the plate training arm experienced the event. Training on three- and four-part fractures gave an identical 11.9% forecast to all three treatment arms at all checkpoints. Neither fit preserved the observed treatment difference. All comparisons below use actual participant counts for scoring. A lower Brier loss means a closer probability forecast.

| Training → evaluation | Primary | Challenger | Raw arm rates | Jeffreys arm rates | Pooled matched arms |
| --- | ---: | ---: | ---: | ---: | ---: |
| NITEP two-part → NITEP complex, plate versus nonsurgical | 0.12871 | 0.12871 | 0.11612 | **0.11433** | 0.12110 |
| NITEP complex → two-part, same arms | 0.04018 | **0.03609** | 0.04472 | 0.04597 | 0.04188 |
| NITEP two-part → Swedish three-part | 0.16949 | 0.16949 | 0.15105 | **0.14852** | 0.15910 |
| NITEP complex → Swedish three-part | 0.14329 | 0.14703 | 0.12605 | **0.12572** | 0.14243 |
| NITEP complex → Swedish four-part, hemiarthroplasty versus nonsurgical | 0.06960 | 0.06775 | **0.06606** | 0.06608 | 0.06745 |

The primary test required the model to gain 0.005 over every comparator and forecast the observed treatment difference within five points. It scored 0.01438 worse than the best comparator and missed the contrast by 18.6 points. For the independent Swedish plate trial, the complex-fracture raw forecast was 22.4% after plate allocation and 3.8% after nonsurgical allocation. This came closer to the observed 30.0% and 3.4% than the common 11.9% forecast. Excluding the 24.8-month procedure preserves the ranking. The 2025 Brazilian trial also reported more *indications* for further surgery after plating (22.6% versus 12.5%). Its indication endpoint was assessed separately from completed operations. [Full inputs and predictions](results.json) · [Frozen comparison](PROTOCOL.md) · [Brazilian trial](https://pubmed.ncbi.nlm.nih.gov/39921122/)

## When shoulder replacement is an option

In another Swedish trial of four-part fractures, 3/27 assigned hemiarthroplasty and 1/28 assigned nonsurgical care underwent another operation. The two-year EQ-5D quality-of-life score favored hemiarthroplasty (0.81 versus 0.65, p=0.02), with a smaller difference in disability (DASH 30 versus 37, p=0.25). The NITEP complex cohort recorded 5/49 further operations after assignment to hemiarthroplasty. [Swedish four-part trial](https://pubmed.ncbi.nlm.nih.gov/21783385/) · [NITEP](https://doi.org/10.1371/journal.pmed.1004308)

Reverse shoulder replacement had a one-year functional advantage in some trials. In Miquel et al., 66 of 81 randomized participants completed one-year assessment. The Constant–Murley score favored reverse replacement over nonsurgical care by 8.84 points (95% CI 1.57 to 16.11). Two surgical patients had major complications and one required a further operation for infection. In Hanisch et al., the one-year WOOS score was 76.9 after reverse replacement versus 56.2 with nonsurgical care. Five assigned nonsurgical care crossed over to delayed surgery and 65 of 80 were analyzed at one year. [Miquel trial](https://pubmed.ncbi.nlm.nih.gov/38548095/) · [Hanisch trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC12936938/)

PROFHER-2 randomized 356 people to reverse replacement (147), hemiarthroplasty (137), or nonsurgical care (72). Patients whose dislocation required general anaesthesia for reduction were eligible only for the two surgical arms. Among patients eligible for nonsurgical care, the 24-month Oxford Shoulder Score difference versus nonsurgical care was +1.4 points for reverse replacement (95% CI −2.0 to +4.9) and +1.6 for hemiarthroplasty (−1.8 to +4.9). Both upper limits fell below the prespecified five-point target. Serious adverse events were more frequent in the surgical groups. These comparisons use a patient-reported endpoint at two years, whereas the earlier trials also assessed clinician-rated function or a different patient questionnaire at one year. The PROFHER-2 results cited here come from the authors' accepted report summary. [PROFHER-2 results](https://eprints.whiterose.ac.uk/id/eprint/248402/) · [Randomization and analysis protocol](https://pubmed.ncbi.nlm.nih.gov/37055816/)

## What can be learned about everyday arm use

One year after fracture, 100 participants from two NITEP studies took part in a movement study. In the same 99 injured-arm recordings, median moderate-to-vigorous movement was 188.2 minutes per day under the lower acceleration cutoffs and 8.6 under the higher ones. Consider an illustrative 30-minute daily threshold. The minimum under the lower cutoffs was 57.8, so all 99 cleared it. Under the higher cutoffs the upper quartile was 18.5, placing at least 74 of 99 below 30. Changing the measurement convention alone therefore changes the classification of at least 74 people. The shoulder-specific meaning of this threshold is unvalidated. [Reito et al.](https://doi.org/10.1371/journal.pone.0352276) · [Published summary workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13496457.1/pone.0352276.s002.xlsx)

Among 98 DASH respondents, the median was 15.4. At least 49 scored 16 or below. Both sets come from a cohort of 100, so at least 23 had both relatively low self-reported disability and under 30 minutes by the higher movement cutoffs (49 + 74 − 100). The workbook contains group summaries. This overlap bound needs no invented patient pairings. Four days of accelerometer readings at one year establish neither a return to a person's prefracture activity nor the ability to perform a particular task. The two sites collected these data from selected participants. [Study and participant selection](https://pmc.ncbi.nlm.nih.gov/articles/PMC13496457/) · [Bound calculation](score.py)

Randomized evidence also addresses how to deliver rehabilitation. A 60-person trial of nonsurgical care compared a single advice session about resuming daily activity with the same advice plus supervised rehabilitation. Both groups had routine clinical and radiographic follow-up. The six-month Oxford Shoulder Scores were 33.9 with added supervision and 33.8 with advice alone, adjusted difference +0.05 (95% CI −4.5 to +4.6). Three versus one later converted to surgery. A 72-person trial found no clear average DASH advantage from adding weekly supervised exercise to home exercises after a two-part fracture. Neither study used the accelerometer threshold to choose who received supervision. [Advice versus added supervision](https://pubmed.ncbi.nlm.nih.gov/41407030/) · [Supervised versus home exercises](https://pubmed.ncbi.nlm.nih.gov/38311103/)

## Reproduce the study

The primary and challenger use ParticleGAN 0.16.2, verified against the latest PyPI release on 7 December 2026, and the same Unified v17 formulation as the ALZ project. Both use 64 particles, 3,000 updates and seeds 22 and 251. The training sets comprise reported binary outcomes by randomized arm. Each archived model contains its source hash, generator, critic, prior, checkpoint risks and 4,096 final draws per condition. The protocol records prior access to published outcomes. The eight source-only fits were archived before comparative scoring, then independently rerun to reproduce every stored array. [ALZ formulation](../replication_priorities/inputs/formulation.json) · [Training code](fit.py) · [Archived fits](weights) · [PyPI release](https://pypi.org/project/particlegan/0.16.2/)

Install the [training requirements](../replication_priorities/risk_readout/requirements.txt), SciPy 1.16.0, openpyxl 3.1.5 and Matplotlib 3.10.9 in a compatible Python environment. Poppler supplies `pdftotext` for the original Swedish patient tables. From the repository root run the following commands.

```bash
cd research/proximal_humerus
for source in two complex; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$source" "$variant" "$seed" || exit 1
    done
  done
done
python -B score.py
python -B verify.py
python -B figure.py
```
