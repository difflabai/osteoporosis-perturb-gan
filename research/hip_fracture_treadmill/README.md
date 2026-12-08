# Should hip-fracture rehabilitation add projected stepping targets?

**The trial gives no reliable reason to choose projected targets over ordinary treadmill training for an individual patient.** Four weeks after training, independent level-ground walking was documented in 15/24 assigned projected targets, 16/23 assigned ordinary treadmill and 14/23 assigned usual physiotherapy. The held-out model predicted essentially the same chance under either treadmill option for every participant. One executive-function subgroup merits replication, but its apparent advantage depends on who returned for assessment. [Frozen protocol](PROTOCOL.md) · [Randomized comparisons](walking_contrasts.csv) [Separate rehabilitation-arm model comparison](separate/README.md)

![Walking outcomes in the three assigned groups and the projected-versus-ordinary difference by executive function](walking_after_training.png)

## What did the 70 randomized participants experience?

Van Ooijen and colleagues randomized older adults in an inpatient rehabilitation center after a fall-related hip fracture. Average age was 83 years. Participants had to be able to bear weight and tolerate the sessions. The trial excluded people with severe uncorrected visual impairment or MMSE below 18. The projected-target treadmill trained stepping around visual obstacles and toward targets. The ordinary treadmill trained walking without that visual content. Both groups also received usual physiotherapy. The median number of actual treadmill sessions was 11 with targets and 12 without. The authors reported no serious training-related adverse events. The study did not measure a difference in subsequent fragility fractures. [Trial and eligibility](https://doi.org/10.1186/s12877-016-0388-x) · [Public participant workbook](https://doi.org/10.6084/m9.figshare.c.3653957_D2.v1)

| Four weeks after the six-week program | Projected targets | Ordinary treadmill | Usual physiotherapy |
| --- | ---: | ---: | ---: |
| Randomized | 24 | 23 | 23 |
| Assessed for walking | 17 | 17 | 17 |
| Independent on level ground, FAC ≥4 | 15 | 16 | 14 |
| Needed help or supervision, FAC <4 | 2 | 1 | 3 |
| No recorded assessment | 7 | 6 | 6 |
| Mean POMA mobility score among those assessed, out of 28 | 20.24 | 20.65 | 19.47 |

The estimated difference in **documented** independence between the treadmill groups was −7.1 percentage points (95% CI −31.8 to +19.1). Among assessed participants it was −5.9 points. Allowing every missing participant in either arm to have succeeded or failed gives a range of **−33.2 to +22.1** points for actual walking in the randomized groups. Those are bounds from missing observations, separate from sampling uncertainty. Among people documented below FAC 4 at baseline, 13/21 on targets and 15/22 on ordinary treadmill regained that threshold by the four-week visit. At one year all 34 people with a recorded FAC were independent, and 36 of the original 70 lacked that measurement. [Counts at each visit](arm_outcomes.csv) · [Observed and missing-outcome comparisons](walking_contrasts.csv)

The intervention-specific measures also leave an advantage uncertain. At four weeks, mean success at avoiding obstacles was 89.2% on targets versus 83.3% on ordinary treadmill (difference +5.9 points, 95% CI −10.6 to +22.4). Obstacle walking speed differed by +0.06 km/h (−0.52 to +0.63), and ordinary walking speed by +0.04 km/h (−0.55 to +0.63). POMA, the paper's primary mobility scale, differed by −0.41 points (−2.63 to +1.80). These are exploratory observed-case Welch intervals. Nottingham extended daily-activity scores also had a wide interval. [Task-specific outcomes and denominators](task_outcomes.csv)

## Did individual predictions improve the offer?

Each participant received a cross-fitted prediction for all three assignments using only baseline POMA, FAC, pre-fracture walking-distance group and five-minute Trail Making Test B completion. We retained all 70 randomized records. For each of three folds we fitted both ALZ Unified v17 settings at seeds 22 and 251 for 3,000 updates using the current PyPI ParticleGAN 0.16.2 wheel. Consecutive sets of six enrollment numbers stayed together across folds. The model learned a joint distribution of the baseline features and documented walking. For each potential assignment we selected the closest quarter of generated baseline profiles to estimate success. The training folds set all medians, means and standard deviations. The protocol and probabilities were committed before scoring. [Formulation](../replication_priorities/inputs/formulation.json) · [Fitting](fit.py) · [Held-out probabilities](forecasts.csv)

| Rule at a ten-percentage-point minimum predicted benefit | Brier error on randomized assignments ↓ | Projected-target offers / 70 | Estimated gain vs ordinary treadmill for everyone |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 0.219 | 0 | 0 points, identical offers |
| ParticleGAN challenger | 0.219 | 0 | 0 points, identical offers |
| Other participants' training-arm frequencies | 0.250 | 24 | −17.3 points (−42.0 to +7.4) |
| Logistic regression with baseline interactions | 0.253 | 16 | −2.0 points (−17.0 to +12.9) |

ParticleGAN predicted identical probabilities for the two treadmill assignments in 63 people. Across all 70, the estimated added benefit ranged from −0.10 to +0.24 percentage points. At a strictly positive threshold it would offer targets to three participants. Its average Brier error fell from 0.327 at 750 updates to 0.292 at 1,500 and 0.219 at 3,000. The paired settings produced identical states and draws at each seed and fold. The better final probability score did not establish a treatment-selection advantage. Nineteen of the 25 people without documented independence had no visit, so the forecast also reflects follow-up availability. [Individual offers](offers.csv) · [Calibration by assigned arm](model_scores.csv)

We evaluated each rule against actual random assignments with augmented inverse-probability weighting. Every rule uses the same cross-fitted logistic outcome estimates and nominal assignment probability 1/3. We also provide the unaugmented estimates, allocation matches and sensitivity to unobserved outcomes. Intervals for the augmented differences use 12 enrollment groups and hold the learned offers fixed. They are approximate in this small single trial. The individualized rule missed its prespecified advancement criteria. The data leave room for meaningful benefit or harm from adding targets. [All policy estimates, thresholds and intervals](policy_values.csv)

## Does executive function identify a group to study?

The original paper suggested pre-fracture walking distance and executive function as possible modifiers in post hoc analyses. Among people unable to finish Trail Making Test B in five minutes, **7/8** on projected targets and **5/9** on ordinary treadmill had documented independent walking at four weeks. Among those who completed the test, the corresponding counts were **7/15** and **11/14**. One participant's baseline test classification was missing. The short-distance subgroup had a much smaller documented difference, +3.6 points (95% CI −26.2 to +33.6). [Subgroup contrasts](walking_contrasts.csv)

The executive subgroup differences were +31.9 and −31.9 points. Their interaction on documented walking was +63.8 points, with an exploratory unadjusted Welch 95% interval of +7.2 to +120.5. This difference of two differences can exceed 100 points. Assessment availability itself had a +39.4-point interaction. The compatible interaction for actual walking spans **−9.5 to +97.8 points** when the missing outcomes vary. Immediately after training the interaction among assessed participants was +3.9 points and at one year it was zero because every assessed participant crossed the threshold. The incomplete-test group had four-week mean POMA scores of 19.43 versus 19.17, offering little corroboration of a large mobility gain. [Follow-up and mobility by subgroup](executive_function.csv) · [Interaction and missingness](executive_interactions.csv)

An exploratory rule offering projected targets only to baseline test noncompleters would select 25/70. Its estimated gain versus ordinary treadmill for everyone was +10.2 points (approximate 95% interval −11.1 to +31.4). This rule was examined after seeing subgroup outcomes. A separate fracture-rehabilitation trial could prespecify that comparison, retain participants after early discharge and measure independent walking, community activity and falls. Selecting treatment on this test is premature. [Exploratory rule](policy_values.csv)

## What do the fall records show?

In the hip-fracture trial, 14/24, 16/23 and 16/23 participants contributed fall diaries for targets, ordinary treadmill and usual therapy. The two treadmill groups each recorded 11 falls (13.51 and 15.14 person-years) and two recurrent fallers. Usual therapy recorded 20 falls in 15.50 person-years and four recurrent fallers. The raw projected-to-ordinary rate ratio was 1.12, with a participant-bootstrap interval of 0.11–6.38 among finite resamples. Removing one diary contributor at a time gave ratios from 0.55 to 1.96. The source table reports 0.77 falls per year for ordinary treadmill. Dividing its own 11 falls by 15.14 years gives 0.73. The published adjusted analysis used negative binomial regression. [Diaries by arm](falls_by_arm.csv) · [Rate ratios](fall_comparisons.csv) · [Single-participant influence](fall_influence.csv)

The separate V-TIME trial provides stronger evidence for reducing **total falls** in older community-dwelling recurrent fallers. It randomized 302 people to treadmill training with or without nonimmersive virtual reality. Its six-month adjusted fall-rate ratio was **0.58 (95% CI 0.36–0.96)**. In the 282 analyzed, the authors' table recorded 817 falls with VR versus 1,083 with ordinary treadmill. The proportion falling at least twice was 62/146 versus 49/136 (difference +6.4 points, 95% CI −4.9 to +17.5). The Parkinson's subgroup supplied 489 and 1,013 of the respective total falls. The six-month event burden, recurrent-faller proportion and recovery of walking after a recent hip fracture answer different clinical questions. V-TIME used a different system in a different population and cannot validate the post-fracture assignment rule. [Randomized V-TIME trial](https://pubmed.ncbi.nlm.nih.gov/27524393/) · [Authors' table and manuscript](https://doi.org/10.25405/ncl.34285065.v1) · [Extracted group counts](vtime_counts.csv) · [Recurrent-faller contrasts](vtime_recurrent.csv)

## Reproduce

Run from this directory using the shared training environment, pandas, openpyxl, SciPy, statsmodels, scikit-learn, Matplotlib and Poppler. The scripts verify source hashes, model states, generated draws and output tables. The derived data use van Ooijen et al.'s public Additional file 3 under its publisher-supplied CC BY/CC0 terms. Participant numbers reproduce the ordering in the shared workbook. [Source workbook and licensing](https://doi.org/10.6084/m9.figshare.c.3653957_d2.v1) · [ALZ training dependencies](../replication_priorities/risk_readout/requirements.txt)

```bash
python -B sources.py /tmp/treadmill-hip-fracture.xlsx
for fold in 0 1 2; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python -B fit.py "$fold" "$setting" "$seed"
    done
  done
done
python -B forecast.py
python -B score.py
python -B subgroups.py
python -B transfer.py
python -B vtime.py /tmp/vtime-manuscript.pdf
python -B figure.py
```
