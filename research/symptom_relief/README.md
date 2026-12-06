# Does vertebroplasty give lasting pain relief beyond the sham procedure?

The clearest favorable result was **early pain relief in a selected group with recent fractures and severe pain**. In VAPOUR, 24/55 assessed participants assigned vertebroplasty and 12/57 assigned sham reported pain below 4/10 at day 14. The trial estimated an advantage of 23 percentage points (95% CI 6–39). Of 61 versus 59 randomized, six versus two lacked the day-14 measurement. Even assigning these missing outcomes in opposite directions leaves a 15.6–28.8 point advantage in this sample. The sampling interval is wider. [VAPOUR primary trial](https://pubmed.ncbi.nlm.nih.gov/27544377/) · [Denominators and uncertainty](count_results.csv)

## Which patients and which time horizon?

VAPOUR required pain of at least 7/10 and fracture age under six weeks, and included hospital inpatients. At six months the patient-rated pain VAS assessment included 42 versus 46 people. The difference favored vertebroplasty by 1.1 points on a 0–10 scale (95% CI 0.0–2.3). The trial also reported a 4.2-point disability advantage on the Roland–Morris questionnaire at six months (95% CI 1.6–6.9). Two serious events in the vertebroplasty arm were attributed to the procedure. [Original tables and safety results](https://www.broomedocs.com/wp-content/uploads/2017/01/VAPOUR.pdf#page=5)

In VERTOS IV, patients had MRI evidence of edema and pain of at least 5/10. Median pain duration before the procedure was 43 versus 36 days. The sham intervention included local anesthetic. At six months vertebroplasty improved mean pain by **0.39/10 beyond sham** (95% CI −0.37 to +1.15). That interval excludes the 1.5-point average difference used to size the trial. The corrected definition of a clinically significant change for an individual was a three-point drop from baseline. No clear group advantage emerged on disability or quality of life. Routine use in patients matching this trial has little support. Severity, timing, setting and the sham procedure differed between trials, so their comparison cannot identify a treatment-selection rule for individuals. [VERTOS IV](https://www.bmj.com/content/361/bmj.k1551) · [Trial correction](https://www.bmj.com/content/362/bmj.k2937)

A separate trial, VERTOS V, enrolled 80 people with pain persisting for more than three months and MRI edema. At 12 months the difference in pain change favored vertebroplasty over anesthetic infiltration by 1.3/10 (95% CI 0.1–2.6). Its disability interval included no effect. Persistent pain with MRI edema is a distinct clinical setting with evidence of possible symptomatic benefit. [VERTOS V](https://doi.org/10.1148/radiol.222535)

## Did the earlier six-month pain result transfer?

ParticleGAN predicted a 1.32-point six-month advantage in VERTOS IV. Its central 80% interval was 0.73–2.44, above the observed 0.39. Using half the earlier effect predicted 0.55 and performed better on both scoring criteria. The model placed 25% of its forecast distribution above the 1.5-point benchmark. The transfer test uses the same six-month patient-rated VAS in both trials. The early numeric pain responses above address a different endpoint. [Forecast scores](scores.csv) · [Threshold results](thresholds.csv)

## Reproduction

The disease-held-out ParticleGAN 0.16.2 models used the ALZ Unified v17 formulation, two variants and seeds 22 and 251. They learned the standardized difference between earlier and later treatment effects from eight trial pairs in the other two diseases. This experiment reuses those frozen distributions. It supplies only the earlier symptom contrast and the precision of each estimate to forecast the later study. Recruitment, severity and treatment are interpreted from the original reports. The model has no features that identify an individual responder. [Protocol](PROTOCOL.md) · [Training data, weights and distributions](../confirmation_drift/README.md) · [Formulation](../patient_outcomes/formulation.json)

All trials were published before this retrospective analysis. The forecast file was committed before the target estimate was entered into the analysis directory. The first three effect columns in the count results report the marginal event difference and its Newcombe interval among assessed participants. The remaining columns address the full randomized or treated arms and incorporate any specified exclusions. The sample bounds allow every feasible assignment of missing responses and, when applicable, unknown overlap with recorded exclusions. The conservative 95% envelope combines those bounds with simultaneous exact binomial intervals for the arms. Repeated endpoints from the same people are dependent.

From the repository root in the treatment research environment, run the following commands.

```sh
python -B research/symptom_relief/analyze.py freeze
python -B research/symptom_relief/analyze.py score
python -B research/symptom_relief/counts.py
python -B research/verify_formulation.py --check-pypi
python -B research/replay_treatment.py
```
