# What can we compare next for osteoporosis?

**Earlier lab counts.** [See the updated blood measurements and lab decisions](../exposure_gaps/README.md).

**We set both drugs aside.** Bortezomib has the stronger gene result, but [the human study](../clinical_overlap/README.md) raised concerns about nerve problems and showed no clear bone density benefit. Both it and secnidazole need just one more level to complete the comparison. Each has one qualifying measurement in leukemia cells. Neither has shown that it prevents broken bones here.

[Find a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [23 follow-ups with the exact missing levels](measurements.csv) · [All 329 decisions](current.csv) · [Methods and sources](REPLAY.md)

![Bortezomib met both gene targets with one reading. Secnidazole met only the first.](bone.svg)

| One eligible measurement each | Bortezomib | Secnidazole |
|---|---:|---:|
| Samples behind it in one cell line | 3 | 1 |
| Marked high quality in the archive | Yes | No |
| Original gene score, target above 0.07635 | 0.08976 | 0.08474 |
| ParticleGAN version of the same check | 0.09100 | 0.08506 |
| Separate bone pattern, target above 0.05 | 0.05458 | 0.02194 |
| Other in-range records that failed quality checks | 4 | 11 |

The second pattern comes from a separate study of cells that break down bone. We scored the **same drug reading** against both patterns. We have no independent repeat. All 15 excluded in-range records would miss the original gene target. [See the raw record audit](trace.csv).

Any future case would need a repeat and evidence of less bone breakdown with preserved bone formation at realistic exposure. **Harms matter**. Bortezomib carries risks including nerve injury and low platelets. Secnidazole’s label warns against chronic use. [Bortezomib label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=41e3de39-8278-4a75-badf-601e4602080d) · [Secnidazole label and blood study](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=056485b6-8bba-4a21-ae00-cdb4e7ae4bfa)

**What changed?** [Previously](../clinical_levels/README.md) we planned follow-ups only with one blood estimate. The same comparison works across the full range for secnidazole. That brings the list from 22 to 23. [Azacitidine](../coverage/README.md) remains a separate, study-dependent result. A brief peak in one study could put higher levels in range. The lower levels shared across all three searches missed the target.

## Where would new data help?

We still lack a comparison for **171 of 329 medicines**. For 84, even the lowest drug level tested was higher than the blood estimates we found. For 17, the archive lacks two well-separated levels at any exposure. These groups overlap. [Every gap](review.csv) · [Blood studies](../clinical_levels/README.md)

| What we already have for osteoporosis | Medicines |
|---|---:|
| Growth only at the proposed levels | 21 |
| Growth and one useful gene reading | 2 |
| More evidence needed to plan a comparison this way | 148 |
| **Still open** | **171** |

That leaves **44 new gene readings** for the 23 follow-ups, before repeats. Use the **Growth data for follow-up** filter in the lookup. Choose **One more level** for the first two. These are gaps we can address. We do not know which drugs will work.

## Can we share the work across diseases?

**Yes.** We found **64 medicines** with 98 possible comparisons across the three projects. Two bone comparisons need one new reading each. The other 96 need two each. We checked every combination of the available levels. If we choose from five, all 96 can use existing growth data. 21 of this project’s 21 two-reading comparisons fit even the smallest set.

![Two levels cover 92 of 96 possible comparisons, five cover all 96. Five reach closer to the blood peak in 81 comparisons versus 36 with two.](coverage.svg)

| Levels to choose from | Possible comparisons | Higher test at least ¼ of the estimated peak |
|---:|---:|---:|
| 2 | 92 | 36 |
| 3 | 94 | 63 |
| 4 | 95 | 65 |
| 5 | 96 | 81 |
| 6 | 96 | 88 |
| 7 | 96 | 92 |

Closer to the peak describes coverage only. A peak may be brief and the drug level in tissue may differ. Of the 96, only 19 had a second blood estimate to check. With five choices, **riluzole** needs a lower pair for both COPD and Alzheimer’s and **melphalan** loses its COPD plan. That leaves 95. [Compare all choices](grid.csv).

For 25 medicines, several projects can use the same levels. Across all 98 comparisons that means **126 distinct drug and level combinations**. Each cell type still needs its own reading, **194 in total** before repeats. These are laboratory concentrations. They give no dose for a person.

## What can we already compare at identical levels?

Among the **96 medicines on all three lists**, just these seven have two matching levels within the lowest relevant blood estimates. This is a separate count from the 96 follow-ups above. Each cell type keeps its own gene target. We show the first check that fell short.

| Medicine | Same levels (µM) | COPD | Osteoporosis | Alzheimer’s |
|---|---:|---|---|---|
| Belinostat | 3.33 and 1.11 | Growth | Genes | Genes |
| Azacitidine | 1.11 and 0.37 | Genes | Genes | Genes |
| Olaparib | 1.11 and 0.37 | Genes | Genes | Genes |
| Pazopanib | 1.11 and 0.37 | Genes | Genes | Genes |
| Decitabine | 0.37 and 0.12 | Genes | Genes | Genes |
| Idelalisib | 0.37 and 0.12 | Genes | Genes | Genes |
| Vorinostat | 0.37 and 0.12 | Genes | Genes | Genes |

**No new pass.** All 21 results held when we used the ParticleGAN 0.18.1 version of the gene patterns. [Measurements and pairwise overlaps](shared.csv) · [Why we kept other cell types separate](../paired_cells/README.md) · [How ParticleGAN compared with simpler models](../levels/README.md)

We also looked for earlier or later readings and checked how much drug might actually be available to cells. Neither check supplied a reliable new comparison. [What we tried and what still needs measuring](REPLAY.md)
