# Which results hold up?

[Main findings](README.md) · [Reported concentrations](extra_peaks.csv) · [Reproduce](REPLAY.md)

## What did we compare?

We applied the same measured gene pattern to each lab. Each used THP-1 cells and the same nominal 10 µM after 24 hours. One used L1000 profiles and the other sequenced RNA. We set the second cutoff using 406 development drugs from 383 chemical families. We required a score above 0.05165 in the new lab. The original cutoff was 0.07635. A single cutoff is sensitive to differences between technologies. Using the old cutoff for both would leave 14 of the 23 new matches across all 329 drugs.

* **Two labs at the same level.** Among 121 medicines with both results, four matched in both labs, four only the original, ten only the new one and 103 neither. The [rank correlation](correlation.csv) was 0.19 (95% range 0.004 to 0.37 across 5,000 family resamples). Of 11 earlier signals on repeated plates, five had a second-lab result and three repeated. Of nine earlier [pattern matches](../specificity/README.md), only colchicine and tirbanibulin matched again. Adapalene and valrubicin missed. Five had too few genes.
* **Two labs at different levels.** We paired the new result with the largest earlier level at most half as high. Of 219 medicines with a pair, 27 fit the lower blood estimate and 29 fit the upper. Zero met both gene cutoffs in either group. Of the 143 gaps alone, 14 gained a two-lab comparison within the lower estimate. One was previously incomplete under the two-level rule, secnidazole. The others had comparisons at different levels. We left [the main decisions](../parent_levels/current.csv) intact.
* **Earlier single wells.** For 70 of 100 new scores our [archived individual wells](../individual_wells/README.md) had no such reading. The other 30 had one plate each, outside the original passing profiles. Only gedatolisib passed the individual-well cutoff and the new cutoff. The 10 µM test was about 22 times the lower blood estimate. This is an exploratory check on the same 100.
* **Two other ways to score the changes.** Linezolid and probenecid missed with ranked gene effects and with the signed statistical scores. Neither has a panel growth reading there. The 10 µM median PRISM growth signal for secnidazole was 27% of control across 469 cell lines. That panel differs from the lab that measured gene activity. It cannot show how a specific tissue or a person would respond.

[Each drug](medicines.csv) · [Lower tests](old_levels.csv) · [One-well cross-check](older_wells.csv) · [Group counts](populations.csv)

## Can a shorter test work?

We hid exactly the genes missing for each partial test and tried to recover known answers in other chemical families. We selected the densest reference per parent, lowest PubChem ID on ties. For each of five folds, we used the other folds to set the full and reduced thresholds. This produced 43 reference signals, two more than under the one overall cutoff. A short panel needed to detect at least 80% of the signals, and at least 80% of its own calls had to be right. We also used [minimum data requirements](MISSING.md).

| Partial test | Genes available | Detected of 43 | False alarms | Decision |
| --- | ---: | ---: | ---: | --- |
| Azacitidine | 561 | 30 | 14 | Too many misses and false alarms |
| Alpelisib | 740 | 35 | 11 | Too many false alarms |
| Talazoparib | 796 | 35 | 6 | Can use for a secondary check |

Only six of 136 partial drug results across the three lists met the short-panel requirements. Four belonged to the original bone ranking. Only cytarabine agreed with the previous lab, a miss. Gemcitabine missed after matching before. Dronedarone and cobimetinib did the reverse. Talazoparib was the only previously unmeasured bone medicine to qualify this way. The short result met the gene target at almost 900 times the lower blood estimate. Topotecan was on a different project's list. None of these estimates replaced a missing value.

The simulated omissions may still be easier than the actual missing-data problem. Only eight of the first lab's 22 original positives could be scored in the second, versus 113 of 164 original negatives. Treating every blank as a failed measurement would bias the model comparison. [All masks](missing_listed.csv) · [Tests on the development group](missing_development.csv)

## Did any two-level match fit the human measurements?

**No.** Bortezomib, colchicine, duvelisib, nalbuphine and tirbanibulin exceeded our earlier blood estimates at the upper level. Podofilox had a growth warning at each level but no earlier peak estimate. We found additional human measurements for four gaps **after** seeing the gene scores. These are separate comparisons with specific study conditions. They do not redefine the main blood estimates.

| Drug | What we could verify | Comparison with 10 µM |
| --- | --- | --- |
| Podofilox | The [label's topical solution study](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=d2e70c5e-d4a9-4295-9eff-517ffb974e61) in 52 people reported peaks up to 17 ng/mL. | 0.041 µM, about 244 times below the lab level |
| Umeclidinium | [Table 7 of the PMDA review](https://www.pmda.go.jp/files/000208866.pdf#page=31) reported mean plasma peaks after inhalation. The largest was 300.79 pg/mL. | 0.00070 µM, more than 14,000 times below |
| Eugenol | [Fischer and Dengler](https://pubmed.ncbi.nlm.nih.gov/2329164/) could not detect unconjugated drug in serum after oral exposure. | No numeric peak. Keep unknown. The lower gene test missed. |
| Biotin, outside the bone list | [Grimsey and colleagues](https://doi.org/10.4155/ipk-2017-0013) reported up to 355 ng/mL one hour after the third daily exposure in their highest group. | 1.45 µM, about seven times below |

We compared the nominal lab level even with the measured total concentration, before protein binding. Divide ng/mL by the molecular mass in g/mol for µM. Divide pg/mL by another thousand. We used the original compound's mass from the structure catalog. Peaks measured in blood cannot establish active exposure in bone or the duration of exposure. The umeclidinium groups may overlap and are not added as independent participants.

## Do other measurements agree?

**Letrozole** was the only direct structure match in two six-level datasets covering 3,760 identified compounds. Neither of the two wells passed at any level, including 0.03 and 0.1 µM under our earlier estimate of 0.1624 µM. The wells were on one plate, so each pair shares experimental conditions. The median-solvent check gave the same conclusion for the in-range wells. The different hydrochloride records for erlotinib and sertraline stay separate. One sertraline well exceeded both the old cutoff and the highest solvent score, at 10 µM. An erlotinib solvent control itself exceeded the old cutoff. [Rows and controls](six_levels.csv)

**Beyond the 329.** Of 264 additional listed drugs from the lung and brain projects, 181 gave usable bone scores. Ten matched and only tryptophan fit the earlier blood estimate. Its score of 0.05197 barely cleared the 0.05165 threshold. It fell short with the generated pattern, with ranked gene changes and at the old cutoff. We lack a second eligible bone level here. Each THP-1 reading remains a bone-screen comparison only.
