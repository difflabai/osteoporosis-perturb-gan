# Header check before the expression analysis

12 December 2026. After writing [the study plan](PROTOCOL.md) we checked the 17 matrix headers for a common feature set. We also checked parsing and the integer count format on one row. We have not compared expression or fit a model to expression in any treatment group.

**The number of features identifies all three labels exactly in these files.** We confirmed identical sets within each group, including when order is ignored. This could arise from retaining genes detected anywhere in a group-specific export. It cannot establish a sequencing batch effect. The supplement reports one sequencing run. There is no independent export within any group. A model using group-specific availability, including absent genes filled with zero, could learn the export instead of a patient difference.

Use all 19,316 common gene symbols to compute the library denominator and the primary profiles. Use all measured genes per file for the source cell quality and mitochondrial thresholds. Repeat that quality filtering on the common genes alone. Use a further comparison with a fixed downsample of at most 200 accepted cells per donor and the same 19,316-gene denominator. Select the minimum available cell count over all donors if fewer than 200, sample without replacement using seed 12505 in checksum order. These checks cannot separate biology from processing. Hold out single donors to illustrate the header shortcut. Do not call this an externally validated classifier. Check clinical group severity only at the aggregate level.

An apparently positive result would need a group-mixed, identically processed dataset before using it to prioritize a molecule. There is no way to estimate the performance after such a change using these files alone.
