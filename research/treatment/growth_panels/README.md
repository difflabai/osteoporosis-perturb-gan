# Which osteoporosis experiments can we compare now?

**We would set azacitidine aside. Two other growth tests raised warnings.** We still need gene measurements. All 168 previously open comparisons remain open.

| What we found | Medicines |
| --- | ---: |
| Earlier plans with growth data in a second screen at both levels and no nearby warning | 1 |
| Earlier plans missing one or both levels elsewhere, with no nearby warning | 19 |
| Earlier plans we would put on hold | 3 |
| New pairs of levels with growth data | 3 |

**Hold bortezomib, ibrutinib and sunitinib.** At least one test near a proposed level gave less than 80% of the untreated signal. Slower growth makes a change in gene activity harder to interpret. This does not tell us whether a drug harms patients.

We matched 115 of 329 medicines to three other screens using their chemical structures. The 23 possible follow-ups left after this check need 45 new gene measurements before repeats. For 1 of the 3 new pairs, the higher level still fits if we halve the original estimate of the free drug peak. None of these comparisons can establish that a medicine helps patients.

[New pairs](proposed.csv) · [Their measurements](proposed_readings.csv) · [Warnings on old pairs](warnings.csv) · [Every medicine](coverage.csv)

### Why set azacitidine aside?

Both ParticleGAN runs picked azacitidine. Under [one blood estimate](../coverage/README.md) its gene readings cleared both levels. The other estimates disagreed. We held the drug and the 10 µM level fixed and matched **31 cancer cell lines by name**. This checks whether different cell lists explain the disagreement.

| Test | Median signal relative to untreated | Lines below 80% |
| --- | ---: | ---: |
| Preferred PRISM repeat | 99.3% | 8 of 31 |
| Earlier PRISM run | 31.4% | 29 of 31 |
| NCI, original assay | 31.2% | 31 of 31 |

![The earlier PRISM and NCI signals were each about 31% of control. The preferred repeat was 99%.](../../../docs/search.svg)

The difference persisted with the same line names. The three full panels gave 108%, 34% and 32%. The two PRISM runs had different material IDs. At the lower PRISM level, 2.5 µM, the two full panels gave 87% and 69%. The release recommends the repeat, which is still the run that determined the original result. We cannot identify which feature of the experiments caused the difference. [Matched readings](same_lines.csv) · [Both PRISM runs](retest.csv) · [Gene measurements](../../../docs/gene-levels.svg)

**One result was hidden by the median.** The other screen, CTRP, included THP1, the leukemia cell line used in the gene experiment. At 8.3 µM the median signal across 669 lines was 103%. THP1 was at 66%. At 4.2 µM THP1 was at 105%. These are nearby levels. We cannot infer bone repair or cell death from these signals. [Individual cell lines](aza_ctrp.csv)

### Where does that leave the other leads?

* **Bortezomib** was one reading away. At about 0.01 µM we now see 38% and 19% of control in the two NCI panels. The closest CTRP panel gave 63% at 0.0083 µM. We would resolve the growth issue first. Secnidazole still needs one new level, but its [single existing reading](../common_levels/README.md) missed a second bone target.
* **Nilotinib** was the only new pair here in both ParticleGAN top tens. A measurement between the two proposed levels already missed the gene target. An [earlier study](https://pubmed.ncbi.nlm.nih.gov/21550432/) reported reduced growth of bone-forming cells. Lower bone breakdown alone could be misleading.
* **Acalabrutinib** could meet the gene target under [different binding assumptions](../media_limits/README.md). The NCI panels measured growth at 0.1 µM, close enough to 0.15625 but too far from 0.0390625. The second growth check and the binding measurements are still missing. For duvelisib we found one close match at 1 µM, still too far from 2.5 µM.
* **Vemurafenib** has a potential pair, but another blood estimate changes which readings we would count. The original growth warnings for gemcitabine and pralatrexate are also present in other screens.

### Can we trust one study to fill another study’s gaps?

**Only as a way to plan the next measurement.** Across the three diseases, 205 of 593 distinct medicines had data in another growth study. We counted a shared drug and level just once per comparison. The tests used different timings and readouts. The NCI studies also used a second measure that accounts for the number of cells at the start.

| Compared with preferred PRISM | Matched levels | Warning in PRISM only | Warning in other test only | Agreement | Always predict no warning for PRISM |
| --- | ---: | ---: | ---: | ---: | ---: |
| Older NCI | 485 | 16 | 53 | 85.7% | 77.6% |
| Newer NCI | 305 | 10 | 39 | 83.9% | 77.7% |
| CTRP | 395 | 18 | 18 | 90.9% | 85.2% |
| Earlier PRISM run | 398 | 2 | 69 | 82.1% | 89.8% |

These columns compare the signal relative to untreated cells at the nearest measured level within a factor of two. Agreement gives each medicine equal weight. Only 398 of 401 repeated levels had data in both PRISM runs. Assuming no warning beat the earlier run at predicting the preferred run. The exact-dose NCI comparisons involved a different mix of levels and gave just 66% agreement for each panel. That is why we keep the source visible and do not substitute a predicted result.

We found 26 additional test pairs across the projects and flagged 10 of the original 99. The remaining 115 plans concern 78 medicines and need 229 cell-specific readings before repeats. Three older plans change with the blood study used. [Project comparisons](benchmark.csv) · [Original plan](PLAN.md) · [Additional checks](AMENDMENT.md) · [Sources and reproduction](REPLAY.md)
