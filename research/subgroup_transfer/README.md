# Prior vertebral fracture and the absolute benefit of raloxifene

In two three-year randomized studies of postmenopausal women with osteoporosis, the observed absolute benefit of raloxifene 60 mg/day was larger among women with a vertebral fracture at baseline. The size of that benefit changed materially between trials. In women with a prior fracture, **raloxifene groups had about 61 fewer women with a new radiographic vertebral fracture per 1,000 in MORE and 21 fewer per 1,000 in the later trial**. These are differences in group risks. [MORE](https://pubmed.ncbi.nlm.nih.gov/10517716/) · [Silverman trial, Figure 2](https://doi.org/10.1359/jbmr.080710)

| Baseline vertebral fracture | MORE raloxifene | MORE placebo | Later raloxifene | Later placebo | Later difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Absent | 27/1,401 | 62/1,457 | 1.8% | 3.1% | −1.3 points |
| Present | 121/858 | 169/835 | 2.7% | 4.8% | −2.1 points |

MORE reported counts among women with baseline and follow-up films. Silverman reported rounded Kaplan–Meier estimates. In that trial the raloxifene hazard ratio was 0.59 (95% CI 0.29–1.21) without baseline fracture and 0.57 (0.34–0.97) with baseline fracture. Higher untreated risk can yield a larger absolute benefit even with a similar relative effect. The study reported no overall treatment-by-baseline-fracture interaction (P=0.89). [MORE arm counts, Table 4](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3798c70b-a4b0-4811-9788-e4c9cff47ebe) · [Silverman trial](https://doi.org/10.1359/jbmr.080710) · [Reproduced trial figure](https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c522/3383524/f7caba55394b/10.1177_1759720X11422602-fig1.jpg)

**What changed the forecast.** Among women with a prevalent fracture, the placebo risk fell from 20.2% in MORE to 4.8% in the later population. Applying MORE’s pooled risk ratio of 0.65 to the *observed later placebo risks* estimates absolute reductions of 1.08 and 1.68 points, versus 1.3 and 2.1 observed. This diagnostic uses later outcomes unavailable to the original forecasts. An independently calibrated estimate of untreated fracture risk would be needed to use the approach prospectively. [Calculation](diagnose.py) · [Inputs and estimates](baseline_risk.csv)

The endpoint was a fracture visible on imaging. Symptomatic vertebral fractures were uncommon in the later study (0.87% on raloxifene, 0.94% on placebo). The same trial reported venous thromboembolism in 10 raloxifene and five placebo recipients. Hip-fracture prevention and thrombotic risk require separate evidence when comparing treatments. [Trial results](https://doi.org/10.1359/jbmr.080710) · [Fracture and cardiovascular outcomes with other treatment choices](../treatment_decisions/README.md)

## Transfer to the later trial

The primary model predicted the same 4.25% fracture risk in every arm. Its contrast error of 1.70 points exactly matched a zero-effect forecast. The challenger predicted a difference smaller than 0.02 points in either subgroup. Both missed the fracture reductions. The earlier trial’s subgroup rates preserved the direction of benefit but overstated its size. [Individual arm forecasts and observed effects](predictions.csv)

| Forecast | Treatment difference error | Individual arm-risk error |
| --- | ---: | ---: |
| Source arm rates, pooled over subgroups | 1.83 | 5.22 |
| Source arm rates within subgroup | 2.53 | 7.03 |
| ParticleGAN primary | 1.70 | 1.42 |
| ParticleGAN challenger | 1.69 | 1.01 |
| Zero treatment effect (diagnostic) | 1.70 | 7.02 |

Errors are absolute and expressed in percentage points. Each arm contributes equally to the arm-risk error. Each baseline subgroup contributes equally to the treatment-difference error. The zero-effect diagnostic was added after inspecting the forecasts. This retrospective comparison contains one development trial and one evaluation trial. Model draws and seeds add no patients. [Study design and amendments](PROTOCOL.md) · [Development counts](development.csv) · [External observations](evaluation.csv) · [Calculated errors](errors.csv)

## Reproduction

The four saved models use ParticleGAN 0.16.2, the shared ALZ Unified v17 formulation, two fixed seeds per variant and 3,000 updates per fit. From the repository root, install the research dependencies and replay the comparisons.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```

For this study alone, run `python -B research/subgroup_transfer/score.py`. To refit a checkpoint, run `python -B research/subgroup_transfer/model.py fit primary 22`, using `primary` or `challenger` and seed `22` or `251`. Each saved model records the training counts’ checksum, the formulation checksum and the training error after 300, 1,000 and 3,000 updates. [Formulation](../patient_outcomes/formulation.json) · [Saved checkpoints](fits) · [Scoring implementation](score.py)
