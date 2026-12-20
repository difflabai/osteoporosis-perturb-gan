# Which bone signals survived the controls?

**Two drug forms passed the lab sequence. We would set both aside.** Cortisone acetate carries a fracture warning. Dicloxacillin sodium took much more drug than our free blood estimate and a different submission missed the initial test. Neither earned a place on ParticleGAN’s list. A change in the light from these cells cannot show that a medicine prevents fractures.

![19 of the 20 ParticleGAN picks changed the target reading. Three also passed the controls.](../../../docs/matched-retests.svg)

## We were throwing out valid pairs of readings

The [first screen](https://pubchem.ncbi.nlm.nih.gov/bioassay/588674) had room for four readings. Our old test required all four. Just 183 of 357,287 submissions had that many. We found **1,823** active samples with at least two recorded readings, all above the same cutoff. That compares with four under the old rule. Of those 1,823, **1,052** had full follow-up and **73** passed the initial and all three later checks. The previous four-reading rule found zero with the full sequence. We kept the [old and revised results](recheck/available.csv) side by side. The earlier fixed picks did not improve.

**Most of the model’s misses came from the controls.** Of 20 picks, 19 changed the [target reporter](https://pubchem.ncbi.nlm.nih.gov/bioassay/624132). Of those 19, four also changed a [comparison reporter](https://pubchem.ncbi.nlm.nih.gov/bioassay/624133), five tripped the [cell-health check](https://pubchem.ncbi.nlm.nih.gov/bioassay/624134), and seven did both. That leaves three. Just one of those also met the updated initial rule. The starting rule found three too. A random list would average 1.36. The difference from the starting rule ranged from zero to three extra passes in the family resamples.

## Two medicines and a near miss

We checked [all 14 matches to a registry or earlier list](recheck/medicines.csv), including 12 submissions linked to phase 4. Seven were eligible for prediction. None made the top five in their group.

| Submission | First readings at 12.46 µM | Later half-response | Why stop here? |
|---|---:|---:|---|
| Cortisone acetate | 89.9% and 86.7% | 28.29 µM | ParticleGAN ranked it 43rd. Its [label lists osteoporosis and vertebral compression fractures](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=cc158d11-f356-4696-8b73-5d2681dcbcf2). We would not substitute cortisone or cortisol measurements for the tested form. |
| Dicloxacillin sodium | 92.4% and 89.7% | 46.69 µM | The initial level was about 7.7 times the [prior free peak estimate](../original_screens/results.csv) of 1.61 µM. The [product data](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=24e821aa-85b8-4f5a-aa13-83ff132952ca) indicate high protein binding. A different form had an inactive call. |
| Propranolol hydrochloride | 80.5% and 80.5% | 23.65 µM | The deposited first call was inactive. We did not promote it based on the numbers alone. |

The two salts were outside the single-component ranking. [An independent bone cell study](osteoblasts/all_parents.csv) included the dicloxacillin sodium CID at 2.5 µM. Its one cell-energy reading fell 6.5%, inside our 30% caution threshold. That lower amount does not establish cell health at 12.46 or 46.69 µM. None of these three drug samples had a later Shn3 expression test here.

## Which probes still merit checking?

Of 1,607 matched submissions, 106 passed the follow-ups. Only 13 of those had the same submission in a second series with a [target test](https://pubchem.ncbi.nlm.nih.gov/bioassay/720490), [control](https://pubchem.ncbi.nlm.nih.gov/bioassay/720724) and [gene expression test](https://pubchem.ncbi.nlm.nih.gov/bioassay/743415). **Two** passed that series. [CID 15994066](https://pubchem.ncbi.nlm.nih.gov/compound/15994066) then missed the [expression test on a different submission](https://pubchem.ncbi.nlm.nih.gov/bioassay/720695). [CID 16746083](https://pubchem.ncbi.nlm.nih.gov/compound/16746083) is the remaining assay probe. We have no repeat on another submission, drug listing in this check or evidence that it improves bone formation. Neither was a ParticleGAN pick. [Compare every later result](recheck/additional_calls.csv).

For ranking we excluded 130 multi-component forms and one duplicate submission. Of **1,476** structures in 857 families, **100** passed the later checks, 1,375 fell short and one was unclear. We left all retests in the comparison regardless of the first result. Among the 959 with the updated initial pass, 70 also passed the later checks. Restricting the list to these 959 gave three confirmations in 20 for ParticleGAN. The real decision needs preserved cell function, measured formation and breakdown at a plausible exposure, and ultimately fewer fractures.

## Did ParticleGAN improve the choice?

**We did not see a consistent advantage.** We withheld entire chemical families and selected five compounds in each of four groups. With a quarter, half and all of the training families, ParticleGAN got 3, 2 and 3 passes out of 20. One group had ties across fifth place. The fixed structure key broke those ties. The lab score alone had this problem in every group. After removing the largest family or excluding structures familiar to the earlier neuron models by connectivity and any unknown tokens, the count remained 3.

<details>
<summary>Compare the search, the individual tests and the controls</summary>

Each row gets 20 slots. Families counts distinct passing families. Overlap counts shared choices with ParticleGAN. Pair order is the share of comparisons where a known pass ranked above a known miss from a different family in the same group, with half credit for a tie. The last column gives the 95% interval for **ParticleGAN passes minus this rule’s passes**, keeping predictions fixed and drawing whole families again 10,000 times within group. A zero in the interval means we cannot distinguish the results here. These intervals do not account for trying many rules.

| How we chose | Pass | Unclear | Families | Overlap | Pair order | Difference |
|---|---:|---:|---:|---:|---:|---:|
| **ParticleGAN** | 3 | 0 | 3 | 20 | 51.0% | — |
| First lab score | 0 | 0 | 0 | 0 | 46.6% | 0 to 9 |
| Logistic, first results only | 1 | 0 | 1 | 0 | 54.5% | -3 to 8 |
| Logistic, all inputs | 0 | 0 | 0 | 2 | 59.2% | 0 to 9 |
| Ridge, all inputs | 0 | 0 | 0 | 2 | 59.6% | 0 to 9 |
| Random forest | 2 | 0 | 2 | 12 | 59.3% | -3 to 5 |
| Best starting rule | 3 | 0 | 3 | 16 | 49.5% | 0 to 3 |
| Fresh random proposals | 2 | 0 | 2 | 16 | 50.3% | 0 to 3 |
| Small random changes | 2 | 0 | 2 | 13 | 49.2% | -1 to 5 |
| Always use the generator | 5 | 0 | 4 | 7 | 58.3% | -6 to 5 |
| ParticleGAN, seed 22 | 4 | 0 | 4 | 18 | 51.1% | -2 to 0 |
| ParticleGAN, seed 251 | 3 | 0 | 3 | 20 | 50.8% | 0 to 1 |
| Omit first readings | 5 | 0 | 5 | 14 | 57.9% | -3 to 4 |
| Omit six other screens | 1 | 0 | 1 | 0 | 55.6% | -1 to 8 |
| Omit chemistry and both networks | 5 | 0 | 5 | 12 | 50.4% | -5 to 4 |
| Omit both networks | 4 | 0 | 4 | 11 | 53.9% | -3 to 4 |
| Use published tokenizer | 3 | 0 | 3 | 16 | 49.2% | 0 to 2 |
| Optimize pairs only | 3 | 0 | 2 | 4 | 50.8% | -3 to 7 |
| Availability alone | 1 | 0 | 1 | 0 | 57.5% | -2 to 8 |
| Shuffled labels | 1 | 0 | 1 | 0 | 47.6% | -3 to 8 |

[ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) proposed weights for 16 inputs. We used the best 24 of 64 starting rules as examples, trained Unified v21 for 1,200 updates and tested 24 new proposals per seed on training groups. The best starter stayed if no proposal scored higher. We averaged the two chosen sets of weights. On the full comparison, a proposal beat the starter in **2 of eight** training runs. The 24 proposals produced an average of **21.4 distinct lists** per run in the held group. We completed 88 generator fits including training sizes and controls. Repeated fitting adds no independent observations.

The search used the initial assay, chemical similarity, [ChemBERTa](RECHECK_PLAN.md), three frozen neuron models as one representation and six other lab screens. The two learned representations model chemical structure. We did not run CellGemma on these submissions. The published tokenizer gave identical inputs for different compounds on 22 rows. Reading whole chemical symbols removed those collisions. That correction did not give a reliable gain. The neuron training list included 6 exact parents and 11 matches by connectivity. These screens supply different outcomes. [Input coverage](recheck/network_coverage.csv) · [Token audit](recheck/tokens.csv) · [All 115 rankings and subsets](recheck/orders.csv.gz) · [Paired comparisons and unresolved bounds](recheck/tests.csv)

</details>

## Trace the result

This is retrospective work with [known examples](../original_screens/README.md). We held the response for an entire family out of fitting, including preprocessing. We used only the lowest eligible submission per full chemical key, then rechecked every registered form separately. A compound can have several submissions. A different sample never fills a missing measurement in this analysis. The selected follow-up subset does not provide a pass rate for the original library.

[Plan](RECHECK_PLAN.md) · [Initial measurement audit](RECHECK_READINGS.md) · [Training decision](RECHECK_FIT_PLAN.md) · [Scores locked before grading](https://github.com/difflabai/osteoporosis-perturb-gan/commit/00a2bd96285dc57c59baf742f7ba49bcff3220bc) · [All submitted samples and calls](recheck/results.csv.gz) · [All choices](recheck/chosen.csv.gz) · [Extra chemical matches](recheck/additional.csv) · [Replay](RECHECK_REPLAY.md)
