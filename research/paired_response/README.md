# Did people walk independently at both rehabilitation follow-ups?

**After hip fracture, 16/23 people assigned treadmill rehabilitation and 11/23 assigned usual physical therapy walked independently at both visits.** The difference in documented joint response was +21.7 percentage points (95% CI −6.3 to +45.5). [Randomized hip-fracture trial](https://doi.org/10.1186/s12877-016-0388-x) · [Participant records](https://doi.org/10.6084/m9.figshare.c.3653957_D2.v1)

In a randomized trial after a fall-related hip fracture, older adults received conventional treadmill training or usual inpatient physical therapy. The treadmill replaced 15 of the 30 planned sessions. We compared these two randomized arms. A participant counted if they could walk independently on level ground (Functional Ambulation Category ≥4) at the end of six weeks and again four weeks later. [Randomized hip-fracture trial](https://doi.org/10.1186/s12877-016-0388-x) · [Participant records](https://doi.org/10.6084/m9.figshare.c.3653957_D2.v1)

| Linked outcome per randomized participant | Conventional treadmill rehabilitation | Usual physical therapy |
| --- | ---: | ---: |
| Met first criterion | 17/23 | 14/23 |
| Met second criterion | 16/23 | 14/23 |
| Met both criteria | 16/23 | 11/23 |
| Joint outcome unresolved owing to missing data | 6 | 5 |

A participant with one recorded failure cannot meet both criteria. Counting every unresolved outcome in turn for or against the active arm puts the observed sample difference between +0.0 and +47.8 percentage points. This range measures missing-data uncertainty within these participants. The 95% interval above measures sampling uncertainty for documented joint response. [All linked counts](observed.csv) · [Estimates](decision.json)

More treadmill participants had independent walking documented at both visits. The interval includes equal benefit with usual therapy. Six of 23 treadmill participants lacked both assessments and could materially change the estimate. The trial reported no serious training-related adverse events. Use independent walking after discharge as the decision endpoint in a larger comparison before replacing standard sessions. Fracture prevention and durable fall reduction remain separate outcomes. [Trial and follow-up](https://doi.org/10.1186/s12877-016-0388-x)

## How well did the model predict both outcomes?

We fit each model on half the participants, predicted response separately for the two randomized arms in the other half, then swapped halves. Each participant was evaluated once. The Brier score is the average squared error of a probability forecast, with lower values better. Both model variants learned the two outcomes jointly. The three comparison rules used counts from the same training participants. [Study design](PROTOCOL.md) · [Individual-weighted scores](scores.csv)

| Forecast | Test half 0 | Test half 1 | All participants |
| --- | ---: | ---: | ---: |
| Training joint rate by arm | 0.2448 | 0.2586 | 0.2514 |
| Product of training marginal rates by arm | 0.3045 | 0.2387 | 0.2730 |
| Pooled training joint rate | 0.2500 | 0.2756 | 0.2622 |
| ALZ Unified v17 primary | 0.2576 | 0.2712 | 0.2641 |
| ALZ Unified v17 challenger | 0.2576 | 0.2712 | 0.2641 |

Neither ParticleGAN variant beat all three simple forecasts in both halves. The arm-level forecasts did not meet the rule for further validation. In a follow-up diagnostic, we held the 4,096 latent draws fixed per seed and switched the treatment label. Raw component values moved, but zero joint classifications changed in any fit. Both variants therefore issued identical arm-specific joint probabilities. The treatment contrast they implied was zero in both held-out halves. [First training half](conditioning0.csv) · [Second training half](conditioning1.csv)

The arm-level frequencies characterize this small trial. They cannot identify which individual benefits from treatment.

## Reproduce

From the repository root in Python 3.11, run the following commands. The replay reconstructs the linked counts from the checksummed participant file and reloads all eight paired-response checkpoints. The PyPI check also compares installed ParticleGAN source files with the hash-verified release wheel.

```sh
python -m pip install -r research/functional_response/requirements.txt
python -B research/verify_formulation.py --check-pypi
python -B research/paired_response/prepare.py
python -B research/paired_response/forecast.py 0
python -B research/paired_response/forecast.py 1
python -B research/paired_response/score.py
```

To repeat a fit in a separate checkout, run `python -B research/paired_response/model.py 0 primary 22`. Each variant ran for 3,000 updates per training half and seed on ParticleGAN 0.16.2. The two seeds, learning rates, transport settings and prior are the same as the ALZ reference. [Formulation](../patient_outcomes/formulation.json) · [Fit records and weights](fits)
