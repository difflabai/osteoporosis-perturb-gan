# Did any drug help bone cells without harming them?

**Mitoxantrone looked promising until we checked cell health.** As the bone signal fell, so did a measure of cell energy. We can’t tell if the drug helped bone cells.

![Mitoxantrone. At 0.5 µM the bone signal fell 41% and the cell energy signal fell 40%. At 2.1 µM the signals fell 69% and 71%. Both changes make the result harder to interpret.](../../../docs/screen-check.svg)

[Find a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#screenknown) · [Chart data](chart.csv) · [All results](results.csv) · [All 33 rankings](methods.csv) · [Reproduce the search](REPLAY.md)

## What did the extra data solve?

**38 of the 168 incomplete medicines** had a clear result on at least one other measure in this search. We found 38 with the exact chemical identity. All had a clear result. Including [verified salt forms](MATERIALS.md) separately raised coverage to **75**. We counted each drug once even if several experiments included it.

38 gained a result that our [earlier cell search](../cell_checks/README.md) didn’t provide. Across those two searches, coverage grew from 0 to 38 using exact matches here. A negative result counts as evidence. These are different measurements. None fills in a missing gene test or changes the [original treatment decision](../parent_levels/current.csv).

## Why set mitoxantrone aside?

**The apparent benefit tracked a warning.** The [first bone cell screen](https://pubchem.ncbi.nlm.nih.gov/bioassay/588674) recorded drops of 94% and 91% for mitoxantrone at 12.46 µM. It recorded two of the four readings we expected. We kept the original four-reading rule and left this result open. The study describes a duplicate design. We also show what changes when we accept its own activity labels.

We found a [repeat](https://pubchem.ncbi.nlm.nih.gov/bioassay/624132) and a [cell health check](https://pubchem.ncbi.nlm.nih.gov/bioassay/624134) for a salt of the same parent. At 0.5 µM both signals fell about 40%. At 2.1 µM both fell about 70%. The fitted halfway points were 0.66 µM for the bone signal and **0.54 µM for loss of the cell energy signal**. The energy reading was missing at 8 µM. We left a gap in the chart.

The drug affected a [second reporter](https://pubchem.ncbi.nlm.nih.gov/bioassay/624133) and [inhibited the light-producing enzyme](https://pubchem.ncbi.nlm.nih.gov/bioassay/588342) in a separate test. That makes it difficult to separate a useful response from interference or damage. Even the lowest level in the follow-up, 0.26 µM, exceeded our [earlier free blood estimate](../parent_levels/current.csv) of 0.16 µM. We saw no direct evidence here of stronger bone.

## Two other medicines with initial signals

* **Cladribine** gave 88% on both reported readings. We found no matched repeat or cell energy check for this experiment. The study used 12.46 µM and our earlier free blood estimate was 0.086 µM. A direct enzyme control was inactive. That control alone cannot tell us whether bone cells stayed healthy.
* **Dicloxacillin** illustrates the risk of joining by name. One sodium salt sample with water gave 92% and 90%. The other gave −8% and −4%. The first sample repeated with inactive controls, but its estimated half-response of 46.69 µM lay **above the highest tested level** of 35 µM. At 1 µM the signal went in the opposite direction. The [product data](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=24e821aa-85b8-4f5a-aa13-83ff132952ca) suggest a free peak around 0.45–0.76 µM under the assumptions in [our calculation](blood.csv). Our earlier estimate was 1.61 µM. Neither supports the high test level.

Across the wider search, niclosamide and A-443654 also gave positive readings. Both affected the control and the cell energy test. An additional salt, registered to CHEMBL596674, affected the control reporter. **We found the same file under two study IDs** ([624132](https://pubchem.ncbi.nlm.nih.gov/bioassay/624132) and [743417](https://pubchem.ncbi.nlm.nih.gov/bioassay/743417)). Counting both as separate confirmations would give false confidence.

## Did ParticleGAN pick better drugs?

**We could compare the models but couldn’t choose a winner.** The original two ParticleGAN lists had just two and one exact matches. We asked all 33 methods to choose ten from the same 53 ranked drugs. All 53 fell short. Adding salt forms raised the count to 88, with 87 short and the conflicting dicloxacillin result unresolved. Accepting the lab’s original labels produced the same counts among ranked drugs. Neither a missing repeat nor a positive in an unranked drug can turn this into a useful comparison of model performance.

A more informative next comparison needs repeated evidence of **mineral formation by healthy human bone cells** across multiple drugs at plausible exposures. Lowering a light signal alone cannot tell us if a drug prevents fractures.

## What did the models have to work with?

| Test | Ranked drugs | Met the rule | Fell short | Unknown |
|---|---:|---:|---:|---:|
| Bone cell reporter | 53 | 0 | 53 | 0 |

Each row uses its own exact matches. We kept the [original lists](../repurpose/README.md) and also asked every method to choose ten from the same set in each row. Predictions came from an earlier gene study, including ParticleGAN 0.18.1 with the Alzheimer’s v17 setup. We saved the [lists and identifiers](https://github.com/difflabai/osteoporosis-perturb-gan/commit/6680a839dab572ac56f8624457992f2024114538) before processing activities. The models never trained on these outcomes here. Earlier databases may include related tests.

[Individual medicines](medicines.csv) · [Unresolved comparisons](all_pairs.csv) · [Changes in rank](rank_pairs.csv) · [Signals and follow-ups](signals.csv) · [Recorded levels](curves.csv) · [Human levels](blood.csv)

The useful next result would be more mineral laid down by healthy human bone cells at a realistic drug level. A dimmer light alone can’t show that bone got stronger.
