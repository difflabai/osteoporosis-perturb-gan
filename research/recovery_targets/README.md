# Who regains basic mobility and goes home after hip-fracture surgery?

Kronborg and colleagues randomized 90 patients during the acute admission after hip-fracture surgery. Both groups received physiotherapy. The intervention added fractured-leg knee extensions for a mean 5.5 sessions. We linked documented independent transfers and walking (Cumulated Ambulation Score of 6) to discharge destination and postoperative discharge day in each individual. An endpoint counted only if the person achieved independence during the admission and was discharged alive to their own home by the stated time. Continued independence after reaching CAS 6 or after leaving hospital was unmeasured. [Kronborg trial and data](https://doi.org/10.1371/journal.pone.0179867)

| Documented recovery and discharge | Extra knee extensions | Usual physiotherapy | Difference per 100 (95% CI) |
| --- | ---: | ---: | ---: |
| By postoperative day 7 | 9/45 | 4/45 | +11.1 (−3.8 to +25.9) |
| By postoperative day 14 | 33/45 | 31/45 | +4.4 (−14.0 to +22.5) |
| At any point during admission | 36/45 | 33/45 | +6.7 (−10.8 to +23.7) |

All 69 patients discharged home had attained independence during the admission. Another nine attained independence and went elsewhere. Among the 89 initially dependent patients, 35/44 versus 33/45 regained independence and went home (+6.2 per 100, 95% CI −11.4 to +23.3). In-hospital deaths were 1/45 versus 3/45. Neither mortality nor the additional effect of knee extensions on return home was estimated precisely. [Full-cohort and initially dependent results](recovery.csv) · [Original trial](https://doi.org/10.1371/journal.pone.0179867)

## Which kind of physiotherapy warrants further testing?

Two other trials tested more frequent functional physiotherapy. In Zilmer’s 60-person Danish feasibility trial, patients independently mobile before fracture were assigned twice-daily weekday functional and weight-bearing sessions or usual once-daily physiotherapy. At discharge, 50% versus 16% regained prefracture basic mobility (reported OR 5.33, 95% CI 1.3–21.5). Fatigue limited participation, and 82% versus 94% of scheduled sessions were at least partially completed. The trial did not establish independent return home. [Zilmer trial](https://doi.org/10.1080/09638288.2023.2288672)

HIP4Hips randomized 92 patients with isolated hip fracture to three physiotherapy sessions daily or usual daily therapy. The adjusted day-five assistance score favored more frequent therapy by 2.7 points (p=0.04), below the seven-point difference the investigators considered clinically important. Median time to physical readiness for discharge was 16.3 versus 27.7 days, and median combined acute and subacute hospital stay was 24.4 versus 35.0 days. Longer-term patient-reported outcomes did not clearly differ. These results support a direct comparison of more frequent functional practice in the early inpatient setting, with independence, discharge destination and sustained function measured in the same people. The trials do not isolate which exercise component accounts for the differences. [HIP4Hips trial, Box 2](https://doi.org/10.5694/mja16.00091)

## Can predicted risk select patients for extra knee exercises?

The inherited rankings reserved 15 places among 44 validation patients. Of six controls who missed the discharge goal, ParticleGAN selected two and logistic regression three. Assigning extra knee training to the ParticleGAN group was estimated to yield 5.3 more shortfalls per 100 than allocating the same number of places at random (conservative 95% interval from 30.1 more to 25.4 fewer). Logistic regression’s point estimate was 1.3 fewer, also uncertain. These results give no basis to allocate the additional exercise by predicted risk. [Priority counts](priority.csv) · [Overlap](priority_overlap.csv) · [Randomized allocation estimates](allocation.csv)

## Reproduction

The analysis uses the previously frozen baseline scores without refitting. Those fits use the ALZ Unified v17 trainer and ParticleGAN 0.16.2. The analysis checks the original score file’s SHA-256, validation membership, and one-third capacity. Comparisons cover ParticleGAN, logistic regression, an empirical kernel and a prevalence-only ranking. The prior protocol concerned a different outcome, so this extension tests selection and does not interpret those probabilities as estimates of the new endpoint. [Endpoint extension](PROTOCOL.md) · [Original forecasts and fits](../activity_outcomes/README.md) · [ALZ formulation](../patient_outcomes/formulation.json)

From the repository root in the pinned study environment, run the following commands.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt openpyxl==3.1.5
python -B research/verify_formulation.py --check-pypi
python -B research/recovery_targets/evaluate.py
python -B research/replay_treatment.py
```
