# Walking independently after hip-fracture rehabilitation

Among 61 people who needed help or supervision to walk at baseline, 15/22 assigned conventional treadmill training, 13/21 assigned adaptability treadmill training and 9/18 assigned usual physical therapy had documented independent level-surface walking four weeks after training. Conventional treadmill versus usual therapy differed by +18.2 percentage points (95% CI −11.4 to +44.2). Adaptability treadmill versus usual therapy differed by +11.9 points (−17.8 to +39.1). The 70-person randomized trial stopped early. These results leave uncertainty about the advantage of either treadmill program. [Original trial](https://doi.org/10.1186/s12877-016-0388-x) · [Participant workbook](https://figshare.com/articles/dataset/4502585)

A more immediate decision concerns follow-up assessment. Of the 51 people measured at the end of training and four weeks later, **5/9 who still needed help or supervision at the end of training needed it again, compared with 1/42 who were already independent**. At a 30% risk threshold, a rule using observed rates from the other trial arms and both ParticleGAN settings flagged the same nine people, including five of the six who subsequently needed support. One of the ten participants still dependent at the end of training and five of the 47 already independent lacked a four-week measurement. The value of providing extra follow-up or treatment to the people flagged remains untested.

## What the participants recovered

Participants were at least 65 years old and received six weeks of inpatient rehabilitation after a fall-related hip fracture. Conventional and adaptability treadmill training each replaced 15 of 30 usual physiotherapy sessions. Adaptability training added projected cues for adjusting steps. A Functional Ambulation Category (FAC) of 4 denotes independent walking on level surfaces, and 5 extends independence to uneven surfaces and stairs. Eight participants already had FAC 4 at baseline and one lacked a baseline score. The table covers the 61 who started below 4. Unknown outcomes remain in the denominators. [Trial assessments and treatment](https://doi.org/10.1186/s12877-016-0388-x) · [Frozen analysis protocol](PROTOCOL.md)

| Documented recovery from baseline dependency | Conventional treadmill (22) | Adaptability treadmill (21) | Usual therapy (18) |
| --- | ---: | ---: | ---: |
| Independent at the end of training | 16 | 14 | 10 |
| Independent four weeks later | 15 | 13 | 9 |
| Independent at both early visits | 15 | 12 | 7 |
| Independent on all surfaces four weeks later | 2 | 1 | 2 |
| Independent twelve months after training | 11 | 6 | 11 |
| Missing four-week walking category | 6 | 6 | 6 |
| Missing twelve-month walking category | 11 | 15 | 7 |

Allowing the six unknown outcomes in each group to take either value gives a four-week sample difference from −15.2 to +45.5 points for conventional treadmill versus usual therapy and −21.4 to +40.5 for adaptability treadmill versus usual therapy. These ranges represent missing outcomes alone. The confidence intervals above represent sampling uncertainty for documented recovery. At twelve months, the missing measurements make estimates of lasting independence especially uncertain. [Counts, bounds and intervals](results.json)

Among all randomized participants, 46 had fall-calendar data. The conventional, adaptability and usual groups reported 11 falls in 15.14 participant-years, 11 in 13.51 and 20 in 15.50, respectively. There were 5/16, 4/14 and 9/16 people with at least one recorded fall. Calendar participation and observation time differed, so these descriptive counts cannot establish that either program prevented falls. [Trial fall monitoring](https://doi.org/10.1186/s12877-016-0388-x) · [Extracted observations](observed.json)

## Predicting a need for walking support

For each held-out treatment arm, the model learned the distribution of four-week FAC from the other two arms, conditional on whether a person needed assistance at the end of training. Each of the 51 paired observations was scored once. Six had FAC below 4 at follow-up. The probabilities concern people with both scores in this trial.

| Forecast | Brier score | Flagged at 30% risk | Detected of six |
| --- | ---: | ---: | ---: |
| Pooled frequency across walking statuses | 0.1067 | 0 | 0 |
| Frequency among people with the same end-of-training status | 0.0661 | 9 | 5 |
| Carry end-of-training status forward | 0.0980 | 9 | 5 |
| ParticleGAN, primary | 0.0706 | 9 | 5 |
| ParticleGAN, challenger | 0.0687 | 9 | 5 |

Lower Brier scores mean more accurate probabilities. The primary model improved on the status-matched frequency in one of three held-out arms and missed the prespecified acceptance rule. A replication should record independence, falls and continued need for supervision, including outcomes for people who stop training early. This single-center prognosis gives no estimate of benefit from extra rehabilitation visits. [Per-arm probabilities and scores](results.json)

## Reproduction

Run the following commands from this directory. The source extractor reads the public workbook and verifies its SHA-256 hash. The twelve fits use the same ALZ formulation, ParticleGAN wheel and 3,000 updates. Each fit sees only its two training arms’ ordinal counts. The default commands compare recomputed artifacts with the archive. The clinical and forecast evaluation runs offline.

```sh
python -m pip install -r ../replication_priorities/risk_readout/requirements.txt openpyxl
python -B source.py
for arm in conventional adaptability usual; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$arm" "$setting" "$seed" || exit 1
    done
  done
done
python -B evaluate.py
```
