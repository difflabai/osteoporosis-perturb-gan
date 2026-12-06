# Goal for osteoporosis research

Find interventions that prevent fragility fractures and preserve mobility and everyday independence with acceptable harms. Specify which treatment decision each analysis can change. Keep the unit of evidence explicit. A predicted RNA shift, measured resorption in human cells, bone mineral density, and fractures in people answer different questions. To claim recovery from established damage, measure the deficit before treatment and compare subsequent recovery against the untreated course.

Write the candidate set, baselines and advancement rule before inspecting outcomes. Split people across folds and hold out entire interventions in drug-response studies. Retain negative comparisons, input hashes, trained weights and individual predictions. Compare a frozen drug shortlist with the simplest evidence-based list at the same retest budget. Start with the current decisions in [STATUS.md](STATUS.md).

Use [RESEARCH.md](RESEARCH.md) for the cross-project treatment report. Follow the [shared research format](research/PROTOCOL.md) when adding candidates or comparing a new ranking rule.

For new patient-outcome attempts, use `research/patient_outcomes/reproduce.py` and its [pinned ALZ Unified v17 configuration](research/patient_outcomes/formulation.json). The [clinical report](research/patient_outcomes/README.md) documents the fitting, scoring and replay paths.

Register new treatment fit groups in `research/fit_groups.txt` and run `python -B research/verify_formulation.py --check-pypi` to verify the current release, installed sources and saved fits against the ALZ formulation.
