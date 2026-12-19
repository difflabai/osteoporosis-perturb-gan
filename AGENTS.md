# Goal for osteoporosis research

Find interventions that prevent fragility fractures and preserve mobility and everyday independence with acceptable harms. Specify which treatment decision each analysis can change. Keep the unit of evidence explicit. A predicted RNA shift, measured resorption in human cells, bone mineral density, and fractures in people answer different questions. To claim recovery from established damage, measure the deficit before treatment and compare subsequent recovery against the untreated course.

Write the candidate set, baselines and advancement rule before inspecting outcomes. Split people across folds and hold out entire interventions in drug-response studies. Retain negative comparisons, input hashes, trained weights and individual predictions. Compare a frozen drug shortlist with the simplest evidence-based list at the same retest budget. Start with the current decisions in [STATUS.md](STATUS.md).

Use [RESEARCH.md](RESEARCH.md) for the cross-project treatment report. Follow the [shared research format](research/PROTOCOL.md) when adding candidates or comparing a new ranking rule.

## Treatment work

Start with [the current treatment decisions](research/treatment/README.md). Keep each iteration tied to a named intervention, a relevant exposure and the functional observation that would change the decision. Use the saved disease models and CellGemma where their endpoints apply. Compare with a measured baseline and report control failures alongside apparent hits. Keep clinical forecasting and literature review secondary to the actual treatment question.

Use `scripts/train_particlegan.py` for the [current training comparison](research/treatment/current_v17/RELEASE.md#run-the-current-training-comparison). It gives both groups equal space in each update and passes labels on every draw.

For new ParticleGAN inference, check the latest stable release (0.19.0 on 19 December 2026) and select the ALZ `unified_v17` formulation explicitly when using its checkpoints. Preserve the training version for historical reproduction. The [earlier PR index](research/treatment/previous.csv) preserves the experimental history. Start new independent reviews from `main`.
