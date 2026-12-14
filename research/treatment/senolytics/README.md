# Does high T-cell p16 identify a bone response to dasatinib plus quercetin?

**Recheck the radius result with the trial team. Do not select patients on this evidence.** Among 60 randomized women, allowing a different treatment effect at high p16 reduced held-out squared error at the radius by 5.3% versus a common effect. It increased error at the femoral neck, spine and for the primary resorption endpoint. No interaction met the full [decision rule](PROTOCOL.md). The strongest signal has a source-data question that matters for replication.

## Why test this combination?

The [masked kinase comparison](https://github.com/difflabai/alz-perturb-gan/tree/6b0d4e5/research/treatment/kinases) ranked dasatinib first for Src and recovered four reported Src hits in five choices. A simple related-protein rule found three. The uncertainty in the difference includes zero. Dasatinib showed apparent Src affinity of 2.73 nM in a lysate and half-maximal inhibition of tracer binding at 14.6 nM in live cells. A [separate experiment](https://pmc.ncbi.nlm.nih.gov/articles/PMC3335111/) reported substantial inhibition of resorption in osteoclast cultures at 2.5 nM. The systems, durations and endpoints differ. None measures the free drug concentration in human bone.

[Farr and colleagues](https://doi.org/10.1038/s41591-024-03096-2) randomized postmenopausal women to intermittent oral dasatinib plus quercetin or control in an open-label study. The combination cannot identify which drug or mechanism was responsible. In the primary 20-week comparison the medians for CTx were −4.07% with treatment and −7.66% in controls. Our available-case rank-sum P was 0.617, close to the reported 0.611. The clearest favorable overall result was earlier. The difference in median P1NP change was +16.0 points at two weeks and +16.2 at four weeks. It was −8.7 at 20 weeks. One extreme value makes the week-four mean particularly fragile. The trial was too short to determine fracture prevention. Reported problems included headache, gastrointestinal symptoms and one case of QTc prolongation. [Dasatinib safety information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=58ce42c6-10bd-4bb4-bf89-eae8ed82c339)

## What the marker added

The interaction below compares the treatment-minus-control mean change in the top third of p16 variant 5 with the same contrast in the rest. The unit is percentage points. Lower CTx favors reduced resorption. Higher P1NP or BMD favors formation or density. Intervals are pointwise. Positive error reductions favor the marker. Each participant contributes at most once to an endpoint.

| Outcome | Week | Available | Interaction and 95% interval | Error reduction vs common | vs zero treatment effect |
| --- | ---: | ---: | ---: | ---: | ---: |
| CTx | 20 | 56 | −1.1 [−25.4, +23.2] | −1.5% | −3.6% |
| CTx | 2 | 60 | −7.8 [−21.4, +5.7] | −0.03% | −3.1% |
| CTx | 4 | 59 | −20.2 [−40.7, +0.4] | +3.0% | −0.4% |
| P1NP | 2 | 59 | +29.3 [−10.2, +68.7] | +1.4% | +8.6% |
| P1NP | 4 | 59 | −65.2 [−223.3, +92.9] | −0.4% | −1.1% |
| P1NP | 20 | 56 | +24.8 [−7.3, +56.9] | +0.9% | −1.0% |
| Radius BMD | 20 | 55 | **+4.53 [+1.32, +7.75]** | **+5.3%** | **+1.9%** |
| Femoral neck BMD | 20 | 57 | −0.19 [−3.76, +3.37] | −1.2% | −3.2% |
| Lumbar spine BMD | 20 | 46 | +0.31 [−3.64, +4.26] | −2.2% | −6.8% |

The published high-p16 radius median difference reproduces at +2.71 points in 19 women (8 treated and 11 controls). The larger interaction compares two groups of women and also reflects the lower group's direction. Its unadjusted P was 0.00666 and its nine-comparison Holm P was 0.0599. Leaving out any single value retained a positive mean interaction. Neither the hip nor the spine supported a similar pattern. For the other p16 assay, variants 1 + 5, the week-four CTx interaction changed direction. The marker definition matters.

The [comparison was fixed](https://github.com/difflabai/osteoporosis-perturb-gan/commit/8a527d2a40d9aa14757bb024fc0023ac55b2a9fe) after reading the published subgroup results and before opening individual numbers. We fit a two-stratum linear model for each endpoint. Each training fold estimated the contrast within stratum and shrank it halfway to the common contrast. We predicted each omitted observation using the training stratum midpoint and recorded assignment. All rules used the same midpoint. These errors measure prediction of observed outcomes. The participant's untreated and treated outcomes are never both observed. The subgroup was discovered in this trial, so cross-validation cannot establish independent replication. There are no stable IDs for linking different visits in the workbook.

[Effects by arm and stratum](effects.csv) · [All errors, deletion checks, medians and adjusted comparisons](interaction.csv) · [Figure alignment](alignment.csv)

## Three points to clarify with the authors

We compared unordered values within treatment arm, allowing each value to match only once. A 0.005 percentage point tolerance accommodates rounding. These diagnostic checks were prompted by the data. They leave the original analysis intact.

* **Radius.** All 19 upper-third observations in Figure 5a reproduce exactly in Extended Data Figure 4a. Of 36 remaining values, one matches within tolerance. Subtracting the upper-third values from the overall distribution gives a different possible lower group. Using that remainder changes the interaction to +4.01 [1.00, 7.01] and the adjusted P to 0.092. This assumes both panels cover the same scans and endpoint. It cannot identify which set is correct.
* **Two-week CTx.** Only three of 60 match directly. Transforming each grouped percentage x to x / (1 + x / 100) reconciles all 60 with Figure 3b within 0.0001 point for both marker definitions. This is consistent with using different denominators for percentage change. The workbook alone cannot tell us which denominator was intended.
* **Two-week P1NP.** The treated variant 5 subgroups contain 29 values versus 30 in Figure 3e. Assigning the remainder to the lower group as a sensitivity does not change the decision.

[Diagnostics](diagnostics.csv) · [Exploratory scenarios](sensitivity.csv) · [Questions for the authors](clarification.md)

## Reproduce

Use the [pinned environment](../requirements.txt) and this [public supplementary workbook](https://static-content.springer.com/esm/art%3A10.1038%2Fs41591-024-03096-2/MediaObjects/41591_2024_3096_MOESM3_ESM.xlsx). The scripts check its hash and all aggregate outputs. No participant-level results are stored in this repository.

```sh
python -B -m unittest test_trial
python -B trial.py /path/to/41591_2024_3096_MOESM3_ESM.xlsx
python -B sensitivity.py /path/to/41591_2024_3096_MOESM3_ESM.xlsx
```

The last command verifies the primary analysis before running the exploratory scenarios.
