# Can we check more osteoporosis medicines with existing data?

**We narrowed two gaps. Neither gives us a complete comparison.** Of 329 medicines, 160 fell short, one gave mixed results and 168 still need data. None passed both lab checks consistently.

| What we learned | What to do with the lab results |
|---|---|
| **Trimebutine** has one reading in range, with usable samples on two plates. It missed the gene target. | Adding just a lower reading would leave us with a miss. We would need to test two different levels for a chance of a favorable result. |
| **Armodafinil** has measured blood levels. | We need the share free in human blood. The [review](https://www.tga.gov.au/sites/default/files/auspar-armodafinil-160526.pdf#page=17) only described binding in people for a different mixture. |

We found [three Japanese reports](literature.csv) with eight trimebutine group measurements, including [human serum binding](https://www.pmda.go.jp/PmdaSearch/iyakuDetail/ResultDataSetPDF/480235_2399006F1552_1_03#page=2). The highest estimated free level was 0.0246 µM. The first pair in our data needs 0.0285 µM. Even twice the upper estimate would select a pair that missed.

**Which measurements would be useful?** For 41 medicines a second, lower reading alone can only complete a miss. [12 pairs of new gene measurements](../missing_levels/comparisons.csv) could reuse existing growth data. No result here tells us whether a medicine can prevent a fracture.

## Which results depend on the blood study?

**We would recheck amiloride before relying on its result.** One database gives 124 µM total. [Two 5 mg tablet results](https://www.regionostergotland.se/download/18.725e1934187bb9dc58022bb/1683115496052/SPC%20MIDAMOR%20AA%20Pharma%20Inc.pdf#page=3) both convert to about 0.024 µM total, below the first possible pair even before accounting for protein binding. A [separate 20 mg study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7691917/) gave a higher peak and allowed a comparison, which missed. The existing “fell short” label is conditional on the original source.

Separately, 72 medicines had two database estimates. Switching to the second **added two comparisons** for vandetanib and vemurafenib and **lost four** for acetaminophen, amoxapine, efavirenz and ivacaftor. Both additions missed the gene target.

## What changed across all three searches?

We targeted 48 medicines that already had a pair somewhere but lacked a usable blood limit. Seven gained a limit. Pritelivir in the COPD screen was the only new complete comparison. The same 48 medicines appear 85 times across the projects. Blood measurements can carry across for the same drug and route. Gene responses stay with the cell type where we measured them.

We checked two other explanations for missing data.

* **A useful result filed under a different measurement.** A total blood peak can rule out levels that are too high even if protein binding is unknown. Among 7,820 records in [ChEMBL](https://www.ebi.ac.uk/chembl/) for our wider list of 108 medicines, 145 concerned peaks or binding. We excluded 81 as nonhuman and reviewed the remaining records for the substance, route, units and population.
* **The wrong blood estimate.** [Two sources](database.csv) covered 131 distinct medicines. Total peaks differed at least 20-fold for 10, free estimates for 11. Across the 236 drug–disease comparisons, changing sources gained five usable pairs and lost ten. All five additions missed. We reproduced the [earlier coverage counts](../clinical_overlap/alternatives.csv) and checked the units, new human reports and individual samples separately.

We never counted a total alone as a free level, averaged different studies or chose the source that produced a better gene result. A missing measurement stays open. These are retrospective comparisons using the existing ParticleGAN 0.18.1 scores. We did not use a predicted value as an observation.

[Current results](current.csv) · [All remaining gaps](gaps.csv) · [What each source changed](results.csv) · [Database comparison](agreement.csv) · [Local inventory](inventory.csv) · [What we left out](reviewed.csv) · [Methods and checks](REPLAY.md) · [Plan](PLAN.md)
