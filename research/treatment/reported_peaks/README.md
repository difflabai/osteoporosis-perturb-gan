# Can we check any of the 168 medicines that lacked data?

**Three new comparisons and one repeat all missed the gene target.** We matched old lab tests to blood levels in individual studies. The strongest new comparison was for acalabrutinib.

![Study summaries covering two lab levels. Acalabrutinib 19 of 30, cobimetinib 12 of 55, tizanidine 2 of 2 and palbociclib 12 of 24.](../../../docs/study-peaks.svg)

[See the 9 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#peakgroup) · [Study groups](readings.csv) · [Lab results](levels.csv) · [What changed for each medicine](medicines.csv)

## Which three?

* **Acalabrutinib** gave the strongest new comparison. Nineteen of 30 group or visit summaries covered two lab tests. In a [group of 12 adults](https://clinicaltrials.gov/study/NCT02029443?tab=results), a mean peak of 1,950 ng/mL and [2.5% free](https://www.ema.europa.eu/en/documents/assessment-report/calquence-epar-public-assessment-report_en.pdf#page=33) give about 0.105 µM. That covers 0.0098 and 0.039 µM even if we halve the estimate. Only the second combined reading cleared the gene cutoff. None of the six individual plate readings did. The next higher reading at 0.156 µM was outside even the largest estimate here. We also lack a growth result at the two lower levels.
* **Cobimetinib** reached both levels in 12 of 55 summaries from three studies. Three more depended on the binding estimate. A [high group mean](https://clinicaltrials.gov/study/NCT00467779?tab=results) came from three people at an amount [above what the study found tolerable](https://pmc.ncbi.nlm.nih.gov/articles/PMC6863157/). We also found enough coverage in other groups. The gene test fell short.
* **Tizanidine** reached both levels on two days of [one study in healthy adults](https://clinicaltrials.gov/study/NCT01839279?tab=results). The 70 and 60 contributors could overlap. All selected concentrations had just one lab plate each. We could inspect the result but have no repeat at those levels.

**Palbociclib** was a repeat. Twelve of 24 summaries reached both levels, but we already had an [earlier comparison](../parent_levels/alternatives.csv). We counted the medicine once.

## Can we tell which model did better?

None of the three new medicines appeared on the 33 top-ten lists. The new results tell us about the drugs. They leave all 528 model comparisons unchanged. The earlier [conflict over cell growth](../README.md) still matters more to the treatment question.

## What counts as a comparison?

We looked for studies that reported how much of a medicine reached blood. For each group, we estimated how much was free to act. We asked whether even the lower estimate covered two lab concentrations at least twofold apart. We checked the gene response against the same two patterns, one from measured cells and one from ParticleGAN. Both use the same drug readings.

Of 168 incomplete cases, 94 had a peak lead in this search. After review we kept **169 group or visit summaries across 19 studies for 9 medicines**. People can appear more than once. 45 summaries covering 4 medicines gave a comparison. Every pair missed the gene target against both patterns. A separate calculation using individual wells gave 66 comparisons across six medicines and no passes.

**The main count hasn’t changed.** A peak in one group can answer a narrower lab question. It cannot erase lower measurements, demonstrate sustained exposure in the affected tissue or tell us whether a medicine helped people.

[Original question](PLAN.md) · [Counting rules](CRITERIA.md) · [Sources and checks](REPLAY.md) · [Back to the report](https://difflabai.github.io/osteoporosis-perturb-gan/)
