# What should change after a high-risk MRI in an osteoporotic vertebral fracture?

Among 166 women with known 48-week outcomes, 10 of 20 fractures with fluid-like T2 signal failed to unite, compared with 19 of 146 with other baseline MRI findings. Adding diffuse low T2 signal identified 20 of the 29 later nonunions. These findings support investigating closer follow-up for high-risk scans. Using the scan to select a rigid brace or early surgery would require evidence that the treatment improves what patients can do. [48-week cohort](https://pubmed.ncbi.nlm.nih.gov/32044808/) · [Protocol](PROTOCOL.md)

## How many cases does MRI find?

| Baseline T2 rule | Sent to closer review | Later nonunions captured | Missed per 100 assessed | Specificity | Positive predictive value | Negative predictive value |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fluid | 20/166 | 10/29 (34%) | 11.4 | 93% | 50% | 87% |
| Fluid or diffuse low | 62/166 | 20/29 (69%) | 5.4 | 69% | 32% | 91% |

Including diffuse low signal would send 42 more women for review and identify 10 additional later nonunions, or 4.2 extra reviews for each additional case. Nine women who eventually had nonunion would still be missed. The study did not assign additional reviews or test whether they improve recovery. At 48 weeks the nonunion group had lower mean walking scores (47.3 vs 64.9 out of 100) and quality of life (EQ-5D 0.67 vs 0.77). The groups already differed in walking at entry (9.9 vs 20.5). Pain averaged 32.8 vs 26.1 at week 12 and 37.8 vs 25.0 at week 48. The latter comparison had p = 0.06. [Cohort, tables 1–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7294748/) · [MRI counts](cohort.csv)

These were women aged 65–85 with a recent single fracture from T10 through L2 in a Japanese brace trial at 71 hospitals, enrolled in 2014–2016. MRI and radiography assessed a persistent gas- or fluid-filled cleft at 48 weeks. Only 166 of 284 enrollees had the assessments required here. Exclusions and losses included six operations (four for neurologic deficits, one for severe pain and one for spinal stenosis), three deaths, 62 missing baseline or final MRIs and 34 unspecified losses. The complete-case 17.5% rate (29/166) describes survivors with sufficient imaging. The parent trial's outcomes below share participants. [Participant flow and definitions](https://pmc.ncbi.nlm.nih.gov/articles/PMC7294748/)

## Can the six-month estimates transfer?

The source study enrolled 218 people with recent fractures during 2012–2015. Of these, 153 completed six months. Its three reported baseline test characteristics imply one integer table with at most 153 participants. Sixteen of 31 fluid-positive and 14 of 122 other fractures had delayed union. At one month, no single table of that size reproduces all three percentages under ordinary one-decimal rounding. Allowing a discrepancy of 0.1 percentage point admits two tables, both with 19 detected among 29 cases. If these 29 belong to the original 30 cases, between 3 and 14 cases could have been newly detected at one month. The paired observations would identify that number. The reported 62.5% positive predictive value at both scans uses the broader high-or-diffuse-low definition. The source came from the Osaka group. Calendar time overlaps the 48-week cohort, and public data do not provide patient identifiers for cross-study linkage. The follow-up durations and definitions also differ. [Six-month cohort](https://pubmed.ncbi.nlm.nih.gov/27344644/) · [Count reconstruction](source.py)

Four fits used the current ParticleGAN 0.16.2 wheel and the ALZ Unified v17 trainer, settings, seeds and 3,000 updates. All four forecasts were committed before extracting the later cohort's numerical tables. The protocol discloses which published summaries were already known. The ML inputs contain only the two baseline MRI categories and the source healing counts. [Frozen fits](https://github.com/difflabai/osteoporosis-perturb-gan/tree/cd65518/research/vertebral_bracing) · [ALZ formulation](../replication_priorities/inputs/formulation.json)

| Six-month model | Forecast for fluid | Forecast for other scans | Individual Brier error at 48 weeks, lower is better |
| --- | ---: | ---: | ---: |
| Overall source rate | 19.6% | 19.6% | 0.14464 |
| Source rates by MRI | 51.6% | 11.5% | 0.12992 |
| MRI rates with five pooled pseudo-observations per group | 47.2% | 11.8% | 0.12991 |
| Primary ParticleGAN, average over seeds | 46.6% | 19.0% | 0.13296 |
| Challenger ParticleGAN, average over seeds | 45.3% | 17.0% | 0.13133 |
| Observed 48-week risk | 50.0% | 13.0% | — |

Primary minus empirical Brier error was +0.00304 (conditional 95% bootstrap interval −0.00282 to +0.00926). Resampling used the same held-out people for each method and fixed the number of cases. Source uncertainty and the missing target participants are outside the interval. Clipped continuous readouts gave errors of 0.13341 and 0.13190 for primary and challenger. All step-specific readouts and final states are available. [Model results](results.json) · [Scoring](score.py)

| Threshold for offering review | Review everyone | Review fluid only | Review fluid or diffuse low | Primary model |
| --- | ---: | ---: | ---: | ---: |
| 10% | 8.30 | 5.35 | 9.24 | 8.30 |
| 20% | −3.16 | 4.52 | 5.72 | 4.52 |
| 30% | −17.90 | 3.44 | 1.20 | 3.44 |

Values are true-positive equivalents per 100 under the threshold's assumed cost of unnecessary review. Reviewing nobody scores zero. At 20% the primary rule made the same decisions as the fluid-only rule. It missed 19 of 29 cases, exceeding the prespecified maximum of 20% missed. Even the broader rule missed 31%. Neither model qualified for clinical triage. A next prospective study could record both scan features, pain, new neurologic impairment, walking, rescue procedures and outcomes of everyone initially enrolled, then randomly compare the added follow-up with usual care. [Decision rules](PROTOCOL.md) · [Exact results](results.json)

## Does the scan tell us which treatment works?

**Rigid or soft bracing.** In the parent trial, 141 women were assigned a rigid brace and 143 a soft brace for 12 weeks. Rigid bracing preserved 3.9 percentage points more anterior vertebral height at week 12 (95% CI 0.03 to 7.8). At week 48 the advantage was 2.5 points (−1.8 to 7.0). At week 48, soft minus rigid was −1.9 points for back pain (−8.7 to 5.1) and +0.4 for walking (−8.5 to 9.3). The investigators had primary outcome data for 228/284 and used multiple imputation. At 12 weeks 84/130 and 84/133 respondents reported wearing the rigid and soft braces for over 12 hours a day. At 48 weeks 97/114 and 96/114 reported taking no analgesics. New vertebral fractures occurred in seven and nine patients, and the trial reported zero and two secondary operations. The separate imaging analysis used a broader description of operations among its exclusions. [Randomized trial, tables 2, 4 and 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC6406237/)

Among participants with the required scans, 15/84 rigid-brace recipients and 14/82 soft-brace recipients had nonunion. Published tables identify brace by outcome and MRI by outcome, but lack the joint brace-by-MRI counts. Enumerating all compatible assignments gives rigid-minus-soft risk differences from −100 to +100 percentage points within the fluid group, and −87.5 to +89.4 within the broader group, conditional on both arms being represented. These are sharp bounds on the descriptive contrasts in the imaged subset. Opposite treatment conclusions fit the same published margins. [Cohort, tables 1 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7294748/) · [Enumeration](score.py)

**Early balloon kyphoplasty or bracing.** A prospective kyphoplasty cohort and historical brace controls had fluid or diffuse low signal and initial pain of at least 4/10. The unmatched 12-week pain difference was −8.4/100. After matching 42 pairs on age, sex and fracture location, mean pain was 23.5 vs 27.2 (difference −3.7, p = 0.45). Anterior height was 66.4% vs 48.6% (difference +17.8 points). Residual differences in referral or injury severity remain possible, and the matched report does not establish equivalence for pain. In an earlier MRI-selected prospective comparison, the proportion losing daily activity at six months was 5.6% with kyphoplasty vs 25.6% with conservative care. That 20-point difference supports testing preservation of independence in a randomized high-risk population. The two historical comparisons cannot establish the benefit for an individual or be assumed independent. [12-week matched comparison](https://pubmed.ncbi.nlm.nih.gov/42601516/) · [Six-month activity comparison](https://pubmed.ncbi.nlm.nih.gov/29958202/)

**Other randomized evidence.** In FREE, 300 people with one to three painful vertebral fractures were assigned to kyphoplasty or non-surgical care. Physical health scores improved 5.2 points more with surgery at one month (95% CI 2.9 to 7.4), and the investigators attributed two serious adverse events to kyphoplasty. The trial did not estimate a fluid-signal treatment interaction. In a separate 60-person Korean trial of stable single-level fractures, no brace met the prespecified 10-point noninferiority margin for 12-week disability versus both soft and rigid braces (adjusted ODI 36.0, 37.8 and 33.5, respectively). A 160-person randomized trial *after vertebroplasty* reported 12-week disability scores of 22.5 with rigid followed by soft bracing, 22.8 with soft, 24.2 without a brace and 28.2 with rigid bracing. It reported no serious adverse events. The recruiting VERSUS study compares augmentation with posterior fusion in severe fractures, with disability at 24 weeks as its primary endpoint. That comparator will answer a different surgical decision. [FREE](https://pubmed.ncbi.nlm.nih.gov/19246088/) · [Korean trial](https://pubmed.ncbi.nlm.nih.gov/25471910/) · [Postoperative trial](https://pubmed.ncbi.nlm.nih.gov/41855586/) · [VERSUS registry](https://jrct.mhlw.go.jp/en-latest-detail/jRCT1050240107)

**Other prediction studies.** An earlier Japanese multicenter study reported 49 nonunions among 363 vertebrae in 350 people (48 people had nonunion) and identified high or diffuse low T2 signal as risk markers. A six-feature Chinese score reported apparent AUC 0.918 for a six-month composite including nonunion, progressive collapse, kyphosis or a new neurologic deficit. It selected and assessed its score in the same study. Its abstract reports 201 completers and 29.9% failures, whereas table 1 lists 163 successes and 60 failures. The available T2 categories in table 2 total 123 successes and 46 failures, with diffuse low signal in 10 and 17 respectively. These denominators and the composite preclude treating its performance as a validation of the frozen nonunion forecasts. [Japanese cohort](https://pubmed.ncbi.nlm.nih.gov/21217433/) · [Chinese study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12975030/)

## Reproduction

Use the [shared risk-readout environment](../replication_priorities/risk_readout/requirements.txt). From the repository root, the following commands check both source studies, recalculate the clinical results and independently refit every saved model. The fit command checks the latest published PyPI wheel, the installed source and ALZ formulation checksum, then compares intermediate readouts, final weights and all final draws.

```sh
python -B research/vertebral_bracing/source.py --fetch
python -B research/vertebral_bracing/extract.py
python -B research/vertebral_bracing/score.py
python -B research/vertebral_bracing/replay.py
for variant in primary challenger; do
  for seed in 22 251; do
    python -B research/vertebral_bracing/fit.py "$variant" "$seed"
  done
done
```
