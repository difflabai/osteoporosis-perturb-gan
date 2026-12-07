# Can an obstacle test identify who can skip a home fall-prevention assessment?

**Seven of 24 hip-fracture patients who cleared every obstacle later reported a fall.** Among people who cleared the course and already walked independently on level ground, six of 21 fell. A rule based on ParticleGAN would have skipped assessments for 30 of the 70 participants, including 12 of the 18 who recorded a fall. These findings argue against using the test to withhold assessment. A separate randomized trial supports testing a predischarge occupational therapy home visit against hospital discharge planning alone. [Walking trial and workbook](https://doi.org/10.1186/s12877-016-0388-x) · [Home-visit trial](https://pubmed.ncbi.nlm.nih.gov/30642194/)

## What happened after the walking test?

Van Ooijen and colleagues randomized 70 older adults recovering from fall-related hip fracture to adaptability treadmill, conventional treadmill or usual physiotherapy. After six weeks of rehabilitation, participants walked a 10-metre course with three obstacles. Fall calendars began at this visit and continued for up to one year. Forty-six people provided at least six months of calendars and 35 contributed a full year. These outcomes count falls during observation, including repeat falls. The fall-related hip fracture defined eligibility. [Study methods](https://doi.org/10.1186/s12877-016-0388-x) · [Source data](https://figshare.com/articles/dataset/4502585)

| End-of-training obstacle test | Randomized people in group | Monitored | People who fell | Falls / person-years | Full-year monitors who fell |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cleared every obstacle | 29 | 24 | 7 | 16 / 23.07 | 5 / 19 |
| Missed at least one obstacle | 28 | 22 | 11 | 26 / 21.08 | 9 / 16 |
| No obstacle test recorded | 13 | 0 | Unknown | No calendars | Unknown |

Of the ten people still needing walking help at six weeks, six had calendars and three recorded a fall. Among the 47 already walking independently on level ground, 40 had calendars and 15 fell. Within that latter group, 6/21 with perfect clearance and 9/19 who missed an obstacle reported a fall. A perfect score left substantial risk even under favorable assumptions about missing follow-up. Among all 29 with perfect clearance, seven were known to fall and eight had unresolved annual outcomes. The possible proportion with at least one fall within a year ranged from 7/29 to 15/29 (24% to 52%). The corresponding range after missing an obstacle was 11/28 to 21/28 (39% to 75%). These are bounds on outcomes in this sample. The study did not record where every fall occurred in the public workbook. [Counts and exposure](results.json)

## Can the model improve the decision?

We held out an entire randomized exercise arm at a time. Each model used the other two arms to predict whether a person would record any fall. ParticleGAN learned the number of falls by obstacle-clearance group. Logistic regression used the continuous percentage cleared. Brier error was calculated once for each of the 46 people with a measured test and a calendar. The 30% assessment threshold was fixed before scoring. Everyone without a test was assigned an assessment. [Protocol](PROTOCOL.md) · [Probabilities by held-out arm and test score](results.json)

| Rule | Brier error, lower is better | Assessments skipped / 70 | Recorded fallers missed / 18 | Unresolved annual outcomes among skips |
| --- | ---: | ---: | ---: | ---: |
| Assess everyone | — | 0 | 0 | 0 |
| Skip on perfect clearance | — | 29 | 7 | 8 |
| Overall training fall frequency | 0.258 | 0 | 0 | 0 |
| Training fall frequency by clearance group | 0.285 | 36 | 14 | 12 |
| Logistic regression on clearance percentage | 0.265 | 7 | 3 | 4 |
| ParticleGAN, ALZ primary | 0.269 | 30 | 12 | 9 |
| ParticleGAN, ALZ challenger | 0.268 | 21 | 9 | 8 |

The overall training frequency had the lowest error. The primary model would have skipped 12 people who fell and another nine with unknown annual status. Counting all nine unresolved outcomes as falls gives a one-sided 95% binomial upper limit of 83% among the 30 proposed skips. This exceeds the prespecified 10% research threshold. These limits describe uncertainty for the proposed group and omit model-fitting uncertainty. Repeated falls, model draws and seeds do not increase the number of independent participants. [Held-arm scores and decision criteria](results.json)

## Which intervention has direct evidence?

**A home assessment with an occupational therapist before discharge.** An Australian trial randomized 77 people recovering from hip fracture and planning to return home. Both groups received inpatient rehabilitation and discharge planning. The extra visit group had one hospital readmission in the first 30 days versus ten in the comparison group. There were six versus 14 falls (rate ratio 0.41, 95% CI 0.15 to 1.11). At six months the Functional Independence Measure favored the visit by 11.2 points (95% CI 4.2 to 18.2). The trial did not use an obstacle score to select people. The visit, travel and documentation took a mean 142 minutes and cost A$135.70 in the study’s 2016–17 costing. The interval around total health-service savings included additional costs. [Randomized trial](https://pubmed.ncbi.nlm.nih.gov/30642194/) · [Economic analysis of the same participants](https://doi.org/10.1177/02692155241312065)

**Timing and mode of contact matter to the evidence.** In a separate quasi-randomized study of women after fall-related hip fracture, six of 45 who received a postdischarge occupational therapy home visit fell, compared with 13 of 50 controls. An independently randomized comparison of a single postdischarge telephone call recorded falls in 11/78 intervention and 10/75 control participants. These studies used different participants and provide no head-to-head estimate of visiting versus calling. [Postdischarge home visit](https://pubmed.ncbi.nlm.nih.gov/18509559/) · [Telephone trial](https://pubmed.ncbi.nlm.nih.gov/25184799/)

**Outdoor mobility is a separate patient goal.** In the Swedish supported-discharge study, 88% of home rehabilitation participants took outdoor walks at one month versus 46% in conventional care, which lacked structured rehabilitation after discharge. At one year, 40 participants (85%) versus 36 (75%) had regained their prefracture outdoor walking ability. The groups showed no clear difference in returning to the frequency of outdoor activities. Allocation to geriatric wards preceded consent, which limits causal interpretation. [Early study](https://pubmed.ncbi.nlm.nih.gov/19052241/) · [One-year follow-up](https://doi.org/10.3109/09638280902980910)

The English OUTDOOR feasibility trial randomized 39 people to usual care or usual care plus goal-oriented outdoor mobility practice and motivational support. At 12 weeks, life-space scores were available for 14/20 intervention and 15/19 control participants. The adjusted intervention-minus-control difference was −28.4 points (95% CI −46.0 to −10.8). At six months only 11 people contributed a life-space score and the interval spanned benefit and harm. The trial recorded 17 safety events in seven people and classified none as related and unexpected. Its clinical estimates are exploratory. Measuring life-space, walking outside, falls and readmissions separately would make a replication of a home visit more informative. The value of a visit specifically for people still needing walking help remains unknown. [OUTDOOR results, tables 2 and 6](https://doi.org/10.1136/bmjopen-2026-125285)

## Reproduction

From this directory, use Python 3.11 with the shared ALZ requirements. Each fit verifies the current PyPI release and installed Python source against the reference wheel. The workbook extractor checks the publisher's SHA-256. The source and scoring commands also accept `--workbook /path/to/workbook.xlsx` to use a local copy.

```sh
python3 -m pip install -r ../replication_priorities/risk_readout/requirements.txt openpyxl scipy==1.16.0 scikit-learn==1.4.2
python3 -B source.py
for arm in adaptability conventional usual; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python3 -B fit.py "$arm" "$variant" "$seed" || exit 1
    done
  done
done
python3 -B evaluate.py
```
