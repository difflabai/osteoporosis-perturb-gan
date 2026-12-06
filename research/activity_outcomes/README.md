# Does extra strength training restore independent mobility sooner after hip fracture?

Kronborg and colleagues randomized 90 people after acute hip-fracture surgery. Both groups received usual physiotherapy. The intervention added daily fractured-limb knee extensions at a ten-repetition maximum for three sets. Patients completed a mean of 5.5 strengthening sessions. Pain and exhaustion limited participation. Our outcome was documented independence with bed transfers, chair transfers and walking by postoperative day seven (Cumulated Ambulation Score of 6). A patient discharged before day seven without documented independence counts as a shortfall. [Randomized trial and workbook](https://doi.org/10.1371/journal.pone.0179867)

| Documented outcome | Extra strength training | Physiotherapy alone |
| --- | ---: | ---: |
| Independent by day seven | 33/45 | 33/45 |
| Independent during admission | 39/45 | 39/45 |
| Discharged home | 36/45 | 33/45 |
| Died during admission | 1/45 | 3/45 |

Of the 89 patients already dependent at inclusion, 32/44 versus 33/45 regained independence by day seven. The difference was −0.6 percentage points (95% CI −18.7 to +17.4). The trial’s primary endpoint was fractured-leg strength relative to the other leg. The intention-to-treat estimate favored extra training by 8.1 percentage points (95% CI −2.3 to +18.4). Recovery occurred in both groups. Neither strength nor mobility established an added treatment benefit. STEP-HI separately found uncertain additional benefit of testosterone over exercise plus placebo on 24-week walking distance in older women after hip fracture. Only aggregate results from STEP-HI inform this comparison. [Mobility estimates](clinical.csv) · [Discharge destinations](destinations.csv) · [Kronborg trial](https://doi.org/10.1371/journal.pone.0179867) · [STEP-HI](https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2834116)

## Prioritizing scarce rehabilitation sessions

Age, prefracture New Mobility Score and mobility at inclusion were available before additional strengthening. We trained on 23 development controls and validated in 22 controls and 22 intervention recipients. Capacity was 15 people across both arms. In validation controls, ParticleGAN captured 2 of 6 shortfalls and logistic regression captured 3. The model-based allocation estimate was 9.8 more shortfalls per 100 than allocating the same number of places at random. The conservative 95% interval ranged from 32.7 more to 22.7 fewer. The small study cannot support assigning extra strength training with this score. [Allocation estimates](allocation.csv) · [Counts by risk group and arm](priority_groups.csv)

| Probability model | Brier score | Log loss | Shortfalls among prioritized reference patients |
| --- | ---: | ---: | ---: |
| Training prevalence | 0.198 | 0.586 | 3/8 |
| Training-patient kernel | 0.274 | 1.013 | 2/5 |
| Logistic regression | 0.235 | 0.694 | 3/6 |
| ParticleGAN (primary) | 0.275 | 1.014 | 2/5 |


Lower Brier score and log loss indicate better probability estimates. The frozen rule required lower losses than all three comparators with paired 95% intervals excluding zero and at least as many captured shortfalls as logistic regression. ParticleGAN did not meet the rule. The clinical score and capacity have only been evaluated retrospectively. [Full scores](scores.csv) · [Paired intervals](paired_errors.csv) · [Selection result](selection.csv)

## Reproduction

All fits use the ALZ Unified v17 participant trainer, ParticleGAN 0.16.2, 64 particles, 3,000 updates, two seeds and 4,096 draws per fit. Development data determine standardization and fitting. The model reads development features and outcomes plus a separate validation table containing only keys, partition and baseline inputs. The validation outcomes and assigned arms enter scoring after the forecast is frozen. At each seed the two specified transport settings produced identical generator, critic and prior states and identical forecasts in this study. Thus they contribute two seed runs’ worth of variation. [ALZ formulation](../patient_outcomes/formulation.json) · [Fit receipts](fits) · [Variant comparison](variants.csv) · [Protocol](PROTOCOL.md)

Run from the repository root in the pinned Python environment. The source download is verified by SHA-256. The combined replay checks the registered studies and their saved outputs. To refit separately, run `python research/activity_outcomes/train.py fit primary 22` after preparing the inputs in a new checkout. Repeat for both seeds and variants.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt openpyxl==3.1.5
python -B research/verify_formulation.py --check-pypi
python -B research/activity_outcomes/train.py prepare
python -B research/activity_outcomes/train.py freeze
python -B research/activity_outcomes/analyze.py
python -B research/activity_outcomes/clinical.py
python -B research/activity_outcomes/variants.py
python -B research/activity_outcomes/test_study.py
python -B research/replay_treatment.py
```
