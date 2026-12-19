# Can we spot a misleading growth test?

**An average hid a growth warning for capivasertib.** The lab reported 84% of its control signal across its panel at the higher amount. The cell line we used gave 62%. We’d keep the warning. Six of 26 planned bone experiments have readings at both amounts in these labs. [Check the two amounts](https://difflabai.github.io/copd-perturb-gan/growth-check/#find?disease=osteo&drug=CHEMBL2325741)

**ParticleGAN 0.19.0** completed all 60 growth searches with the new settings. We kept 134 of 142 Sanger training measurements on separate cell lines and plates. The full curve caught seven warnings in ten on the Sanger 2 panel. Both ParticleGAN runs caught six. [Compare all three panels](https://difflabai.github.io/copd-perturb-gan/growth-check/#compare) · [How we separated the samples](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/growth_transfer/COMPARABLE.md)

## Earlier results with the original settings

**Use the full set of growth readings when choosing what to recheck.** In tests on medicines left out of training, we caught more warnings by looking across drug levels. A simple model matched ParticleGAN on this task. We found no reason to use a prediction to fill a missing test.

Sanger also saw a sharp drop in growth near the higher level for bortezomib. Ruxolitinib had readings near both planned levels without this warning.

## What did the models catch?

We asked each method to choose ten different medicines and one concentration per medicine. A warning means the second lab measured **less than 80% of its control signal** where the first study measured at least 80%. Lower growth or metabolic activity can make a gene change hard to interpret. A warning counts as a problem found. It says nothing about benefit to a patient.

![In ten checks within the estimated blood range, one reading found 2 and 1 warnings in the two tests. The growth curve and ParticleGAN each found 6 and 2. A combination without generated data found 7 and 2.](../../../docs/warnings.svg)

We added the blood restriction after the main analysis. Both measured concentrations had to be at or below the lower estimate of the free peak in blood. We excluded missing estimates and bounds based on total drug alone. We applied the same rule to every method and selected the first ten remaining medicines. A peak may last minutes while a cell test lasts days. We don’t know the concentration in the affected tissue.

* **NCI and CTRP** had 381 comparisons for 76 medicines in this range. Twenty warnings affected 11 medicines. The best count in the chart was seven.
* **Sanger** had 68 comparisons for 26 medicines. Only two medicines had warnings, bortezomib and docetaxel. Two docetaxel identifiers account for two of the three readings. Several methods found both medicines. That is too little information to pick a winner.
* Using the lowest of the available blood estimates left 372 and 63 comparisons, respectively. The chart counts stayed the same. Requiring the measured levels to agree within a factor of 1.1 left 119 and 25. In the first group the curve and ParticleGAN each found five warnings compared with two using the median. In the second there were **no warnings to find**.

[All choices](rankings.csv.gz) · [All measurements](observations.csv) · [Blood estimates](blood.csv) · [Closer matches](nearby.csv)

## Which tests would change here?

Among 26 plans, the main comparison found one warning, one pair without a warning, three partial checks and 21 without a match. **Keep bortezomib on hold.** In 958 cancer cell lines, the median signal was 95% of control near the lower planned level and 45% near the higher one. At the latter level, THP1, the line used in the gene screen, was at 20% on just one plate. This supports the [earlier growth warning](../growth_panels/README.md).

For **ruxolitinib**, growth data covered both levels without a warning. Palbociclib has a possible extra pair. We still need the gene readings. These cancer cell lines cannot establish that bone formation continues or that fractures are prevented.

These are exploratory comparisons. We kept all [previous plans](followups.csv), including those already on hold. The main check requires two different measured levels in one Sanger experiment, each within a factor of two of its planned level. In the lung and bone searches we also require the corresponding cell line. Any nearby warning takes precedence. The older untreated comparisons stay separate. We looked for [additional pairs](additional_checks.csv) using the [same selection rule](../growth_panels/REPLAY.md) and rejected conflicts across available blood estimates and nearby growth experiments. We did not change the original screen.

[Every matched level and plate count](linked_levels.csv) · [Individual A549 and THP1 plates](sanger_lines.csv.gz) · [Model inputs and other controls](other_controls.csv)

## What was locked before scoring?

We held back every listed drug and its chemical relatives. We trained on 991 measurements for 155 other compounds, grouped into 152 chemical families. We had already seen summary results from NCI and CTRP. We registered the [two sets of 44 lists](https://github.com/difflabai/osteoporosis-perturb-gan/tree/ebed565355a8a0741bfa1f8bc5850dfce639622c/research/treatment/growth_transfer) before scoring them or calculating Sanger outcomes for this roster. Sanger is a separate lab. Of its 34 test medicines, 33 also appear in the earlier comparison. The same shared test appears in all three projects and counts once.

Here is the full test **before** restricting concentrations. “Error” measures how close the predicted chances were to the results, giving each medicine equal weight. Smaller is better. We show the Brier score rounded to three decimals.

| Method | NCI + CTRP warnings in 10 | Error | Sanger warnings in 10 | Error |
| --- | ---: | ---: | ---: | ---: |
| Original median only | 4 | .113 | 3 | .095 |
| Distribution at one level, with concentration and study | 9 | .074 | 7 | .057 |
| Add the full growth curve | 9 | .071 | 7 | .055 |
| CellGemma with measured profiles | 10 | .077 | 7 | .062 |
| CellGemma with generated profiles | 10 | .078 | 7 | .065 |
| Equal average of the models | 10 | .074 | 8 | .063 |
| Combination without generated profiles | 10 | .066 | 5 | .069 |
| ParticleGAN, completed original run | 10 | .095 | 8 | .077 |

**The single median leaves out most of the useful information.** Many of the gains already appear when we use the distribution across individual lines together with concentration and study. For the curve compared with the median alone, the error difference was −.042 (95% interval −.063 to −.021) in the first test and −.040 (−.063 to −.017) at Sanger. Within the blood range the first interval includes zero. We resampled whole chemical families. These intervals describe one pair at a time and do not adjust for comparing many methods.

**ParticleGAN 0.18.1 did not meet the rule for adoption.** The completed run assigned 71% of its weight to a constant. It ranked problems well at higher concentrations, but only two of its original ten Sanger choices were within the estimated blood range. Its probability errors exceeded those of the combination without generated profiles. The other original run [stopped at update 14](NUMERICS.md). Reordering the inputs let it finish and find seven Sanger warnings. We kept that retry separate.

[Every score](scores.csv) · [Family intervals](paired.csv) · [Learning curves](learning.csv) · [Alternative signals](alternative_signals.csv) · [Plan](PLAN.md) · [Models](MODELS.md) · [Replay](REPLAY.md)
