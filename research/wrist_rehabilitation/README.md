# Does starting disability identify who gains from added exercises after wrist fracture?

**In the 40 public records, adding closed-chain exercises after cast treatment was associated with a 15.0-point better six-week arm disability score after baseline adjustment (95% CI 8.9–21.2).** All 20 people in the add-on group improved by at least 10 DASH points and two points of activity pain, compared with 11/20 receiving conventional physiotherapy. The trial offers a candidate rehabilitation approach for stable, extra-articular fractures. It gives little evidence for selecting patients by starting disability. Its public sources disagree about enrollment and the variation in the measured outcomes, and every participant was 60 or younger. [Trial](https://doi.org/10.1186/s13102-025-01195-2) · [Author’s public workbook](https://aperta.ulakbim.gov.tr/records/274295) · [Trial registration](https://clinicaltrials.gov/study/NCT06811480)

## The clinical comparison

Both groups attended physiotherapy five days per week for six weeks after cast removal. Conventional treatment included movement, stretching and strengthening. The added program introduced supported wrist loading against a wall and ball rolling from around week three. Participants had radiologically stable AO A1–A2 distal radius fractures treated without surgery. DASH (0–100) measures disability and symptoms of the arm, shoulder and hand. Lower scores are better. The Istanbul trial did not establish fracture risk reduction, long-term functional recovery or safety in people with more complex fractures. It provides no osteoporosis-specific treatment effect. [Interventions and study population](https://pmc.ncbi.nlm.nih.gov/articles/PMC12125848/)

| Six-week outcome | Conventional therapy (20) | Conventional plus closed-chain exercise (20) | Additional benefit |
| --- | ---: | ---: | ---: |
| Mean DASH at baseline → follow-up | 68.65 → 50.50 | 72.25 → 35.14 | 15.0 points at follow-up after baseline adjustment (8.9–21.2) |
| Mean DASH improvement | 18.15 | 37.11 | 19.0 points (12.9–25.1) |
| Mean activity pain at baseline → follow-up, 0–10 | 6.75 → 3.35 | 7.35 → 2.40 | 1.16 points at follow-up after baseline adjustment (0.14–2.19) |
| Improved by ≥10 DASH points and ≥2 activity-pain points | 11/20 | 20/20 | 45.0 additional responders per 100 (20.0–65.8) |

The intervals are 95% sampling intervals conditional on these records. Conventional therapy also produced recovery. The baseline-adjusted disability estimate exceeds the audit’s ten-point target, while its interval includes smaller benefits. The difference in unadjusted improvement using the paper’s change means and SDs is 19.0 points (12.6–25.3). The groups also differed in the duration the paper labels time in cast, 35.5 versus 40.7 days. Adjustment for that measure, age and initial activity pain gave a 16.5-point benefit (9.3–23.7). In the baseline-by-treatment model, each ten points more starting disability changed the estimated add-on benefit by −0.8 points (−13.3 to +11.7). Both arms contained baseline scores from 67 to 80. There was no intermediate assessment immediately before the exercises diverged, long-term follow-up, or comparative harms table. [Analytic records and license](DATA-LICENSE.md) · [Clinical estimates](results.json)

## Can the public sources be reconciled?

The published tables and deposit agree on all six DASH means (before, after and change in each arm). **None of the 30 published standard deviations** for the five measures, two arms and three time summaries matched the workbook at the reported precision. For example, conventional six-week DASH was 50.50 in both sources, but its SD was 8.34 in the records versus 12.81 in print. The add-on group’s final activity pain averaged 2.40 in the workbook and 2.00 in print. Movement measurements also diverge. The extra mean wrist-flexion gain was 6.35° in the records and 13.30° from the paper’s table. Participant responder counts, covariate adjustments and patient-level forecasts come from the deposit and depend on its validity. [Paper Tables 1–2](https://pmc.ncbi.nlm.nih.gov/articles/PMC12125848/) · [Side-by-side audit](results.json)

ClinicalTrials.gov lists **20 actual participants** and an eight-week DASH outcome. The paper and deposit describe 40 people at six weeks. Registration was first posted February 6, 2025, after the December 6, 2024 start. The repository lists February 17, 2025 as its publication date, and the journal received the paper February 25. The registry lists primary completion March 9 and study completion April 2. These records do not explain the chronology or establish which participant set underlies the registration. As a sensitivity only, if ten people from each sheet belonged to a 20-person cohort, its unadjusted additional mean DASH improvement could range from 3.7 to 34.2 points depending on which people were included. The authors report random allocation, but also describe assigning numbers by order of presentation and separating numbers 1–20 from 21–40. The workbook numbers restart at one within each arm. Allocation order cannot be verified from it. [Registration](https://clinicaltrials.gov/study/NCT06811480) · [Dated deposit](https://aperta.ulakbim.gov.tr/records/274295) · [Article and publication history](https://doi.org/10.1186/s13102-025-01195-2)

## What the individual forecasts changed

Each of five folds held out four people per arm. The model learned paired baseline and six-week DASH scores in the other 32 people. For a held-out person it sampled each treatment group, matched on starting disability and forecast a final score under each choice. Prediction error uses the outcome on the treatment that person actually received. Unobserved individual treatment effects cannot be scored from this trial. All 20 ParticleGAN 0.16.2 fits used the unchanged ALZ Unified v17 settings. Each matched primary/challenger pair reproduced identical stored network parameters and draws. [Protocol](protocol.md) · [ALZ formulation](../replication_priorities/inputs/formulation.json) · [Held-out forecasts](predictions.csv)

| Method | Mean absolute error in DASH points | People offered add-on at a ten-point minimum benefit |
| --- | ---: | ---: |
| Training mean for each arm | 7.29 | 40/40 |
| Baseline-adjusted regression with a common slope | 7.40 | 40/40 |
| Separate baseline slopes in the two arms | 7.66 | 40/40 |
| Four nearest actual starting scores in each arm | 8.45 | 37/40 |
| ParticleGAN, primary or challenger | 9.26 | 0/40 |
| ParticleGAN with training-arm mean correction, explored after scoring | 7.72 | 24/40 |

The primary model’s mean predicted add-on benefit was 0.002 DASH points. Even its largest forecast was under 0.1 points. Its care rule would withhold the add-on from everyone. At a ten-point assumed burden per add-on, the estimated net loss was 50.23 for conventional therapy for everyone and 45.42 for the add-on for everyone, a 4.80-point difference (approximate 95% interval −0.67 to +10.28). Lower is better. The correction restored each training arm’s average observed score before forecasting the held-out people. It reduced forecast error, but its selection rule still had an estimated net loss of 50.20. The burden represents a research threshold, not a measured treatment cost. These are internal comparisons using a common cross-fitted regression and the reported equal allocation probability. Small-sample intervals on prediction and policy differences omit uncertainty from refitting or changing hospitals. [Calibrated forecasts](calibrated_forecasts.json) · [Error by arm, paired comparisons and burden sensitivities](results.json)

## What can be used in older patients?

An independent trial in **74 people over 60** with extra-articular wrist fractures compared six weeks of supervised physiotherapy with home exercise. Supervision improved Patient-Rated Wrist Evaluation scores by 18.6 points at six weeks (95% CI 12.8–24.3) and 18.5 at one year (12.7–24.2). At two years the difference was 3.3 points (−2.4 to +9.0). This provides direct evidence for offering supervised rehabilitation in that population. It leaves the incremental contribution of wall loading and ball rolling unresolved. The Istanbul trial enrolled people aged 41–60, used a different scale and compared two supervised programs. Confirming its sample and replicating that specific treatment comparison in older adults with fragility fractures would change whether the add-on merits routine use. [Older-adult randomized trial and two-year follow-up](https://pubmed.ncbi.nlm.nih.gov/38875842/)

## Reproduce

The extractor verifies the exact workbook hash, sheet names, row identities and score columns. Training uses the [ALZ environment](../replication_priorities/risk_readout/requirements.txt). Source parsing uses openpyxl, and evaluation uses SciPy and statsmodels. Run from this directory. Without the write flag, each step checks the saved evidence. Verification includes replacing all held-out end scores with unreadable values and confirming that the training inputs and held-out features stay identical.

```sh
python extract.py
python sources.py
for fold in 0 1 2 3 4; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python fit.py "$fold" "$variant" "$seed"
    done
  done
done
python predict.py
python calibrate.py
python evaluate.py
python verify.py
```
