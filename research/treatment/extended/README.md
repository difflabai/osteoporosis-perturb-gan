# What did the extra measurements change for Osteoporosis?

**We could check 58 more medicines. All 58 fell short on gene activity.** [Azacitidine](../coverage/README.md) remains the one result that depends on which blood study we use. These results do not support a new treatment.

[Look up all 329 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Results with reasons](current.csv) · [How to reproduce this](REPLAY.md)

This is the earlier comparison. [See which missing results we later resolved.](../bounds/README.md)

## We removed a requirement that was getting in the way

Our original model needed a measurement at one fixed drug level (10 µM). Some experiments had tested lower levels only. We went back to the original archive and kept the same rules for drug identity, cells, timing and quality. That brought in **143 more listed medicines** without guessing any missing results.

| What we found in the 143 additions | Medicines |
|---|---:|
| Two levels in range, gene change fell short | 58 |
| Only one level in range | 14 |
| No level in range | 42 |
| No estimate of the free drug level in blood | 29 |

We use the highest tested level up to the estimated peak in blood, then the highest at most half that level. A drug needs to move gene activity far enough at both levels and keep cell growth at least 80% of untreated growth. We stop at the first failed check. Missing growth data cannot turn a failed gene check into a pass. A missing reading by itself leaves the question open.

## One reading worth checking

**Bortezomib** passed the gene check at 0.00977 µM. The median growth reading in a separate cancer cell panel was 96.6% of untreated growth. Its gene score was 0.08976 against a target of 0.07635. The ParticleGAN version gave 0.09100. A separate [bone cell reference](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225974) pointed the same way (0.05458 against 0.05). All three calculations use the same drug measurement in a leukemia cell line.

We [traced the other records](bortezomib.csv) for that exact structure through the estimated free peak of 0.0547 µM. Only one of five 24-hour THP1 profiles passed quality control. The excluded repeat at the same level and three excluded higher readings all scored below the target. They cannot establish failure or fill the missing comparison. Four quality-passing measurements in K562, a different leukemia cell line, also fell short. We kept the result **unresolved**.

A [separate study of cells that break down bone](https://pubmed.ncbi.nlm.nih.gov/18394701/) found less breakdown after brief exposure to bortezomib. It did not test prevention of fractures in osteoporosis. The [drug label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=41e3de39-8278-4a75-badf-601e4602080d) reports serious risks including nerve damage and low platelet counts. There is no basis here to try it for osteoporosis.

**Hydroxyurea** met both targets at 0.0855 and 2.31 µM. The two intervening levels fell short on gene activity, including the required lower reading at 0.769 µM. Selecting two favorable points after seeing the results would hide that inconsistency.

**Most useful missing evidence.** The [azacitidine result](../coverage/README.md) still depends on a short-lived peak. The decision would change with evidence that a brief, tolerable exposure reduces excessive bone breakdown while preserving bone formation. Neither a blood peak nor cancer cell growth can establish this.

## Where the gap remains

Across all 329 listed medicines, 79 have no reading in the estimated range and 37 lack a second reading far enough apart. 73 lack a usable peak in the two reference databases. That last group includes azacitidine. Its separate human study review accounts for the one study-dependent result. Even if the blood estimate were known, **none of the 29 additions without one** has an existing pair that could pass the gene check. See [all possible blood ranges](windows.csv).

## Did the models change the answer?

We compared the same measured drug effects with the original disease pattern and a [ParticleGAN 0.18.1 reconstruction](../repurpose/contrasts.csv.gz). Of seven single levels meeting gene and growth targets, all seven met them with ParticleGAN. ParticleGAN alone added a single reading for vorinostat. The reconstruction uses the same underlying study. It adds no independent donors.

The [earlier model comparison](../levels/README.md) tested whether ParticleGAN could combine other measurements, chemistry and CellGemma representations to recover hidden results. We left the 186 original ranks and model tests unchanged. The added medicines have no rank.

## Beyond listed products

We kept all **1,259 structures** with eligible measurements, including 205 with an approval history in the catalog but no product match and 725 other compounds. Among these two groups, 52 had two qualifying levels and an exposure estimate. All fell short on gene activity. A research compound is not evidence of availability.

The [product matches](products.csv) use ingredient names and documented aliases in the US and Canada. They do not guarantee supply, approval for this use or delivery to the relevant tissue. A full chemical match links measurements across datasets. Different salts, routes and formulations may change exposure.

## Check the numbers

We [saved the plan and eligible records](https://github.com/difflabai/osteoporosis-perturb-gan/tree/471d5aac830c5ed52767f63feeabdd80a675ec5b/research/treatment/extended) before scoring the added profiles. We used 8,750 [profiles](signatures.csv.gz) at 8,586 distinct drug and concentration combinations in THP1. We [set aside 202 records](excluded.csv.gz) without an unambiguous parent match. We reproduced 2,418 previously scored combinations, including research compounds. The later [cross-checks](FOLLOWUP.md) are exploratory.

- [Enrollment and exposure sources](enrolled.csv) · [Two levels and both estimates](results.csv) · [Counts](summary.json)
- [Individual scores](single.csv.gz) · [Scores at each level](concentrations.csv.gz) · [Other reference patterns](signals.csv.gz)
- [All 759 listed readings in range](in_range.csv) out of 2,335 measured combinations for listed medicines. We keep repeated records and shared growth measurements separate from biological sample counts.

## What did we find beyond the product lists?

Linifanib fell short on estimated free drug. Rabusertib lacks a reliable free level. Neither has repeated evidence at both levels. [Review all 5 compounds](../other_exposures/README.md)
