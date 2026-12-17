# Does the body turn these drugs into something useful?

**Three products had enough measurements to compare. None passed both gene tests.** We found two readings for erythromycin after people took erythromycin ethylsuccinate. At each level, both plates missed the gene target. The cells were a model of cells involved in bone loss.

![None of four erythromycin plates cleared the gene target.](../../../docs/drug-forms.svg)

[Check each medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#formmatch) · [See the lab readings](levels.csv) · [Trace the blood studies](sources.csv)

## What did we learn about each medicine?

* **Erythromycin ethylsuccinate.** We matched [erythromycin in serum](https://pubmed.ncbi.nlm.nih.gov/6334070/) to lab tests of the same chemical. At both eligible levels all the plates missed the gene target. This was an older high-exposure group. We applied [a binding estimate measured at a different concentration](https://pubmed.ncbi.nlm.nih.gov/7429002/). Even changing the assumed blood level across every possible pair could not produce two hits.
* **Famciclovir.** Five rankings including CellGemma chose famciclovir. People had little or none of it left in their blood. They did have penciclovir. That product missed our gene target in each of four study groups. The four averages come from [one table summarizing 17 studies](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=eeeee9c4-8566-4100-8ca4-3df936a3365d). We have no repeat evidence for both selected levels together. Penciclovir also changes again inside cells.
* **Mycophenolate mofetil.** [The oral study](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b414303f-e6f3-4e22-a537-96be352b59a4) quantified mycophenolic acid in 129 volunteers. With about 3% estimated free, two levels fit in both the published profiles and the original lab readings. Both comparisons missed. The [original compound](https://pubmed.ncbi.nlm.nih.gov/8728345/) was below the limit of quantification after oral treatment. Infusion gives a different exposure.

## Two earlier misses need a qualification

Two earlier misses need a blood check. If we set those aside, 158 fell short, 170 still need data and one had mixed results. We would verify the original estimates for **famciclovir and mycophenolate mofetil** before counting them as final. Lower estimates for [albendazole](../active_parent/studies.csv) and [flutamide](https://dailymed.nlm.nih.gov/dailymed/downloadpdffile.cfm?setId=328910be-4d0e-4d7b-a062-e3ce0cf793b9#page=1) leave two more comparisons open. The original measurements and their assumptions remain visible.

Three quinapril reports show how much study choice matters. [The lower estimates](https://pdf.hres.ca/dpd_pm/00022810.PDF#page=5) put two lab readings out of reach. The two product means in [a second study](https://pdf.hres.ca/dpd_pm/00039946.PDF#page=25) straddle the boundary. [The higher estimates](https://pdf.hres.ca/dpd_pm/00061978.PDF#page=33) allow a comparison, and it still fell short.

**Effect on the rankings.** Five of the 33 lists included famciclovir and one included mycophenolate mofetil. Setting aside these two earlier results reopens 172 individual drug questions across 167 of the 528 comparisons between lists. Each of those comparisons already had at least one open question. The same nine comparisons have no unresolved differences. Neither full ParticleGAN list included one of the three original medicines with a matched product.

## How much did this add?

| What we can compare | All 329 medicines | 168 missing lab data |
|---|---:|---:|
| Matched a product in the right cells | 3 | 1 |
| Two levels fit both sets of measurements | 3 | 1 |
| At least two plates at each level too | 1 | 1 |
| Cleared both gene checks | 0 | 0 |

We found conversion records for 66 medicines. A record can describe a product that is inactive or appears only inside cells. We checked the exact chemical in the lab against a blood measurement for that product after people took the original medicine. We never assigned a lab result to a different molecule. We scored the readings against both the measured disease pattern and ParticleGAN’s version. Neither found a two-level signal. The two scores share data.

Across the three projects we recovered **eight comparisons** for these products. Seven used a molecule already assessed separately in the same project. Fludarabine in lung cells was new to the listed screen. No product supplied a passing result for the original drug.

[Earlier decisions](../parent_levels/current.csv) · [Exposure checks](checked.csv) · [Compare all 33 rankings](coverage.csv) · [How we counted](REPLAY.md) · [Back to the main question](../../../README.md)
