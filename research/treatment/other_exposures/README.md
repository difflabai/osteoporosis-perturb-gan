# Did going beyond the product lists help with osteoporosis?

**We’d set linifanib and rabusertib aside.** None of six plates met the gene target for linifanib. One of five did for rabusertib. [Check the separate plates](../wider_plates/README.md)

## What the original combined readings showed

The earlier combined measurements agreed with two gene comparisons. We could now test how often the change repeated.

We screened 930 additional compounds outside the two product lists. **5** could pass both checks at some assumed blood level. None had consistent repeats at both levels. Some may be sold elsewhere or under another name. Our screen cannot establish availability.

| Compound | What limits the result? |
|---|---|
| Linifanib | The higher lab reading needs at least 0.0391 µM free. The highest day 15 group mean in [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC3362725/) gives about 0.0111 µM if [99% is bound](https://aacrjournals.org/mct/article/5/4/995/285564/Preclinical-activity-of-ABT-869-a-multitargeted). The lower lab reading alone cannot answer the question. |
| Rabusertib | The pair needs 3.33 µM free. That would require at least 43% of the [day 16 group peak](https://pmc.ncbi.nlm.nih.gov/articles/PMC5312529/) to be unbound. The study’s 24-hour average total concentration was about 2.26 µM. A peak cannot show that exposure lasts. |
| Vistusertib | About 0.18 µM free at the [reported steady state group peak](https://pmc.ncbi.nlm.nih.gov/articles/PMC4512239/) versus 1.11 µM needed. Both lab levels relied on one growth result. |
| Pictilisib | Only one of two gene profiles passed at each level. At the [highest day 15 group peak](https://pmc.ncbi.nlm.nih.gov/articles/PMC4287394/), at least 5.9% would have to be free. [Below 7%](https://pubmed.ncbi.nlm.nih.gov/21838594/) does not settle that. |
| BRD-A49765801 | The [lab compound](https://pubchem.ncbi.nlm.nih.gov/compound/5702172) and [flurandrenolide](https://pubchem.ncbi.nlm.nih.gov/compound/Flurandrenolide) differ in their full chemical identifiers. We did not transfer blood levels between them. |

The linifanib estimate combines the 0.418 µg/mL total peak from five people with a separate binding measurement. To reach the higher reading, at least 3.51% would have to be free, compared with 1% in that test. The figures for rabusertib use group geometric means. They cannot bound any individual’s exposure. We have no evidence here that either compound preserves bone strength or prevents fractures.

[All 9 possible ranges](review.csv) · [Human studies and chemical identity](sources.csv) · [Main report](../../../README.md)

## How we checked

We revisited all structures marked `other` or `history` in the [expanded search](../extended/REPLAY.md). We knew the measured results before this review. At every possible free blood peak, select the highest measured concentration at or below it and the next highest at most half as large. The next measured concentration ends the range. A higher peak can change the selected pair. We retained every range in which both gene averages exceeded the original cutoff and both growth checks cleared 80% of untreated growth. No drugs were added to the main list.

We replayed the [earlier checks](../extended/FOLLOWUP.md) on each selected pair. We counted individual profiles above the cutoff, distinct growth measurements and agreement with the ParticleGAN 0.18.1 pattern. The second check needs agreement above 0.05 at both levels with a separate pattern from cells that break down bone. Repeats are separate archived profiles, not additional people.

The exposure calculation is illustrative. We divided each necessary level by the study’s total peak to find the fraction that would have to be free. We converted ng/mL to µM using parent masses calculated from the matching [Open Targets](https://platform.opentargets.org/) structures with RDKit 2025.09.6. Values above 1 are impossible fractions. An upper bound on a fraction can rule out a pair in that scenario but cannot establish it. A group summary cannot rule out other exposures or show a concentration in tissue. We did not equate peaks in blood with 24 hours in cells. Blank entries are unknown or inapplicable.

Run in this directory with Python 3.11 or newer. The source rows are transcribed from the linked reports. The program verifies the inputs, matches complete chemical identifiers, rebuilds all qualifying ranges and compares them to the [saved ranges](../extended/windows.csv).

```sh
python3 -B windows.py --check
python3 -B -m unittest test_windows
```
