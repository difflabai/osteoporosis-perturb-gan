# Did a wider search find a way to prevent fractures?

**ParticleGAN went from six to eight complete lab passes in 20.** A simpler model got nine. A vote on one pick per group cut our count to five. The only extra medicine to pass was cortisone acetate, which carries a fracture warning.

![Allowing negative weights raised bone lab passes from six to eight. Voting reduced this to five. The forest had nine in 20.](../../../docs/signed.svg)

## Which medicines came up?

**Cortisone acetate** appeared on one of the 192 lists for its group. It ranked fourth among extra compounds and 179th under the final rule in that group. This exact submission passed the later tests. The original first call was unresolved and [the revised one passed](RECHECK.md). None of the other 26 extra compounds was on our medicine lists.

A [half-response at 28.29 µM](RECHECK.md) cannot establish useful exposure or fracture prevention. We have no matching free exposure for the tested form. The [cortisone acetate label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cc158d11-f356-4696-8b73-5d2681dcbcf2) lists osteoporosis and vertebral compression fractures among its adverse reactions. We would set it aside.

Eighteen of the 20 choices changed the [bone signal](https://pubchem.ncbi.nlm.nih.gov/bioassay/624132). Of those, five failed only the [cell health test](https://pubchem.ncbi.nlm.nih.gov/bioassay/624134), three failed only the [comparison test](https://pubchem.ncbi.nlm.nih.gov/bioassay/624133) and two failed both. The remaining eight passed. None of the eight cleared the original first measurement. Four also passed the revised first check.

The best comparison predicted each test separately and ranked by the weakest. Confirming a signal with normal cell health matters more here than picking a strong first measurement. A patient benefit still requires a fracture outcome. [Our comparison in people](SECOND_GENE.md)

## How the model chose

We gave [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) **16 predictions per compound**. In [the first version](ITERATION.md), every prediction could only add to the score. A misleading signal could only be ignored. This time the model could also count it against a compound. We kept the same chemical families together and set aside one group of families at a time. Each method got five choices in each of the four groups.

**1,476 compounds in 857 families. There were 100 passes and one unclear outcome.** An inconclusive control uses up a slot. We gave no credit for missing tests. Success requires all later checks for a compound. Previously catalogued means a prior list or a link to a phase 4 record. It does not prove availability, suitability or safety. [All catalogued matches](signed/registered.csv)

| How we picked 20 | Passed | Unclear | Passing families |
| --- | ---: | ---: | ---: |
| Nonnegative weights | 6 | 0 | 5 |
| Allow negative weights | 8 | 0 | 7 |
| Fixed examples | 6 | 0 | 5 |
| Random weights | 6 | 0 | 5 |
| Small changes | 5 | 0 | 4 |
| Match training spread | 5 | 0 | 4 |
| Random forest | 9 | 0 | 7 |
| Shuffled training | 1 | 0 | 1 |

The forest here is the random forest ranking by the weakest predicted check. We used the same budget for every comparison. The difference between the new ParticleGAN rule and that forest ranged from **−6 to 2** passes in 10,000 paired resamples of chemical families (central 95%). Compared with the earlier rule, it ranged from **−2 to 4**. No comparison cleared the rule. We needed a clear advantage over all [22 comparisons](signed/tests.csv). We did not promote this rule.

## Where did the extra proposals go?

We scored 64 starting sets of weights on the training groups. We used the best 24 as examples. Each round, two independently seeded fits each proposed 24 new sets of weights per held group after 1,200 training steps. We kept the best training choices for the next round, then averaged the two winning sets of weights. The table counts a compound once if any proposal up to that round placed it among its group’s first five and no starting list did. We never credit the entire pool as a shortlist.

| Round | Extra compounds so far | Passed | Unclear | Extras kept | Passes in final 20 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 7 | 1 | 0 | 0 | 6 |
| 2 | 20 | 1 | 0 | 0 | 6 |
| 3 | 27 | 2 | 0 | 0 | 8 |
| 4 | 27 | 2 | 0 | 0 | 8 |

Over four rounds the model reached **27 extra compounds** in 768 proposals, including 3 that [positive weights could not reach](CHOICE.md). None of these previously unreachable ones passed. The final lists took all 20 choices from the original pool of 140 compounds. The final sets of weights put an average of 3.6% of their total absolute weight on negative terms. A negative weight discounts a prediction. It cannot tell us whether a drug is harmful.

With a quarter, half and all the training families, the numbers of passes were **2, 3, 8** respectively. At full size the two individual seeds found 8 and 7 passes. We completed 96 new ParticleGAN fits and reused the first rounds and fixed examples from the previous comparison. All 224 fit records here had proposals. [Training histories](signed/progress.csv) · [Choices in each group](signed/diversity.csv) · [All comparisons](signed/orders.csv.gz)

## What if we reserve one slot?

After seeing the results above, we [fixed a second rule](AGREEMENT_PLAN.md). We kept the first four in each group. We then took an extra compound if we had one, choosing the one that appeared most often. Our [choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/bd381bcbc4f9848d7b0ec14001cd5e18627550d4) preceded the new grade. We already knew the assay results. These votes reuse predictions and do not count as independent measurements.

All four substitutions failed. Three replaced passes. Even with four extra slots and no need to displace anything, these proposals would have added no passes.

| Group | Extras | Votes out of 192 | Extra substance | Its test | Previous fifth |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 9 | 8 | [81066797](https://pubchem.ncbi.nlm.nih.gov/substance/81066797) | fail | pass |
| 2 | 1 | 3 | [26664295](https://pubchem.ncbi.nlm.nih.gov/substance/26664295) | fail | pass |
| 3 | 11 | 4 | [57257391](https://pubchem.ncbi.nlm.nih.gov/substance/57257391) | fail | pass |
| 4 | 6 | 2 | [56317401](https://pubchem.ncbi.nlm.nih.gov/substance/56317401) | fail | fail |

Groups 1–4 correspond to folds 0–3 in the data. Voting on the entire list found 5 passes. Giving more points to earlier positions found 5. For the one-slot rule the paired 95% range versus the learned rule was −2 to 0 passes. The rule cleared 0 of 39 comparisons. We will not use it to advance a medicine.

[Extra tests](agreement/spending.csv) · [Every substitution](agreement/slots.csv) · [All proposal votes and outcomes](agreement/evidence.csv.gz) · [Paired checks](agreement/tests.csv)

## How to check

Both comparisons use the same previously studied compounds. The [search plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/44ebc8fc996d420329a847edaabaa9348ae91e99) came before training and the [ordered lists](https://github.com/difflabai/osteoporosis-perturb-gan/commit/bf93694db2c8552e72219a0a1dd5f0c83cef1a75) before grading. We [registered the voting idea](https://github.com/difflabai/osteoporosis-perturb-gan/commit/917a991d4ef0115dc703458c1527aeabaad09e7a) separately. This is retrospective development. The [original assays and limitations](RECHECK.md) still apply.

From this directory with the [project environment](README.md), replay the stored proposals, selections, paired comparisons and chart.

```sh
python signed_fit.py --check
python signed_eval.py --check
python agreement_fit.py --check
python agreement_eval.py --check
python signed_chart.py --check
python -m unittest test_signed test_agreement test_signed_grades
```

Add `--refit` to the first check to repeat the new training with the released package. See the [original training settings](ITERATION_PLAN.md). No fit in this comparison used a private patch.
