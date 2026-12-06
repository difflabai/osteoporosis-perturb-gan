# Regaining independent walking after a fall-related hip fracture

In a 70-person randomized rehabilitation trial, **17/17 assessed participants on conventional treadmill training walked independently on level surfaces after six weeks**, compared with 14/21 on usual physical therapy. Six of 23 participants assigned conventional treadmill training and two of 23 assigned usual care lacked the walking assessment. The treadmill groups substituted treadmill practice for 15 of 30 usual therapy sessions. Across the broader set of walking and fall outcomes the investigators found similar results in the three groups. [Randomized trial](https://doi.org/10.1186/s12877-016-0388-x) · [Participant data](https://doi.org/10.6084/m9.figshare.c.3653957_D2.v1) · [Functional Ambulation Category definitions](https://www.sralab.org/rehabilitation-measures/functional-ambulation-category)

| Rehabilitation allocation | Independent at six weeks, among assessed | Regained independence, among assessed participants initially below FAC 4 | Independent four weeks later, among assessed |
| --- | ---: | ---: | ---: |
| Usual physical therapy | 14/21 | 10/16 | 14/17 |
| 15 conventional treadmill and 15 usual therapy sessions | 17/17 | 16/16 | 16/17 |
| 15 adaptability treadmill and 15 usual therapy sessions | 16/19 | 14/17 | 15/17 |

At baseline, 22 conventional, 21 adaptability and 18 usual-care participants had documented dependence. For conventional versus usual care, the six-week difference among all assessed participants was +33.3 percentage points (unadjusted 95% score interval +8.8 to +54.6). Across all possible outcomes for missing participants, the difference in this sample ranges from +4.3 to +39.1 points. Allowing sampling uncertainty for each possible completion expands the interval to **−20.9 to +59.2 points**. The corresponding adaptability-versus-usual difference among assessed participants was +17.5 points (−9.6 to +41.2). The authors stopped enrollment early after reviewing conditional power for the primary mobility measure. [Outcome definitions and missing records](outcomes.json) · [Trial report and participant flow](https://pmc.ncbi.nlm.nih.gov/articles/PMC5198499/)

No serious training-related adverse events were reported. Fall records covered 46 participants. There were 11 falls over 15.14 person-years after conventional training, 11 over 13.51 after adaptability training, and 20 over 15.50 after usual care. These small groups and incomplete follow-up leave fall prevention uncertain. In the independent EVA-Hip trial, a later home-based gait and balance program improved walking speed by 0.09 m/s (95% CI 0.04 to 0.14) at the end of treatment. That trial supports continued rehabilitation and tested a different program. [Trial fall data](outcomes.json) · [Six-week trial safety](https://doi.org/10.1186/s12877-016-0388-x) · [EVA-Hip trial](https://doi.org/10.1371/journal.pone.0224971)

## Predicting response in the intervention arms

We fit each rule on participants who had both a baseline and a follow-up measurement in the comparator arm. We then used baseline measurements to forecast response in each intervention arm. Each participant contributed once to the Brier score, the average squared difference between predicted probability and observed response. Lower scores are better. [Protocol](PROTOCOL.md) · [Baseline groups and fitted probabilities](rules.csv)

| Intervention | Method | Participants scored | Observed response | Predicted response | Brier score |
| --- | --- | ---: | ---: | ---: | ---: |
| Adaptability treadmill | Overall comparator frequency | 19 | 84.2% | 66.7% | 0.164 |
| Adaptability treadmill | Comparator frequency by baseline group | 19 | 84.2% | 70.7% | 0.129 |
| Adaptability treadmill | Unified v17 primary | 19 | 84.2% | 79.0% | 0.118 |
| Adaptability treadmill | Unified v17 challenger | 19 | 84.2% | 75.1% | 0.127 |
| Conventional treadmill | Overall comparator frequency | 17 | 100.0% | 66.7% | 0.111 |
| Conventional treadmill | Comparator frequency by baseline group | 17 | 100.0% | 60.5% | 0.164 |
| Conventional treadmill | Unified v17 primary | 17 | 100.0% | 73.0% | 0.076 |
| Conventional treadmill | Unified v17 challenger | 17 | 100.0% | 70.9% | 0.086 |

Primary Unified v17 had the lowest Brier score in both intervention arms. It still predicted 73.0% independent walking with conventional training, where all 17 assessed participants walked independently. These two arms share 21 measured controls. Testing this forecast in an independent rehabilitation trial would show whether the gain generalizes. [Held-out scores](scores.csv)

## Reproduce the analysis

From the repository root, install the pinned study environment and replay the saved models and aggregate results. The replay downloads checksummed public records into a local cache.

```bash
python -m pip install -r research/functional_response/requirements.txt
python -B research/replay_treatment.py
```

To repeat the training for one saved fit, run `python -B research/functional_response/model.py fit primary 22`. Both variants use ParticleGAN 0.16.2, the shared ALZ Unified v17 formulation, seeds 22 and 251, and 3,000 updates. The saved fits record the comparator data digest, learning curve and forecast. Individual trial outcomes stay in the local source cache. [Shared formulation](../patient_outcomes/formulation.json) · [Saved fits](fits/)
