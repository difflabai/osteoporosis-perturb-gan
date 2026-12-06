# What does home rehabilitation add after a hip fracture?

A home exercise program improved physical performance after formal rehabilitation ended when compared with nutrition education. A more intensive package did not show an added walking benefit over another home physical therapy program. The relevant choice depends on what therapy the person already receives and whether the aim is basic physical performance or independent community walking.

## Two randomized comparisons on the same 12-point scale

| Program and comparator | Timing | Difference on the Short Physical Performance Battery (95% CI) |
| --- | --- | ---: |
| Latham, functional exercise versus nutrition education | End of six months | +0.8 (+0.4 to +1.2) |
| Latham, same participants | Nine months | +1.0 (+0.6 to +1.4) |
| CAP, multicomponent training versus active home therapy | End of 16 weeks | −0.3 (−0.9 to +0.3) |
| CAP, available later assessments | 40 weeks | 0.0 (−0.8 to +0.7) |

Higher scores indicate better balance, gait and chair-rise performance. Latham enrolled 232 older adults after usual rehabilitation and taught functional tasks with up to four therapist visits. The authors considered the physical performance gain clinically important. The self-reported mobility and daily-activity differences fell below their prespecified clinical thresholds. Twenty-three intervention participants had persistent mild or moderate pain meeting the study’s adverse-event definition. No serious adverse event was attributed to the intervention. [Latham trial, Table 2 and adverse events](https://pmc.ncbi.nlm.nih.gov/articles/PMC4454368/)

CAP enrolled 210 community-dwelling people after surgical repair of a low-trauma hip fracture. All had walked without human assistance before fracture and walked less than 300 m in six minutes at randomization. Both groups received two or three home therapist visits per week and nutritional support. Active control included range-of-motion exercises and transcutaneous electrical nerve stimulation. The 16-week SPPB was a secondary outcome. The trial stopped collecting 40-week outcomes for the last 58 participants after a protocol change. [CAP trial, eligibility and Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6737521/)

## How many recovered community walking?

At 16 weeks, 22 of 96 evaluated or adjudicated training participants and 18 of 101 controls reached 300 m in six minutes. The difference was +5.1 percentage points (two-sided Newcombe 95% CI −6.2 to +16.3). Of 105 randomized per arm, nine and four lacked the outcome. Counting all feasible successes among those 13 makes the difference range from 0 to +12.4 points in these particular participants. The population effect remains uncertain. Reaching the test distance documents recovery from the measured baseline deficit. Actual unsupervised outdoor walking was unmeasured. During the intervention, 17/105 versus 15/105 had a reportable adverse event and 6/105 versus 4/105 had a reported fall. [CAP trial, Tables 2 and 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC6737521/) · [Counts, uncertainty and missing outcomes](count_results.csv)

A later analysis compared both CAP arms with a separate usual-care cohort. Estimated SPPB gains were 0.7 points greater for CAP training and 0.9 greater for CAP active control than for usual care. Recruitment and baseline function differed, and assignment to that cohort was observational. The randomized evidence supports a structured home program over education for some aspects of function. It leaves open whether the more intensive package increases the chance of regaining community walking over active home therapy. These studies did not test prevention of another fracture. [Cross-cohort analysis](https://pubmed.ncbi.nlm.nih.gov/37610404/)

## Could the earlier trial predict the added effect?

ParticleGAN predicted +0.91 SPPB points for CAP (central 80% prediction interval +0.60 to +1.50). The observed effect was −0.30. Its absolute error was 1.21 points, compared with 0.30 for a forecast of no added effect. The observed end-of-program contrast changed by −1.10 points across trials (approximate independent-trial 95% CI −1.82 to −0.38). The comparator, program duration and timing after fracture changed together. [Frozen forecasts](forecasts.csv) · [All methods](scores.csv) · [Observed contrasts](results.csv)

## Reproduction and interpretation

The earlier discrepancy model was fit on eight pairs of drug trials from the other two diseases. Its four saved fits use ParticleGAN 0.16.2 and the exact Alzheimer’s Unified v17 configuration, with seeds 22 and 251 for each of the two transport settings and 3,000 updates per fit. The historical model learns how far one trial estimate can move from another in units of their combined standard error. It has no patient, comparator-intensity or therapist-level features. Here the home programs are external tests. The two extra reference forecasts center on no effect and on half of the earlier effect. The primary model missed the prespecified comparison. [Design](PROTOCOL.md) · [ALZ formulation](../patient_outcomes/formulation.json) · [Historical training curves and weights](../confirmation_drift/fits/)

The forecast file was committed before entering the later trial estimate into the scoring directory. At prediction time only the earlier effect, published target interval width and frozen historical distributions are used. These are forecasts of a reported estimate conditional on its precision. They cannot predict an individual’s outcome. All underlying trials were already public. From the repository root in the treatment research environment, run the following commands.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/replay_treatment.py
```
