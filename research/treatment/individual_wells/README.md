# Did we recover any promising bone results?

**We recovered 37 gene readings for 16 medicines. Fourteen had two levels to compare. None met the target twice.** The five extra readings for secnidazole all fell short. Bortezomib’s earlier signal also weakened.

We went back to individual samples from the original gene experiment. Sometimes a sample passed the lab’s quality check even when its group did not. Each extra concentration had only one usable plate. We kept the [original verdicts](../exposure_gaps/current.csv) and used the individual results to decide what deserves another test.

## Which bone experiments would we reconsider?

**Secnidazole moved down the list.** The original result depended on one reading. We recovered five more concentrations. All six averages fell short under the new scoring method, including the original concentration. Only one plate was usable at each level. For bortezomib all three usable plates at its earlier promising level fell short. It also has a [growth warning](../growth_transfer/README.md).

* **Azacitidine.** At the higher of the two levels behind the original positive result, both plates passed. At the lower level one passed and one missed. The aggregate at that lower level also missed. This adds to the [growth disagreement](../growth_panels/README.md) and the uncertainty over exposure.
* **Pralatrexate.** This was the only drug that met the repeat rule at both original levels. The upper growth signal was just 21% of control. Two lower concentrations also had promising gene readings, at 0.37037 and 1.11111 µM. They were **not** the selected pair. Both fell short against the second bone reference. Near the latter level two NCI growth panels measured just 52% and 21% of control. The [drug label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cc3df863-c51c-49c5-283a-d6808fb49258) warns of bone marrow suppression. We’d set it aside.

The test line comes from leukemia cells. Before considering a treatment study we need a result in human bone cells that reduces excessive bone loss while preserving bone formation. These data cannot tell us whether a person will avoid a fracture.

[Second bone comparison](other_views.csv.gz) · [Protocol](../repurpose/FOLLOWUP.md) · [NCI readings](../growth_panels/nci.csv)

## How often did a good first reading hold up?

![In the lung, bone and brain searches, 8 of 19, 23 of 36 and 3 of 24 favorable first readings also cleared the target on the remaining plates.](../../../docs/plates.svg)

| Search | Levels with repeats | First looked promising | Other plates agreed | Within the blood range |
| --- | ---: | ---: | ---: | ---: |
| COPD | 2,531 | 19 | 8 of 19 | 0 of 1 |
| Osteoporosis | 1,791 | 36 | 23 of 36 | 3 of 5 |
| Alzheimer’s | 414 | 24 | 3 of 24 | 0 of 2 |

We picked the first plate by a fixed ordering of its identifier, then compared its result with the average gene pattern on the other plates. Each result here represents a **drug level** in a cell experiment. The last column looks only at first readings above the target within the lower estimate of the free drug level in blood. The numbers are too small to rank drugs. None of 1,450 solvent wells crossed the threshold.

At their originally chosen levels, 114 medicines missed the gene target on repeated plates, 45 lacked repeats, one showed a repeatable gene change with a growth warning and one had mixed readings. The earlier [quality check](../exposure_gaps/README.md#repeat-measurements) counted samples behind a published profile. This check asks what the plates themselves showed. Even when they agree, they share the same experiment.

## What changed across all three searches?

We recovered **162 readings for 61 drug and disease comparisons**, covering 57 distinct medicines. That gave us two concentrations to inspect for 45 of the 711 unresolved comparisons. Every one still lacked a repeat at one or both levels. No pair met the gene target twice, even when we allowed a single plate. Using ParticleGAN’s version of the disease pattern reached the same conclusion. These measurements all came from the same study. We still need evidence of benefit in people.

[Each medicine](review.csv) · [Individual results for open comparisons](open_levels.csv) · [Earlier pairs](original.csv) · [Planned tests](plans.csv) · [How often readings agreed](agreement.csv) · [Plan before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/blob/2cf280c2a7a541440a57af9bec63a886e3051f02/research/treatment/individual_wells/PLAN.md) · [Reproduction](REPLAY.md)
