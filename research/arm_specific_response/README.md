# How many people recovered independent walking one year after hip-fracture rehabilitation?

Among **61 participants who needed walking assistance at baseline**, independent walking one year after rehabilitation was documented for **11/22 conventional treadmill, 6/21 adaptability treadmill and 11/18 usual physical therapy participants**. Everyone with a final assessment could walk independently on level ground. The number assessed differed markedly by arm. [Randomized trial](https://doi.org/10.1186/s12877-016-0388-x) · [Public workbook](https://doi.org/10.6084/m9.figshare.c.3653957_D2.v1)

The trial randomized 70 older people after a fall-related hip fracture. The two treadmill programs replaced 15 of 30 planned physical therapy sessions. Baseline Functional Ambulation Category below 4 documented the walking deficit. Eight people were already independent and one lacked a baseline classification. Recovery required category 4 or 5 at the final visit.

| Initially dependent participants | Conventional treadmill | Adaptability treadmill | Usual physical therapy |
| --- | ---: | ---: | ---: |
| Eligible | 22 | 21 | 18 |
| Independent at 12 months | 11 | 6 | 11 |
| Missing final walking score | 11 | 15 | 7 |
| Deaths among eligible people, from flow-chart constraints | 2 | 1 | 0–1 |

The documented differences from usual therapy were −11.1 points for conventional treadmill (95% CI −37.9 to +18.5) and −32.5 for adaptability treadmill (95% CI −56.3 to −1.5). Neither comparison can establish a treatment disadvantage given the unequal follow-up. Figure 2 reports one early and one late conventional-arm death, one late adaptability-arm death, and one late usual-therapy death. The arm and timing counts reconcile with the workbook at all three visits. Among eligible participants, the actual differences in **being alive and independently walking** could range from **−50.0 to +29.8 points** for conventional treadmill and **−71.4 to +34.1** for adaptability treadmill. These are sample identification bounds. New observations on the missing survivors could change the treatment ranking. [Counts and calculations](clinical.json) · [Study flow, Figure 2](https://link.springer.com/article/10.1186/s12877-016-0388-x/figures/2)

### A treatment decision supported by a larger trial

For home-dwelling patients aged 70 or older who could walk 10 metres before fracture, the Trondheim trial randomized 397 people to immediate comprehensive geriatric or usual orthopaedic ward care. The mean four-month Short Physical Performance Battery score was 5.12 versus 4.38, a difference of +0.74 points (95% CI +0.18 to +1.30). That evidence supports evaluating the acute care pathway when the aim is mobility. The treadmill trial leaves the choice of rehabilitation equipment unresolved. For community-distance walking, a separate 210-person trial found that 22/96 assessed or adjudicated after multicomponent home physical therapy and 18/101 after active control could walk 300 metres in six minutes at 16 weeks. These trials addressed different stages and levels of walking ability. [Trondheim randomized trial](https://pubmed.ncbi.nlm.nih.gov/25662415/) · [CAP trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC6737521/)

## Can separate arm models forecast a treatment difference?

We tested the previously reported endpoint of independent level-ground walking immediately after six-week rehabilitation and again four weeks later, comparing only conventional treadmill and usual physical therapy. The shared model had produced the same probability of joint response for both arms. Here each arm received its own 3,000-update fit using only that arm’s training participants. We predicted the other half of the trial and then exchanged halves. This doubles total training per comparison. The same trial supplied both halves. [Earlier shared-model result](../paired_response/README.md) · [Design and decision rule](PROTOCOL.md)

The documented active-minus-comparator differences in the two evaluation halves were **+16.7 and +27.3 percentage points**. Lower Brier scores indicate more accurate participant-level probability forecasts. Contrast error is the average absolute difference between predicted and observed treatment differences across the two halves, in percentage points.

| Method | Overall Brier score | Forecast difference, half 0 (pp) | Forecast difference, half 1 (pp) | Mean contrast error (pp) |
| --- | ---: | ---: | ---: | ---: |
| Shared ALZ primary | 0.2641 | +0.0 | +0.0 | 22.0 |
| Shared ALZ challenger | 0.2641 | +0.0 | +0.0 | 22.0 |
| Separate ALZ primary | 0.2546 | +27.9 | +16.9 | 10.8 |
| Separate ALZ challenger | 0.2546 | +27.9 | +16.9 | 10.8 |
| Training joint rate by arm | 0.2514 | +25.0 | +15.4 | 10.1 |
| Pooled training joint rate | 0.2622 | +0.0 | +0.0 | 22.0 |
| Product of component rates by arm | 0.2730 | +14.9 | +10.7 | 9.2 |

The primary separate-arm fit reduced mean contrast error from 22.0 to 10.8 percentage points. The training joint rate by arm achieved 10.1 points and a lower Brier score. Neither separate-arm variant beat all required references on both measures in both halves. The forecasts estimate arm-level rates. The observed outcomes above come from participants. [Held-out scores and contrasts](heldout.csv) · [Overall scores](comparison.csv) · [Decision](decision.json)

## Reproduce

Run the following commands from the repository root in Python 3.11. The online verifier checks the current ParticleGAN release and hashes the published wheel before comparing installed Python sources. The two forecast runs reload all 16 separate-arm checkpoints.

```sh
python -m pip install -r research/functional_response/requirements.txt
python -B research/verify_formulation.py --check-pypi
python -B research/arm_specific_response/forecast.py prepare
python -B research/arm_specific_response/forecast.py freeze 0
python -B research/arm_specific_response/forecast.py freeze 1
python -B research/arm_specific_response/score.py
python -B research/arm_specific_response/clinical_outcomes.py
```

To repeat a fit in a fresh checkout, run `python -B research/arm_specific_response/forecast.py fit 0 comparator primary 22`. Both variants used the shared ALZ Unified v17 formulation on ParticleGAN 0.16.2 with seeds 22 and 251. Each fit records its arm-specific training table hash, optimizer rates and learning curve. [Reference formulation](../patient_outcomes/formulation.json) · [Weights and training receipts](fits)
