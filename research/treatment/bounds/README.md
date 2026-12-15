# What would help most in the Osteoporosis search?

**Earlier comparison.** See the [updated counts and blood studies](../clinical_levels/README.md) for the latest results.

**We resolved 9 more comparisons. All 9 fell short.** Bortezomib has the smallest remaining measurement gap. It is not a treatment recommendation.

[Look up 329 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Every result and reason](current.csv) · [Which readings are missing?](opportunities.csv)

## Which drug needs the least new data?

**Bortezomib needs one more reliable gene reading for a comparison.** At about 9.8 nM, we already had a gene change above target and an independent cell panel with 96.6% of untreated growth. A lower level near 2.4 nM has **96.8% growth** in that panel, but no usable gene measurement in the target cells. The higher growth test near 39 nM showed only 41.5% of untreated growth.

This is a narrow gap in the evidence. Most of the [original records](../extended/bortezomib.csv) failed quality control. The one positive profile came from leukemia cells. A [separate study](https://pubmed.ncbi.nlm.nih.gov/18394701/) measured less breakdown of bone in culture. Serious risks include [nerve damage and low platelet counts](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=41e3de39-8278-4a75-badf-601e4602080d). None of these results shows that bortezomib prevents fractures or supports taking it for osteoporosis.

## What changed for pralatrexate?

The [earlier review](../coverage/README.md) had separate peak estimates for two forms of the drug in ten people. Their highest levels may occur at different times. We found a [directly reported combined mean in PDX-008](https://www.pmda.go.jp/drugs/2017/P20170605001/770098000_22900AMX00585000_G100_1.pdf#page=25). The [full group](https://www.pmda.go.jp/drugs/2017/P20170605001/770098000_22900AMX00585000_K100_1.pdf#page=88) included people regardless of the number of samples. This overlaps the earlier study. It is not a separate replication.

At 6 µg/mL total and [about 67% binding](https://www.pmda.go.jp/drugs/2017/P20170605001/770098000_22900AMX00585000_K100_1.pdf#page=42), the estimated free peak is 4.15 µM. That selects 3.33 and 1.11 µM. Both met the gene target, but at the closest higher growth measurement (2.5 µM), cells grew only **21.2%** as much as untreated cells. [Changing the assumptions](pralatrexate.csv) by up to 0.5 µg/mL and ten percentage points of binding changed the reason for failure in some cases. None passed. This sensitivity range describes scenarios, not patient variability.

**Azacitidine** still depends on a brief blood peak in one study. [The timing problem](../coverage/README.md) remains. A useful result would need to preserve bone formation while reducing excessive bone loss at a tolerable exposure.

## Why 179 medicines are still unresolved

| What we have | Medicines |
|---|---:|
| All gene tests above the blood estimate | 83 |
| One gene reading within range | 38 |
| Two readings too close together | 2 |
| A range of blood estimates without a reliable pair | 2 |
| No usable blood estimate | 54 |
| **Total** | **179** |

**We tried every possible blood level** for the 54 without a usable estimate. None could produce a passing pair with the measurements we have. This tells us where to spend time. Another blood reference alone cannot fix the problem for these medicines. A new gene measurement or a study closer to what happens in the body could change the answer.

For 123 of the 179, we have a specific estimate to use for planning. We checked every way one new level could change the comparison, even giving that new reading the best possible outcome. Only bortezomib could reach a passing pair that way.

We then looked for separate growth tests already in the archive. **22 medicines** have enough growth data for a plausible comparison if we can obtain the missing gene readings. One needs a single gene reading and 21 need two. Select **Growth data for follow-up** in the [lookup](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) to see them. This filter shows which questions cost fewer measurements to answer. It does not predict a benefit.

**Can readings from other cells help?** We checked 138 medicines. Other cells missed both drugs that cleared the gene target twice. None supplied the missing lower reading for bortezomib. [See how we checked](../paired_cells/README.md)

## Where the 9 additional comparisons came from

| Source | New comparisons |
|---|---:|
| [Separating related chemical forms](identity.csv) | 4 |
| [Human exposure records for specific products](products.csv) | 4 |
| [Clinical reports for the same active ingredient](clinical.csv) | 1 |

For each drug, we took the highest tested level within the estimated free blood peak and the highest level no more than half as high. We kept the first reference when two disagreed. [All scenarios](ranges.csv) include the other estimates. We also repeated the calculation using the disease pattern from ParticleGAN 0.18.1. Every active scenario gave the same pass, miss or missing result. The models share the measured drug responses and do not create more independent evidence.

The cell studies cannot establish patient benefit, safety or drug levels in bone. These are research comparisons. We did not change any model rank or fill in a missing score.

[Study rules](PROTOCOL.md) · [Audit trail and sources](REPLAY.md) · [Previous comparison](../extended/README.md) · [Earlier test of model predictions](../levels/README.md)
