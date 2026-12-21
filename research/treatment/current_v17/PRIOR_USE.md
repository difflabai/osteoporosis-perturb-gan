# Does giving medicines their own five places help?

**Every one of the five picks changed the target reading. All five failed the comparison test.** Four also failed a cell health check. The only complete pass, cortisone acetate, ranked eighth. We would set it aside because its label lists osteoporosis and vertebral compression fractures.

![None of the five choices passed. Equal weights found the only pass, cortisone acetate, which carries a fracture warning.](../../../docs/prior-use.svg)

## What separated the compounds?

| Later lab check | Our five | All 12 |
|---|---:|---:|
| [Bone target reading changed](https://pubchem.ncbi.nlm.nih.gov/bioassay/624132) | 5 | 12 |
| [Comparison test stayed clear](https://pubchem.ncbi.nlm.nih.gov/bioassay/624133) | 0 | 3 |
| [Cell health test stayed clear](https://pubchem.ncbi.nlm.nih.gov/bioassay/624134) | 1 | 3 |
| **All three** | **0** | **1** |

Only lovastatin among the five cleared the cell health check. A change in a comparison test could mean the compound affects how the test works. Among these 12 the target alone cannot distinguish a single one. We need to predict the two controls and then check whether bone actually gets stronger.

**Cortisone acetate** changed the first signal by 89.9% and 86.7%. Both reached the cutoff, but the first screen provided only two of the four planned readings. It passes the [two-reading revision](RECHECK.md). In the later test its half-response was at **28.29 µM**. We have no matched unbound exposure in human bone for this form. Blood measures of cortisol or cortisone cannot supply it. The [fracture warning](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cc158d11-f356-4696-8b73-5d2681dcbcf2) weighs against using this signal to choose a treatment.

We matched cortisone acetate, niclosamide and terfenadine by full structure to another [bone formation study](../formation_library/README.md). None appeared on the reported shortlist. Individual results were missing, so none gets a negative grade for that. The relevant outcomes would be durable bone strength and fewer fractures with tolerable harms.

**Availability check.** We found literal product listings for lovastatin, cortisone acetate and terconazole in our US or Canadian extracts. All three fit into five places. With one later pass we could never show an advantage of two, even with perfect choices.

## Did ParticleGAN improve the choices?

Equal weighting found cortisone acetate, as did training with the answers shuffled. The difference against equal weights was −1 pass, with a paired 95% interval from −3 to 0. Even a perfect list would just tie the best comparator.

Both seeds improved from eight to ten passes in 20 training choices. The final five matched the starting five exactly. A quarter, half and all of the training data each gave zero passes on the reserved compounds. Restricting the earlier search to these same compounds would have found one pass. That earlier search could use other candidates’ families during training.

## How we checked

1. We [previously found](ATTAINABLE.md) that some promising lab results could never rank high enough. We set aside **12 compounds from 12 chemical families** before retraining. We kept 7 earlier matches and added 5 through [ChEMBL and DrugCentral](prior_use/candidates.csv). Eligible records can include experimental or withdrawn substances. A literal listing only covers the products and countries searched. [Correcting the structure import](PRIOR_IDENTITY.md) prevented ambiguous chemical matches.
2. We kept 3 other relatives out. On 1,461 training compounds from 845 families, we rebuilt [16 scores](COMPONENT_PLAN.md) with each training group held out in turn. We used [ParticleGAN 0.19.1](RELEASE.md) to propose combinations of those scores, beginning with 24 strong rules and repeating the search for four rounds. We compared **five choices per method** in one reserved list. The two model seeds give a stability check. They add no laboratory observations.
3. The study is retrospective. We already knew earlier results. We [saved the lists](https://github.com/difflabai/osteoporosis-perturb-gan/commit/a4b7d67c3e4b3703fa474e0cac6bd384f4fef544) before joining the reserved grades in this comparison. Our [rule](PRIOR_USE_PLAN.md) required two extra passes over every comparison, no loss of successful families and a gain robust to uncertainty and missing outcomes. We resampled whole chemical families 10,000 times, comparing each pair on the same draws. The intervals describe selection within this panel. They do not measure treatment effects.

[All ranks and results](prior_use/results.csv) · [Tests by step](prior_use/checks.csv) · [Other measurements](prior_use/context.csv) · [All 48 rules](prior_use/pairs.csv) · [Learning curves](prior_use/curves.csv) · [Reproduce](PRIOR_REPLAY.md)
