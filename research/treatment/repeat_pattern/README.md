# Can a model tell us which osteoporosis results will repeat?

**Keep checking the first positives.** The full pattern missed one of five repeats among ten picks in our first comparison. The apparent improvement in average error was uncertain and disappeared at lower levels within the blood estimate. Neither ParticleGAN run beat ranking by the first reading when we varied the order of the lab plates.

![Ten picks kept 99.8% of repeated signals by first reading, 76.3% by full pattern and 89.9% and 96.6% by ParticleGAN.](../../../docs/repeat-pattern.svg)

[Look up a drug](https://difflabai.github.io/osteoporosis-perturb-gan/#repeat-pattern) · [First and second readings](held.csv.gz) · [Every retest budget](orders.csv) · [Reproduce](REPLAY.md)

## What do the lab measurements tell us?

We hid the second reading for 126 drugs in leukemia cells at 10 µM, a common lab concentration. A positive means the gene changes went far enough against the disease pattern. A repeat requires two positives on separate plates at the same level. We chose which plates came first using their IDs, before comparing predictions.

* Of 9 first positives, **5 repeated**. Adapalene, colchicine, midostaurin, sunitinib and tirbanibulin repeated at 10 µM. All five had growth warnings. None was covered by the earlier blood estimate.
* In the ten strongest first readings we caught 5 of 5. The full pattern caught 4 of 5 and each ParticleGAN run caught 5 of 5. At the highest tested level with a repeat inside the blood estimate, no first reading was positive in this fixed order among the 90 eligible drugs.
* Pralatrexate repeated at both selected levels within the blood estimate. At the higher level, the nearby growth reading was only 21% of normal. These results cannot show whether a drug prevents fractures.

The blood check uses the [earlier lower estimate](../equal_repeats/README.md) of the peak amount of unbound drug. It cannot establish exposure in the relevant tissue. For the cell label check we used all eligible plates, including drugs outside the prediction comparison. Of 208 medicines with a level in range, 174 had both selected levels. Only 92 had two plates at both. None of the 432 levels with just one usable plate cleared the cutoff. Pralatrexate was the only medicine with two positive plates at both selected levels (1.11 and 3.33 µM). A lower pair at 0.37 and 1.11 µM shares a single growth reading. The intervening level of 0.77 µM had zero of two positive plates. [See the conflicting bone evidence](../plate_order/README.md).

## What if a different plate comes first?

9 of 126 drugs had at least one qualifying pair somewhere at 10 µM. The pair we actually see matters. In 5,000 replays, we saw **5.15 repeat signals per round on average**. We varied the order of the same plates for all methods and counted how many of these repeat signals each list of ten kept, across all rounds. This is the percentage in the chart. The denominator is the number of repeats across rounds. It is usually much smaller than the number of selections. Restricting retests to the stronger half of all first positives kept only 72.4% by first reading. [See rules added after the first comparison](FOLLOWUP.md).

## Predicting a number and choosing ten drugs are different jobs

The full pattern cut average squared error by 11.41% at 10 µM. The 95% interval for the reduction in error units × 1,000 ran from −0.005 to 0.457 (family sign test p = 0.0597). This missed our planned confidence requirement. Error rose 0.84% at levels within the blood estimate. The tendency at 10 µM held when omitting any single plate, but it is too uncertain to change how we choose retests.

The first two columns show mean squared error multiplied by 1,000 for readability. Lower is better. The two right columns show repeats found by a list of ten at 10 µM. Higher is better.

| How we chose | Error at 10 µM | Error in range | Of 5 repeats | Share kept across orders |
|---|---:|---:|---:|---:|
| First score | 2.356 | 2.175 | 5 | 99.8% |
| First score and level | 1.913 | 1.413 | 5 | 99.7% |
| Reference with measured inputs | 1.968 | 1.429 | 5 | 99.7% |
| Reference | 2.002 | 1.442 | 3 | 69.8% |
| Full pattern | 1.773 | 1.454 | 4 | 76.3% |
| Full pattern with measured inputs | 1.776 | 1.451 | 4 | 76.0% |
| Swap the pattern | 2.748 | 1.645 | 1 | 17.5% |
| Regression on 16 forecasts | 2.072 | 1.376 | 4 | 84.1% |
| ParticleGAN · run 1 | 2.345 | 1.415 | 5 | 89.9% |
| ParticleGAN · run 2 | 2.336 | 1.420 | 5 | 96.6% |

* [Plan](PLAN.md) and [frozen forecasts](lock.json). We used 122 drug families, 552 ordered pairs at 10 µM and, separately, 323 drug levels within the blood estimate. We held out the drug families **and** the lab plates for each new forecast. That leaves fewer drugs than in our [earlier study](../repeat_value/README.md). Drug family intervals cannot capture all shared plate or archive effects. These are existing data, with no new donors or independent clinical tests.
* The reference uses concentration, first measured score, that score adjusted for solvent where possible, and a score based on the ParticleGAN disease pattern. The full model adds information from the pattern across 978 genes. The measured variants omit the generated disease score. Swapping patterns between drugs keeps the original summary scores. It was possible for over 99% by weight at 10 µM.
* ParticleGAN 0.18.1 used the same ALZ formulation to propose combinations of 16 predictions. Neither run improved on the reference in the main error test. With 25%, 50%, 75% and 100% of development families, full-pattern errors at 10 µM were 1.922, 1.916, 1.805, 1.773. [Training choices](settings.csv) · [Error comparisons](contrasts.csv) · [Leave out a plate](omit.csv) · [Check specific cell labels](specific.csv).

No missing result has been replaced with a forecast. Our original treatment decisions stand.
