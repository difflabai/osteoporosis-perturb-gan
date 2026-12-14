# Can FDPS alone recover the published alendronate comparison?

**The six-variant score remains untested outside the source study.** One component, rs2297480, appears in a [Brazilian alendronate study](https://doi.org/10.3390/ijms25115623). Keep this as a check of a single marker. That study reports oral alendronate at 70 mg/week with follow-up around two years. It uses a different assessment of lumbar change, including a reported threshold of 0.051 g/cm². The nominal prescription does not give patient-specific active exposure.

We matched the rs identifier and used the complementary alleles, so A/C in this paper corresponds to T/G in the earlier data. We used the allele ordering fixed in the [post hoc plan](STABILITY.md). [Table 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11172034/#ijms-25-05623-t005) and the text place all five CC observations in nonresponders under the column headings. The caption and Methods disagree with the group sizes elsewhere. We keep both readings and [ask for clarification](clarification.md#for-the-authors-of-guaraná-et-al).

| Table 5 heading | AA | AC | CC | Total |
| --- | ---: | ---: | ---: | ---: |
| Response | 6 | 12 | 0 | 18 |
| Nonresponse | 16 | 18 | 5 | 39 |

Under these headings, counting C copies gives **AUC 0.504**. Restricting the signal to CC gives 0.564. Assigning every possible genotype to the three unresolved people, assuming one additional nonresponder and two responders, gives 0.453–0.545 for the allele count and 0.513–0.575 for CC. Reversing the columns gives 0.496 and 0.436 in the original 57. The genotype can be rare among responders yet explain little of the ordering of most people.

The [exact two-sided test](recessive.csv) for CC gives P = 0.168. An uncorrected likelihood-ratio chi-square reproduces the reported P = 0.045. This identifies a possible calculation only. The empty cell makes the asymptotic approximation fragile. The [full comparison](external.csv) conditions on genotype and response margins for an exact two-sided rank test. Its conservative 95% AUC limits use simultaneous exact binomial intervals for genotype tail frequencies and the most extreme rank distributions consistent with the bounds. We do not know whether missing genotypes caused the difference in totals.

## Direct checks against other human results

* A [Spanish study](https://pubmed.ncbi.nlm.nih.gov/21151198/) linked FDPS variants with BMD change on aminobisphosphonates. It reported 7.2% of the variance explained. An association with continuous change cannot validate classification accuracy in a selected sample.
* In [234 Danish women](https://pubmed.ncbi.nlm.nih.gov/18687167/), the two-year estimates for CC were lower, with inconclusive differences at the spine and femur. A [Chinese alendronate study](https://pubmed.ncbi.nlm.nih.gov/24534219/) found an association with a biochemical change and no clear BMD response association.
* The [prospective study checked in our plan](https://pubmed.ncbi.nlm.nih.gov/40098426/) examined a different set of genes. It cannot adjudicate this marker.

These are heterogeneous comparisons. We cannot infer a reliable basis for treating or avoiding treatment in one genotype.

Adapted counts from Guaraná et al., 2024, [Table 5](https://doi.org/10.3390/ijms25115623), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We recalculated ranks, uncertainty and missing-data bounds.
