# Who should get earlier bone-density follow-up after stopping denosumab?

**In an independent Swiss cohort of 104 women, reviewing the 26 highest CTX readings identified 18 of 52 women with substantial lumbar-spine bone loss. ParticleGAN identified an expected 17.3 at the same capacity.** Random ordering would identify 13 on average. The marker helped order appointments, but even the highest-CTX rule left 34 of the 52 losses outside the first quarter. It took 80 scans in marker order to capture 47 losses and 101 to capture all 52. These are retrospective workload estimates. [Complete results](scores.csv) · [Scan counts at every capacity](capacity.csv) · [Original Swiss study](https://doi.org/10.1007/s11657-026-01747-0)

![Bone losses identified as the number of scan slots increases in the independent cohort](scan_capacity.png)

## What changed at the same scan capacity?

We trained the model in an Italian clinic and froze the predictions before reconstructing the Swiss outcome order. In ReoLaus, the outcome was two-year standardized lumbar-spine T-score loss of at least 0.2 relative to the end of denosumab efficacy. Each woman contributed one outcome. The first-year time-averaged CTX measurement includes time over which bone loss could already have occurred. These scores measure recognition of total loss through year two. They cannot isolate loss newly occurring in the second year. [Protocol and amendment](PROTOCOL.md) · [Frozen predictions](forecasts.csv)

| Follow-up priority | Losses found with 26 scans | Losses outside the first 26 | Losses found with 52 scans | Scans for at least 47 of 52 losses |
| --- | ---: | ---: | ---: | ---: |
| Highest CTX first | 18 | 34 | 31 | 80 |
| Italian linear regression on CTX rank | 18 | 34 | 31 | 80 |
| Italian ParticleGAN | 17.3 | 34.7 | 31 | 84 |
| Random order | 13 | 39 | 26 | 94 |

Fractional counts are expected yields under equal chances within a tied priority. At quarter capacity the two model seeds captured 17.3 and 16.7 expected cases. The ensemble difference versus CTX was −0.67 cases (paired 95% bootstrap interval −3.91 to +2.49). It fell short of the prespecified two-additional-case requirement. The whole-ranking AUCs were 0.675 for the ensemble and 0.674 for CTX, showing why the prespecified appointment budget mattered. At the Swiss paper's best combined sensitivity and specificity, 68 reviews would capture 43 losses and miss nine. This threshold was optimized on that Swiss cohort. [Paired uncertainty](intervals.csv) · [Original ROC counts](roc_order.csv)

**The model could not separate the 39 highest marker ranks.** At 3,000 updates the generated CTX ranks ranged from 0.305 to 0.635 for one seed and 0.346 to 0.600 for the other. The observed training ranks extended from 0.011 to 0.989. At high CTX, the nearest quarter of generated samples became the same set for many queries. All 39 women therefore shared the top ensemble score. Of them, 26 had lost bone density. Uniformly breaking the tie for 26 slots yields an expected 17.3 losses, with a central 95% tie-breaking range of 15–20. Breaking that tie by the measured CTX value yields 18. At 750, 1,500 and 3,000 updates the ensemble found 14.2, 16.9 and 17.3 respectively. The primary and challenger settings produced identical archived states and samples at each matched seed. [Generated CTX ranges](generated_rank_range.csv) · [Tie calculations](ties.csv)

## What was recoverable from each study?

- **Italy, model development.** Grassi and colleagues included 52 people, 49 women and three men. All received a first zoledronate infusion six to seven months after the last denosumab injection. Six months after infusion they measured CTX and gave a second infusion at ≥280 ng/L. DXA follow-up averaged 17 months after denosumab discontinuation. Forty-four distinct paired markers were recovered from Figure 4, right panel. The squared correlation between the digitized CTX and spine BMD changes was 0.153 versus 0.148 in the paper. The graph gives no panel denominator. Overlapping markers and missing measurements cannot be distinguished from the published image. We fitted the joint distribution of CTX percentile and percent change in lumbar-spine BMD, with Italian-only scaling. Both settings and seeds used the verified current ParticleGAN 0.16.2 wheel, the ALZ Unified v17 specification, 3,000 updates and 4,096 draws per checkpoint. [Italian paper](https://doi.org/10.1210/clinem/dgae224) · [Source observations](italy.csv) · [Training](fit.py)
- **Switzerland, external scatterplot.** We recovered 91 distinct points from the middle panel of Figure 2, labeled n=104. Eighty-one circular markers could be located automatically, and ten additional markers were partly covered by other points or the fitted lines. With 22 places among the 91, CTX found 15 of 48 plotted losses and the model found 14.94. Restricting the calculation to the 81 automatically located circles gave 12 versus 12.03. Neither the 0.15 nor 0.25 loss cutoff favored the model in the 91-point comparison. A one-pixel perturbation of each coordinate gave 14–15 captured by CTX and 14.88–15.53 by the model. Single Italian CTX values in ng/L and time-averaged Swiss CTX expressed relative to a laboratory reference were converted to within-cohort ranks. Their numerical thresholds are not interchangeable. [Marker centers](swiss_pixels.csv) · [Coordinate sensitivity](coordinate_sensitivity.csv)
- **Switzerland, complete cohort.** Table 3 and Figure 3 report 52 losses and 52 controls. Each vertical step in the empirical ROC adds a loss and each horizontal step adds a control as the CTX threshold decreases. We independently read all 104 increments and checked all 52 horizontal crossings. The recovered AUC rounded to 0.674 and the maximum Youden index to 0.346, matching the authors. This reconstructs class order by marker rank for all 104, without individual identities or CTX concentrations. Every edge was unambiguous at this resolution. As a sensitivity we collapsed every consecutive run of cases or controls into one tied marker value. This left the quarter-capacity comparison unchanged. The Swiss study's aggregate findings were public during design. [Extraction](roc.py) · [Independent verification](verify.py) · [ReoLaus figures and methods](https://doi.org/10.1007/s11657-026-01747-0)

## What does this say about treatment or fracture prevention?

The two clinics changed bisphosphonate treatment in response to CTX or clinical judgment. These cohorts cannot establish that another infusion benefits a particular person. In Italy, five of 52 people had a fracture and all five ultimately received two infusions. The one participant with multiple clinical vertebral fractures fractured **before the first infusion**. In the Swiss paper's broader two-year DXA comparison, fractures after denosumab were recorded in 3/57 women with spine loss and 3/57 without it. The complete CTX rank comparison has no linked fracture outcomes. [Italian event chronology](https://doi.org/10.1210/clinem/dgae224) · [Swiss Table 2](https://doi.org/10.1007/s11657-026-01747-0)

A separate randomized trial in Taiwan compared a single 5 mg zoledronate infusion with continued denosumab (60 mg every six months) after at least two years on denosumab. The one-year median lumbar-spine BMD change was −0.68% in the zoledronate group (n=76) and +1.30% with continued denosumab (n=25). Total hip and femoral neck BMD differences were statistically inconclusive. Three vertebral fractures occurred after the switch, while one femoral-neck fracture occurred with continued denosumab. The small event counts leave comparative fracture risk uncertain. None of these studies tests whether a CTX-prioritized scan schedule prevents fractures. [Randomized treatment comparison](https://doi.org/10.1001/jamanetworkopen.2024.43899)

## Replay

Use the pinned treatment environment, curl, Poppler, Pillow, NumPy, pandas, SciPy, scikit-learn and Matplotlib. The source commands fetch both publisher PDFs when missing, verify their SHA-256 digests, and use the original embedded images. Pixel coordinates in the annotations refer to the panel crops defined in the source script. Candidate circle centers were located with OpenCV 4.8 Hough gradients (one-pixel resolution, minimum separation 6 pixels, edge threshold 80, accumulator threshold 6, radii 4–6 pixels in Italy and 4–7 in Switzerland). In Switzerland we inspected residual dark regions, added ten visible partial discs, and refined centers against dark disc outlines while masking blue fitted lines. The original PDF crops and reviewed pixel tables are the extraction record. The rank forecasts cover all possible single or tied midranks for the complete cohort. The stored numeric data and model states permit offline scoring.

```bash
python -B source.py italy /tmp/denosumab-ctx
python -B source.py swiss /tmp/denosumab-ctx
for setting in primary challenger; do
  for seed in 22 251; do python -B fit.py "$setting" "$seed"; done
done
python -B forecast.py
python -B source.py swiss /tmp/denosumab-ctx --outcomes
python -B roc.py /tmp/denosumab-ctx
python -B score.py
python -B capacity.py
python -B verify.py /tmp/denosumab-ctx
```
