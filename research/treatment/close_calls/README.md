# Can we trust the biggest differences in the osteoporosis search?

**We can compare some drugs across labs.** Keeping the quarter of pairs with the biggest differences raised agreement from 59% to 74%. None of those 1,188 pairs also met both our blood and growth checks.

![At the high level the clearest quarter improved agreement from 59 to 74% across labs, from 77 to 88% on hidden tests and from 67 to 90% on separate repeats.](../../../docs/close-calls.svg)

We can use these large differences to plan lab comparisons at this level. They don’t show which medicine prevents fractures. We still need direct comparisons at lower levels with healthy cell growth.

[See the 1,188 comparisons](examples.csv) · [All methods](comparison.csv) · [What we set in advance](PLAN.md) · [Reproduce](REPLAY.md)

## What did we compare?

Which of two drugs moved gene activity further in the direction we wanted? We took separate readings at the same high concentration, 10 µM, after 24 hours. We kept the quarter with the biggest gaps and checked whether the order held up. A drug could score higher than its partner while both missed the gene target.

| Check | Pairs kept | Drugs kept | All pairs | Quarter kept | 95% range |
|---|---:|---:|---:|---:|---:|
| Hidden test | 196 of 782 | 106 | 76.6% | 88.0% | 75–95% |
| Separate repeats | 2,100 of 8,398 | 137 | 66.5% | 89.8% | 83–95% |
| Second lab | 1,188 of 4,750 | 103 | 58.9% | 74.1% | 61–86% |
| Other families | 33 of 130 | 33 | 79.2% | 91.7% | 68–100% |

* **Hidden test.** We knew the two drugs had also been measured together. We hid that result until after making our predictions.
* **Separate repeats.** No shared plate. Each drug had another measurement on a different plate. Four different plates per pair.
* **Another lab.** We compared with the [Ginkgo VCPI study](../borrow_cells/REPLAY.md) at the same time and concentration. All three checks used the same type of leukemia cell. Each drug gets equal weight. Chance averages 50%.
* **Other families.** We repeated the hidden test on a separate group of medicines with a [history of approval](../borrow_cells/HISTORY.md). Some may no longer be available.

The two labs measured 103 medicines in the same type of leukemia cell at a high drug level. Only eight of the 1,188 pairs fit both blood estimates. None of those eight had adequate growth recorded for both medicines. Counting each pair once, 888 of 1,188 matched. Some drugs have many more partners than others. We give every drug equal weight in the table. The ranges describe the clearest quarter when we vary the mix of chemical families.

Among the 1,188 pairs, 733 had a growth warning for at least one drug. A further 434 lacked a growth result for at least one drug without a known warning. Only 21 had adequate nearby growth for both. Of 788 with two more first-lab readings, 577 agreed with the first order both on those repeats and in the other lab. The 95% family range for the improvement across labs was 6 to 23 percentage points. The extra set of 33 drugs with approval histories looked encouraging, but had only nine hidden plates.

## Did the models help?

In the second lab, ParticleGAN got 68% and 70% right on the pairs it chose. A simple comparison of the measured scores did better. On the same pairs chosen by that simpler rule, both ParticleGAN runs also reached 74%.

| Method | Hidden test | Separate repeats | Second lab |
|---|---:|---:|---:|
| Separate readings | 88.0% | 89.8% | 74.1% |
| Drug-free adjustment | 88.3% | 88.9% | 73.4% |
| Other cell scores | 59.1% | 58.4% | 53.1% |
| CellGemma | 59.3% | 54.2% | 46.7% |
| Regression | 87.3% | 89.1% | 74.0% |
| ParticleGAN 1 | 80.2% | 79.8% | 68.3% |
| ParticleGAN 2 | 83.2% | 87.4% | 69.7% |

Each method chose its own quarter. On [the same pairs](same_pairs.csv) we can isolate the effect of changing the predicted order. No model consistently beat the simple alternatives by our required margin. None used the second lab’s gene measurements for these predictions.

## What happens at more realistic levels?

We applied the rule again within each group. Blood requires a lab level within the earlier free blood estimate for both drugs. Growth also requires at least 80% growth in nearby tests for both. Each drug pair can occur at several levels.

| Group | Check | Comparisons kept | Drugs | Correct |
|---|---|---:|---:|---:|
| Lower | Hidden test | 892 of 3,568 | 92 | 69.8% |
| Lower | Separate repeats | 99 of 393 | 22 | 94.9% |
| Blood | Hidden test | 120 of 479 | 55 | 68.7% |
| Blood | Separate repeats | 41 of 163 | 24 | 67.2% |
| Blood and growth | Hidden test | 37 of 148 | 24 | 75.0% |
| Blood and growth | Separate repeats | 14 of 55 | 14 | 75.0% |

The 95% figure at lower levels comes from only 22 drugs. The two 75% results come from fewer than 30 drugs each. Neither supports extending the shortcut to likely treatment levels.

[All growth checks](growth.csv) · [Missing repeats](eligibility.csv) · [Uncertainty by family and plate](ranges.csv) · [Before filtering](../plate_references/README.md)
