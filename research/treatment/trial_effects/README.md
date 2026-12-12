# Fracture prevention and bone density gave different kinds of evidence

[Every fixed contrast and serious event count](TRIALS.md) · [Treatment and population](populations.csv) · [Transfer across networks](../transfer/README.md)

**All eight comparisons met their specified criterion.** Three tested new vertebral fractures and five tested bone density. A rule that picked at random would have had the same hit count as every model. This trial set cannot validate a ranking or identify which medicine is best for an individual.

## Which findings bear directly on fractures?

- In [1,199 men with primary or hypogonadism-associated osteoporosis](https://doi.org/10.1056/NEJMoa1204061), zoledronic acid given intravenously at baseline and month 12 reduced new vertebral fractures on imaging over two years. Among men with evaluable imaging, the rates were 1.6% versus 4.9%, about **33 fewer per 1,000**. The published relative risk was 0.33 [0.16, 0.70]. Serious events occurred in 149/588 versus 154/611. Clinical vertebral fractures were rare, one versus three. This evidence supports prevention in the studied group. It cannot show repair of a prior fracture.
- In [postmenopausal women with osteoporosis](https://doi.org/10.1056/NEJMoa0809493), new vertebral fractures occurred in 86/3,702 with denosumab and 264/3,691 with placebo over three years. Hip fractures occurred in 26/3,902 versus 43/3,906, hazard ratio 0.60 [0.37, 0.97]. A separate treatment decision concerns continuity. The [UK NOGG guideline](https://www.nogg.org.uk/full-guideline/section-6-pharmacological-treatment-options) warns about vertebral fracture risk after interruption and describes renal and calcium considerations for antiresorptives.
- [FRAME](https://pubmed.ncbi.nlm.nih.gov/27641143/) found fewer new vertebral fractures by month 12 with romosozumab, 0.5% versus 1.8%. The [nonvertebral comparison](secondary.csv) was uncertain, hazard ratio 0.75 [0.53, 1.05]. Both arms then switched to denosumab. Cardiovascular history matters when evaluating this option under [NOGG guidance](https://www.nogg.org.uk/full-guideline/section-6-pharmacological-treatment-options).

The populations, entry risk, radiographic follow-up, endpoints and exposure periods differ. Do not rank treatments by these percentages across trials.

## Where the models could mislead

The target ranking chose denosumab, odanacatib and three inhibitors of FDPS. The measured comparison gave the same choices. Among four small molecules, the generated RNA ranking chose zoledronic and risedronic acids. All three individual seeds gave two hits because every molecule passed. Forty-nine of 54 generated outputs including blanks hit the 1,024-token cap.

The [linked networks](../transfer/README.md) put **odanacatib first**. Its [trial in men](https://clinicaltrials.gov/study/NCT01120600?tab=results) found a favorable lumbar density difference of 5.59 percentage points [4.48, 6.70] after 24 months. Serious events were 24/146 in each group. In [LOFT](https://pubmed.ncbi.nlm.nih.gov/31676222/), a much larger trial in postmenopausal women, fractures fell but stroke risk increased. There were 136 strokes among 8,043 receiving odanacatib versus 104 among 8,028 receiving placebo, hazard ratio 1.32 [1.02, 1.70]. That trade-off makes the density result an especially poor guide to prioritization.

The [risedronate study in men](https://pubmed.ncbi.nlm.nih.gov/19049326/) improved lumbar density. The two-year [fracture estimate](secondary.csv) remained imprecise, relative risk 0.688 [0.245, 1.932]. The five density trials cannot supply missing fracture evidence on their own. Future tests need negative as well as positive controls and enough exposure to reveal uncommon harms.

## What was fixed and what was added later?

[Check the arm labels and probability fields](https://github.com/difflabai/copd-perturb-gan/blob/17ac1a0/research/treatment/trial_effects/FIELDS.md) alongside the [osteoporosis records](field_audit.csv). The audit did not change any verdict.

The [target list](https://github.com/difflabai/osteoporosis-perturb-gan/blob/7d59fe2/research/rounds/2026-12-12-placebo/picks.json) and [molecule list](https://github.com/difflabai/osteoporosis-perturb-gan/blob/7d59fe2/research/rounds/2026-12-12-placebo-molecules/picks.json) were committed before we downloaded the results sections. This was a retrospective comparison on public data, with prior knowledge of some studies. No new treatment assignments took place. The trials were selected from records with posted results. That can favor reported work. Approval, market access and clinical phase do not count as evidence of efficacy.

The [extra outcomes](secondary.csv) were selected after opening the trial results to put the primary observations in context. The order of the arms in our summaries is active then placebo. The estimates and P fields in the secondary table retain the source convention, including one-sided tests, differing time periods and, in some cases, placebo minus active. Blank entries mean no matching analysis recorded here. Do not treat these descriptive comparisons as a new set of independent positive trials. See the source before interpreting a secondary endpoint.

[Review decisions](adjudicated.csv) · [All rankings](credits.csv) · [Performance](retrieval.csv) · [Gain bounds](comparisons.csv) · [Eligibility for a further test](checks.csv) · [Sensitivity to generation seed](seed_checks.csv) · [Replay](REPLAY.md)
