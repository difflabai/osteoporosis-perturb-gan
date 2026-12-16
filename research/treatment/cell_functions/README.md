# Did the extra growth data change the case for bortezomib?

**A second look at bortezomib reinforces the reason to set it aside.** One gene reading looked promising for bone loss. In another test at two levels around it, the cells gave only 66% of the usual signal. Other growth tests had already raised concerns.

![30 samples found by ID in the smaller archive and 17 more in the original data. Of 47 medicines, 13 raised a growth warning and 7 were unclear.](../../../docs/growth-records.svg)

[Look up the recovered medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#rawextra) · [Growth warnings](https://difflabai.github.io/osteoporosis-perturb-gan/#rawflag) · [All measurements](series.csv.gz) · [Reproduce the check](REPLAY.md)

## What changed?

The [original experiment](https://pubchem.ncbi.nlm.nih.gov/bioassay/651696) recorded 461 samples. Only 272 were represented in the [smaller archive](https://www.ebi.ac.uk/chembl/explore/assay/CHEMBL2114777). We matched the exact chemical structures and read every original series. **17 of our 47 medicines were missing by sample ID.** Of those, 11 gave enough information to compare and 6 raised a warning.

Every submitted label said “inactive”. The underlying readings told us more. Each growth warning here means that human mesenchymal cells produced less than 80% of the solvent control signal at **two consecutive concentrations**. The test measured cell energy after 48 hours. It can flag slower growth, fewer cells or changes in metabolism. A drug’s effect on this signal may have little to do with the disease.

| Which medicines could we check? | Number |
| --- | ---: |
| Exact matches with a result on this rule | 40 |
| Of those, still missing gene or blood data | 22 |
| Of those, no clear answer in either earlier cell search | 19 |
| Readings near both 1 and 10 µM, regardless of gene data | 7 |

The last row is small because the concentrations in the original experiment rarely lined up with the gene tests. A missing growth reading is still missing. We could compare the two experiments 113 times for 36 medicines at levels within a factor of 1.25. They gave different answers 14 times. [Compare both readings](growth.csv).

## Would it change the next experiment?

Bortezomib had one gene reading at 0.00977 µM. Its original growth panel looked reassuring near that level. In this experiment the signal fell to 65.6% at 0.00703 µM and 66.0% at 0.021 µM. Both levels lie below the earlier 0.0547 µM estimate. The comparison uses the full series, as neither concentration is within 1.25-fold of the gene reading. The [earlier growth checks](../growth_panels/warnings.csv) and [human comparison](../clinical_overlap/README.md) already argued against pursuing it. These are not human fracture data.

[One calcification experiment](https://pubmed.ncbi.nlm.nih.gov/19339083/) marked raloxifene and ipriflavone active without comparable magnitudes. In [human bone-forming cells](https://pubmed.ncbi.nlm.nih.gov/17088489/), concentrations associated with 20% less DNA synthesis for four antibiotics were above the blood estimates. The larger Saos-2 panel used bone cancer cells. The three raloxifene entries in people refer to a single source and add no independent patient group.

**Quizartinib needs a recheck.** One value was 77% at 0.00232 µM. The neighboring readings were 96% and 111%. Our earlier growth panel was at 136% near the dip. The blood estimate also needs care. The parent drug is [at least 99% bound in plasma](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=29cdbcfe-497d-4e78-bb7b-2d4acafe8e86). An estimate assuming exactly 99% binding can overstate the amount available. We would not let that isolated dip decide the gene comparison.

## Did any ranking avoid these problems?

CellGemma’s drug list had one growth warning in ten. ParticleGAN’s two lists had four and five, with one unknown in the second list. Generated inputs changed one of 20 choices and avoided one warning in the first list.

| Ten choices per method | Warning | No such warning | Unknown |
| --- | ---: | ---: | ---: |
| CellGemma drug | 1 | 9 | 0 |
| ParticleGAN | 4 | 6 | 0 |
| ParticleGAN repeat | 5 | 4 | 1 |
| Measured substitute | 5 | 5 | 0 |
| Measured substitute repeat | 5 | 4 | 1 |

All 33 methods had the same 36 medicines to choose from. 11 had a warning among 32 with usable results. Even if every unknown went either way, **248 of 528 pairs of lists** differed in the number of growth warnings. That is a comparison on this lab signal only. It cannot tell us which model would find a working treatment. [Compare the full rankings](methods.csv) · [Every pair of lists](paired.csv.gz).

[Other functional measurements](comparisons.csv) · [Earlier cell tests](../original_screens/README.md) · [Study plan](PLAN.md) · [How we interpreted the measurements](CROSSCHECK.md)
