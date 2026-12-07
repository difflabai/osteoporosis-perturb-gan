# Can source calibration recover raloxifene’s absolute fracture benefit?

A later randomized trial observed 13 fewer women with a new radiographic vertebral fracture per 1,000 over three years on raloxifene versus placebo among women without a prior vertebral fracture, and 21 fewer among those with a prior fracture. The original model forecast zero difference in both groups. After source-only calibration it forecast about 1 and 9 fewer per 1,000. The measured reductions came from published Kaplan–Meier estimates. [Later trial, Figure 2](https://doi.org/10.1359/jbmr.080710) · [Subgroup estimates](trial_effects.csv)

Calibration reduced the mean error in the treatment difference from 1.70 to 1.23 percentage points. It increased error in the absolute risk of fracture in each arm from 1.42 to 5.39 points. Untreated risk among previously fractured women fell from 20.2% in MORE to 4.8% in the later trial. Matching the first population’s event rate cannot resolve that difference. These results concern imaging-detected vertebral fractures. Hip fractures, symptomatic fractures and thrombotic harms require their own evidence. [MORE](https://pubmed.ncbi.nlm.nih.gov/10517716/) · [Later trial](https://pubmed.ncbi.nlm.nih.gov/18665787/)

## Accuracy in the later randomized trial

Errors are in percentage points. Each disjoint subgroup and each arm receives equal weight. Neither setting met the protocol’s criterion for further validation. [Design recorded before computing the new forecasts](PROTOCOL.md) · [Trial scores](trial_scores.csv)

| Method | Mean error in treatment difference | Mean error in arm risks |
| --- | ---: | ---: |
| Source subgroup | 2.53 | 7.03 |
| Zero difference | 1.70 | 7.02 |
| Primary hard | 1.70 | 1.42 |
| Primary continuous | 1.35 | 2.93 |
| Primary calibrated | 1.23 | 5.39 |
| Challenger hard | 1.69 | 1.01 |
| Challenger continuous | 1.43 | 2.04 |
| Challenger calibrated | 1.27 | 5.33 |

## Reproduce the fits and scores

From the repository root, use Python 3.11 on CPU. The treatment requirements pin the released ParticleGAN wheel version, PyTorch and NumPy. Both settings use 3,000 updates and seeds 22 and 251. The training command verifies the ALZ formulation’s SHA-256 and each seed’s original hard event fractions. Training and calibration use only the earlier trial. The evaluation command reads outcomes from the other population. All three commands check the saved results by default. [Shared ALZ settings](../inputs/formulation.json) · [Original individual training records](https://github.com/difflabai/osteoporosis-perturb-gan/tree/44e6eacaf4e7dfc086a656d30443b8d6628d51de/research/subgroup_transfer/fits) · [Source-trial counts](development.csv) · [Evaluation data](evaluation.csv)

```sh
python3.11 -m venv .venv-treatment
.venv-treatment/bin/python -m pip install -r research/replication_priorities/risk_readout/requirements.txt
.venv-treatment/bin/python research/replication_priorities/risk_readout/train.py --check-pypi
.venv-treatment/bin/python research/replication_priorities/risk_readout/train.py
python3 research/replication_priorities/risk_readout/calibrate.py
python3 research/replication_priorities/risk_readout/evaluate.py
```
