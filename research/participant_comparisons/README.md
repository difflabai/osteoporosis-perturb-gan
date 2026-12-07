# Everyday activities one year after hip-fracture treadmill rehabilitation

At twelve months, the eight assessed participants assigned to the adaptability treadmill averaged 42.9/66 for everyday activities, compared with 42.0/66 among the twelve assessed conventional treadmill participants. In the separate usual-physiotherapy arm, 14/23 were assessed and averaged 43.4. These values reproduce the published follow-up table. Of 47 randomized to the two treadmill arms, only 20 have activity scores. Figure 2 documents at least one and two deaths, respectively. The full-arm calculation uses those arm totals without assigning deaths to particular missing records. Additional deaths after loss to follow-up remain possible. This study gives little basis for preferring the added obstacle exercises for long-term independence. A comparison with better ascertainment of both survival and daily function is needed to choose between treadmill programs. [Trial report](https://pmc.ncbi.nlm.nih.gov/articles/PMC5198499/) · [Participant data](https://figshare.com/ndownloader/files/7276397)

At twelve months, 4/8 assessed participants after adaptability training and 5/12 after conventional treadmill training walked independently across surfaces. In the independent CAP trial, a different home exercise program produced no clear additional benefit for community walking. [Second participant outcome and independent evidence](goal_outcomes/README.md)

## Comparison across randomized arms

Nottingham Extended Activities of Daily Living at T3 (0–66). The treatment comparison uses two different people, one drawn from each arm. A positive net win fraction means more pairs favor Adaptability treadmill than Conventional treadmill. The difference is expressed in percentage points. Two deaths tie. A living participant ranks above a deceased participant. The [protocol](PROTOCOL.md) specifies the score difference needed for a win and how missing scores enter the bounds.

| Comparison | Result |
| --- | --- |
| Participants randomized, intervention / comparator | 24 / 23 |
| Participants with a complete score or individually recorded death | 8 / 12 |
| Evaluable pairs, intervention wins / ties / comparator wins | 51 / 2 / 43 |
| Net wins among evaluable pairs | +8.3 points (participant bootstrap 95% interval -44.8 to +62.5) |
| All randomized pairs, fixed intervention wins / ties / comparator wins | 67 / 4 / 55 |
| Comparisons whose result depends on an unobserved outcome | 426 of 552 |
| Full randomized cohort, net win bounds | **-69.6 to +77.7 points** |

The bounds cover feasible completions of the measured trial cohort. Population sampling uncertainty remains. The bootstrap describes only the subset with individually known outcomes. Reusing people in cross-arm comparisons does not increase the participant count.

## Predictions in held-out participants

The actual net win fractions in folds 0 and 1 were +16.7 and -20.0 points. The table uses the same units. Each fold contributed half of the final error. The primary model missed the benchmark for prioritizing external confirmation. The lowest simple-baseline error was 18.33 points.

| Forecaster | Fold 0 prediction | Fold 1 prediction | Mean absolute error |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | -23.8 | +6.9 | 33.68 |
| ParticleGAN challenger | -22.1 | +7.9 | 33.36 |
| Each arm’s empirical distribution | -20.0 | +16.7 | 36.67 |
| Pooled arms | +0.0 | +0.0 | 18.33 |
| Halfway between arm and pooled distributions | -10.0 | +8.3 | 27.50 |

Eight fits used ParticleGAN 0.16.2 and the shared [ALZ formulation](../replication_priorities/inputs/formulation.json). Each arm and setting used 4,096 model draws per seed and fold. Of 65,536 living-score draws, 66 fell outside the instrument limits and were clipped before rounding. Draws describe the fitted distributions. Training and validation used different people within the same small trial.

## Reproduce the comparison

Run in this directory with Python 3.11. The first command installs the shared training environment and the reader for the original dataset. Extraction verifies the source SHA-256 and reconstructs anonymous counts by arm and fold. Each fit verifies the installed package sources against the current PyPI wheel and checks the ALZ settings digest. The commands compare against the archived counts, draws and summary by default.

```sh
python -m pip install -r ../replication_priorities/risk_readout/requirements.txt requests openpyxl==3.1.5
python -B extract.py
for fold in 0 1; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$fold" "$setting" "$seed"
    done
  done
done
python -B score.py
```

[Trial definition](trial.json) · [Fold counts](cohort.csv) · [Results and errors](summary.json)
