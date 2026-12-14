# Can the osteoclast model predict actual bone erosion?

**Stop using the learned maturation direction to rank inhibition of mature-cell function.** We linked the original eight donors to their measured bone erosion. After calibration on training donors, ParticleGAN’s direction raised held-out squared error by 25% compared with using the training mean. This is one small test, with healthy donors. It changes which measurements we would trust to select the next compound.

**The functional evidence favors an FFAR4 comparison over systemic octreotide.** TUG-891 decreased erosion in all five pairs. Its concentration is unresolved. Octreotide decreased erosion in all six pairs, but a separate randomized human study found an acute rise in bone turnover markers. [Request to clarify the exposure](clarification.md) · [Source study](https://doi.org/10.1038/s41413-023-00312-6) · [Locked forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/f8ba48e)

**A later [four-probe comparison](model/README.md) changes what to replicate.** At 10 µM TUG-891 ranked first on ParticleGAN plus CellGemma and showed the least erosion. The separate 72-hour osteoclast viability signal fell to 42.7% of vehicle. Include 4-CMTB as a functional comparator. Do not advance either compound on these measurements. [Draft for the later study team](model/query.md)

[The two-receptor comparison](ligands/README.md) found no confirmed selective replacement in 72 later candidates. Use TUG-1197 as a second FFAR4 probe and TUG-905 to check the competing FFAR1 explanation. Neither has a measured erosion result here.

## A functional endpoint on the same donors

The released RNA count table matches the [GEO series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246769) across 28,035 rows and 37 columns. We replayed six [ParticleGAN 0.18.0 Unified v17 models](../current_v17/README.md) and matched the eight day-nine sample labels to the [activity file](https://osf.io/download/xcz7v/) using the [original study code](https://github.com/drarauch/BulkOsteoclasts/blob/main/Figure7.R). The donors were healthy women aged 18–49. Their cells eroded 2.23% to 10.57% of the slice surface. A donor with unexpectedly high activity relative to TRAcP was excluded in one published analysis. We retained all eight and repeated the supervised comparison with each one removed in turn.

| Input to ridge regression | Held RMSE, percentage points | Mean absolute error | Squared error vs training mean |
| --- | ---: | ---: | ---: |
| Training mean alone | 2.70 | 2.42 | Reference |
| Day-nine TRAcP measurement | 2.86 | 2.32 | +12% |
| Unified v17 maturation | 3.02 | 2.85 | +25% |
| 256 variable genes | 3.02 | 2.49 | +25% |
| All 19,482 coding genes | 3.08 | 2.67 | +30% |
| Empirical maturation direction | 3.52 | 2.03 | +70% |
| Average of CTSK and ACP5 | 3.56 | 2.54 | +73% |

Under the [prespecified splits](PROTOCOL.md), training used five or six functional labels. Every held label had zero weight in its own prediction. We stored the hashes of both the rankings and prediction operators before loading erosion measurements. Supervised weights depend on the predictors and the fixed penalty, so multiplying each operator by a new set of labels exactly refits that regression. No input improved squared error in the full sample. The empirical projection had lower absolute error, but failed the primary criterion. The v17 loss persisted in all eight omissions, even with the best omission giving 6% higher error than the mean. With two training labels, extreme extrapolation from similar marker values was unstable. Only two held donors were available at six training labels. [Every method](prediction.csv) · [40,320 permutations and omissions](estimate.py) · [Learning curves](curves.csv)

Before calibration, v17 ordered 2/7 pairs correctly within held groups, versus 5/7 for empirical maturation. Each donor can occur in multiple pairs. The pooled v17 rank correlation was +0.36. Group-specific normalization can move ranks across folds. A molecular axis for acquiring osteoclast identity does not automatically indicate how much bone a mature cell will remove. [Rank tests](uncalibrated.csv)

## Would training directly on erosion rescue the drug search?

We projected [the same 14 CellGemma responses](../bisphosphonate/README.md) against the direction for less erosion estimated in each training group. This uses previously known class labels for a retrospective check.

| Five slots | Compounds in order | Bisphosphonates |
| --- | --- | ---: |
| Supervised erosion | Cromolyn, risedronate, pravastatin, lodoxamide, alendronate | 2/5 |
| Unified v17 | Ibandronate, metformin, saracatinib, acetaminophen, risedronate | 2/5 |
| Empirical maturation | EXP3174, losartan, risedronate, saracatinib, zoledronate | 2/5 |

The functional ranking retrieved one to three across folds. Cromolyn moved from last on v17 to first on the functional ranking. The underlying regression failed on people’s samples. None of these positions supplies a measured drug effect. A separate [GPR35 analysis](../gpr35/README.md) addresses the receptor evidence for cromolyn and lodoxamide. [Ranks on 17,517 shared genes](transfer.csv)

## Separate treated human cultures

These [published experiments](https://pmc.ncbi.nlm.nih.gov/articles/PMC10806178/) are distinct from the eight-donor prediction test. Use one paired value per donor in each comparison. Fractional reductions are means of within-pair fractions. The point difference is the mean of paired differences in percent eroded area. Intervals are unadjusted paired percentile intervals.

| Treatment | Less erosion | Reduction, percentage points [95% interval] | Mean fractional reduction | Exact P / Holm P |
| --- | ---: | ---: | ---: | ---: |
| TUG-891 | 5/5 | 1.79 [1.03, 2.85] | 39.2% | 0.0625 / 0.125 |
| Octreotide | 6/6 | 2.09 [1.00, 3.32] | 46.3% | 0.0313 / 0.125 |
| Somatostatin-14 | 6/6 | 1.91 [0.92, 3.07] | 42.2% | 0.0313 / 0.125 |
| C5a agonist | 4/6 | 0.43 [−1.24, 1.91] | 1.9% | 0.6563 / 0.6563 |

A two-sided sign-flip test with six nonzero pairs has minimum P of 0.03125. With this family of four and five or six pairs per comparison, Holm cannot reach 0.05, even for perfect directional consistency. The source’s paired t-tests and the bootstrap intervals rely on different assumptions. [Full data analysis](interventions.csv)

**TUG-891.** Four of five pairs exceeded a 30% reduction. In the separate differentiation study, cell number fell 17.4% in the four donors. Vehicle measurements for number and nuclei match the SSTR2 differentiation file in all four positions. These are potentially shared controls. We cannot normalize mature erosion by viability from another experiment. A [later study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12023344/) also reports reduced erosion with TUG-891 and antagonist sensitivity. It uses the same RNA series and a separate functional figure without public donor linkage, so we do not claim an independent replication. [Overlap counts](overlap.csv)

The [source column](https://osf.io/download/8r3vf/) and plotting code label the erosion condition 1 nM, the caption says 10 nM and the methods say 10 µM. This alters the interpretation. In a [human receptor calcium comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC3807074/), the reported pEC50 values correspond to about 96 nM at FFAR4 and 5,012 nM at FFAR1. Only the largest of the three labels exceeds both point estimates. Activity in these cell systems can differ. Verify the actual exposure before relying on selectivity.

**Octreotide.** All six differences exceeded 30% at nominal 10 nM. Combining octreotide with the antagonist attenuated the reduction by 1.47 percentage points. In another six paired comparisons, the mean fractional reduction with somatostatin fell from 36.2% to 27.5% with less SSTR2 RNA. Receptor dependence is plausible and incomplete.

The [US label](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/019667s078lbl.pdf) gives a healthy-volunteer peak of 5.2 ng/mL after the studied 100 µg subcutaneous dose, a free-peptide molecular mass of 1,019.3 and approximately 65% plasma binding. This converts to 5.1 nM total or about 1.8 nM unbound at that peak. It cannot establish sustained bone exposure. The label also describes biliary and glucose risks. In a [15-person randomized crossover](https://academic.oup.com/jcem/article-abstract/88/10/4867/2845811), intravenous octreotide alone acutely increased measured bone turnover markers and blocked the usual decrease with oral glucose. That is a different route and endpoint. It weakens the case for direct systemic repurposing and says little about long-term fractures.

## Which targets are represented?

Across [two bone-cell series](expression.csv) FFAR4, SSTR2 and EPHX2 RNA were detected in all eight day-nine samples and all eight osteoclast-like samples. FFAR1 was detected in three and one, respectively. FFAR4 rose and FFAR1 fell in all five donors with paired day-zero samples. The original top-1,000 source prompts omitted both receptors. RNA presence alone cannot establish cell-surface protein or engagement. [Paired changes](paired_expression.csv) · [Prompt coverage](coverage.csv)

## Replay

Use the [pinned research environment](../requirements.txt), the GEO files in the [current model instructions](../current_v17/README.md) and the [third osteoclast series](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE341844). Keep the [OSF files](sources.csv) in their own directory. Commands below verify the frozen outputs.

```sh
cd research/treatment/ffar4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B freeze.py "$OSF" "$BONE" --download
python -B estimate.py "$OSF" "$BONE"
python -B measured.py "$OSF"
python -B receptors_check.py "$THIRD" "$BONE"
python -B -m unittest test_function
```
