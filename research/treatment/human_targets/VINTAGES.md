# Which drug leads survive a check of the disease label?

12 December 2026. Apply the [same two-release check](https://github.com/difflabai/copd-perturb-gan/blob/db510b8/research/treatment/human_targets/VINTAGES.md) to [this target universe](PROTOCOL.md), with fixed selections and the same 0.5 and 0.8 thresholds. September outcomes are known. The two releases reuse evidence. No new ranking or efficacy claim.

## What survived in both releases?

We fixed the rules in commit `c410918`. All 872 names in the [original model universe](two_releases.csv.gz) still match. Under the [narrow definition](scope.csv), 5 genes qualified in September, 5 in December and 5 in both at 0.5. At 0.8, 2 survived in both. **Every shared 0.5 hit reused at least one study.** The [December sources](december_sources.csv.gz) provide a check on the database join. They do not supply independent replication.

Among the [original 20 selections per rule](fixed_lists.csv), 1 of the first ParticleGAN selections passed the narrow 0.5 threshold twice. In the second round, ParticleGAN plus genetics retained 4, measured RNA plus genetics 4 and genetics alone 5. The second round used September scores in selection. These are descriptive counts. The [drug trace](trace.csv) checks the full eligible universe without requiring a top-20 slot. Drugs, indications and approval flags refer to September throughout.

### Why SPP1 stays a research question

[What happened when we checked actual erosion](cells/README.md)

DKK1, SPP1, TNFSF11, CYP19A1 and NCAM1 qualified both times. Only SPP1 and NCAM1 met 0.8 in both releases. Three SPP1 source studies repeat across the two releases. The [original screen](README.md) found SPP1 using the simple measured mean too. The [expression comparison](../current_v17/FULL_RNA.md) shows a large difference during osteoclast maturation (measured +5.27 and separate ParticleGAN +5.32 in the original model units). It cannot say which action would preserve bone in a person with low density.

The only eligible genes with an approval flag in this group, TNFSF11 and CYP19A1, already have clinical records under the disease ID. An oncology drug and its effects on bone can appear in these data too. Neither an association nor a trial record establishes that a treatment prevents a fracture. The [mechanism table](trace.csv) is intentionally empty. Keep [erosion and viable cell signal](../ffar4/model/README.md) together when evaluating the separate functional leads.

[Shared replay in COPD PR 120](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/human_targets/REPLAY.md) · [Study records, flags and effects in September](source_traits.csv.gz) · [All model predictions](combined.csv.gz)
