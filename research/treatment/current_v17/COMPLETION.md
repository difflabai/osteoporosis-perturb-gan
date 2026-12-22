# Did the fracture benefit come with more people leaving?

**Fewer people on teriparatide had a new spine fracture on scans than on either comparison drug.** More people on teriparatide left because of adverse events in both studies. The gaps were too uncertain to tell how often this would happen again.

**Our clearest missed warning involved abaloparatide.** It beat placebo on new spine fractures. About four more people per 100 left because of an adverse event. Both our earlier screen and our model missed this difference.

![Adverse-event exits per 100. For teriparatide we estimate 1.2 more than risedronate and 5.6 more than alendronate. Against placebo, abaloparatide had 4.35 more and romosozumab had virtually no difference.](../../../docs/completion.svg)

[Counts and intervals](completion/chart.csv) · [What our model picked](COMPARATORS.md) · [Check all 25 trials](completion/review_queue.csv)

## Where did teriparatide help?

| Comparison | New spine fracture | Left for an adverse event | Extra exits per 100 (95% interval) |
| --- | --- | --- | --- |
| [Against risedronate over two years](https://clinicaltrials.gov/study/NCT01709110?tab=results) | 28/516 vs 64/533 | 56/683 vs 48/683 | +1.17 (−1.67 to +4.02) |
| [Against alendronate over three years](https://clinicaltrials.gov/study/NCT00051558?tab=results) | 3/173 vs 13/169 | 30/214 vs 18/214 | +5.61 (−0.42 to +11.70) |

The first number is always teriparatide. Only people with usable images contribute to the fracture comparison. A fracture on a scan can be painless. These results cannot tell us how many people remained mobile or regained lost function.

**VERO** compared a daily injection with a weekly tablet in postmenopausal women with severe osteoporosis. More participants on teriparatide had serious events in the registry (138/683 vs 117/683). That prompted our review. The [European study record](https://www.clinicaltrialsregister.eu/ctr-search/trial/2012-000123-41/results) separates nonfatal adverse-event exits from deaths (14 vs 6 exits). In the [treated population](https://careaccess.com.br/assets/pdfs/Effects-of-Teriparatide-and-Risedronate-on-New-Fractures.pdf#page=9), 67/680 versus 48/680 stopped treatment because of an adverse event. The paper reports 15 versus seven fatal outcomes, all judged unrelated to treatment. Stopping doses and leaving the study can give different totals.

**Long-term glucocorticoid use.** In the [other trial](https://pubmed.ncbi.nlm.nih.gov/19877063/), the fracture result was secondary. Elevated blood calcium before a dose was more frequent on teriparatide (21% vs 7%). The registry lacked complete safety denominators. Both comparisons need closer attention to harms even if the exit differences prove small.

**Where the model went wrong.** Cells that break down bone pointed to risedronate and alendronate. Changing to [cells that form bone](FORMATION.md) switched both picks to teriparatide. We knew the fracture results by then. A simple average made the same switch. Neither trial can rule out two extra exits per 100 on teriparatide.

## Two more fracture trials

* **Abaloparatide.** In [ACTIVE](https://clinicaltrials.gov/study/NCT01343004?tab=results), postmenopausal women received 80 micrograms or placebo for 18 months. New spine fractures occurred in 4/690 versus 30/711. Serious events affected 80/822 versus 90/820. Yet [89/824 versus 53/821 left for adverse events](https://www.panoramaortho.com/wp-content/uploads/2017/09/JAMA-Abaloparatide-ACTIVE-Miller-et-al-FINAL.pdf#page=5). That is **4.35 more per 100** (1.64 to 7.09). The excess is clear, although the interval includes differences below our two-point cutoff.
* **Romosozumab.** In [FRAME](https://clinicaltrials.gov/study/NCT01575834?tab=results) the 12-month spine fracture rates were 0.5% versus 1.8%. We used the [study diagram](https://access.archive-ouverte.unige.ch/access/metadata/a5e2bd69-33f6-4553-ada2-10b46f66dd88/download#page=7) to count exits before both groups switched to denosumab. There were 39/3,589 versus 39/3,591, a difference near zero (−0.49 to +0.49 per 100). Our [separate cardiovascular concern](everyday/harms.csv) remains.

## Does the weekly tablet help?

We found no clear evidence that more people finished on weekly risedronate after breakfast. Over two years, [37/307 left for adverse events versus 28/308](https://clinicaltrials.gov/study/NCT00541658?tab=results) on daily tablets before breakfast. Putting weekly first gives 2.96 more per 100 (−1.94 to +7.90).

**A correction to our earlier record.** We followed a registry label that said 52 weeks for 32 vs 31 serious-event cases. Those counts match the [two-year report](https://pmc.ncbi.nlm.nih.gov/articles/PMC3536960/#Tab1). The [one-year report](https://pmc.ncbi.nlm.nih.gov/articles/PMC3249191/#Tab2) counted 20 vs 22. One daily participant never received treatment, leaving 307 per group in the safety analysis. The [fracture comparison](RESPONDERS.md) remains uncertain.

## Could the model recover the missing results?

**No.** We found 18 registry comparisons and recovered two more from published diagrams. Neither our earlier flag nor the model caught the excess exits in ACTIVE. Given the serious-event difference alone, ParticleGAN estimated **1.25 fewer** exits per 100 on abaloparatide. The diagram showed **4.35 more**. For FRAME the model estimated 0.47 more.

Only seven registry trials had both measures for the model test. Its average error was 1.66 people per 100. Predicting no difference gave 1.51. None of these seven had two extra exits, so this test could not establish that the model spots large differences.

**What would change the decision?** Measure painful fractures, continued treatment, daily activity and adverse-event exits in the same people, including those without repeat scans. Keep the two patient populations separate.

[All results and gaps](COMPLETION_NUMBERS.md) · [Rules, sources and replay](COMPLETION_METHODS.md)
