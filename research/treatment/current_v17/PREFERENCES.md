# Can a different scoring rule pick a fracture treatment we would keep?

**Yes. Counting the size of the effect put zoledronic acid first.** The original rule had placed it third, outside our two places. The revised pair was zoledronic acid and risedronate. It dropped odanacatib, a drug discontinued after a stroke signal. ParticleGAN did not improve on that revised starting rule.

## Which result is useful?

In [men with osteoporosis](https://pubmed.ncbi.nlm.nih.gov/23113482/), about **three fewer in 100** had a new spine fracture visible on an X-ray over two years with zoledronic acid. The [other study in this screen](https://clinicaltrials.gov/study/NCT02589600?tab=results) looked at a broader fracture outcome in frailer people. A single count for all fractures cannot settle a question about new spine fractures.

**All six studies are in the [trial table](rank_transfer/trials.csv).** Only two drugs had a second trial. Risedronate missed our screen in [one](https://clinicaltrials.gov/study/NCT00619957?tab=results) and passed in [another](https://clinicaltrials.gov/study/NCT00869622?tab=results) without clearing our size screen. Vitamin K1 has [unresolved counts](RANK_TRANSFER.md). In [the odanacatib study](https://pubmed.ncbi.nlm.nih.gov/31676222/), 136 of 8,043 treated participants had strokes against 104 of 8,028 controls. We would keep it off the treatment list.

**Next decision.** Check the same two-year X-ray outcome on zoledronic acid across different populations. Count missing scans and treatment stops. It will take separate evidence to show people had less pain or kept moving independently.

## Did ParticleGAN add anything?

**It explored more choices.** We asked ParticleGAN to mix the same 16 scores from drug targets and CellGemma. Each run produced 24 proposals. The [earlier settings](RANK_TRANSFER.md) gave one distinct shortlist per completed run at 1,200 updates. The wider search gave **6 and 5**. We used two runs of each configuration and let the training data choose a winner.

7 of 48 new proposals included two favorable results. Small random changes to the starting examples did this 7 times and random proposals did it 9 times. **We could only identify those particular lists by seeing the answers.** Neither run chose one. The controller explored all six possible pairs. **Every pair with two favorable results included odanacatib.** Counting successes alone rewards a choice we would set aside. Averaging the six strongest proposals in each run put risedronate ahead of zoledronic acid. Both drugs also appeared in the revised starter.

| How we chose 2 of 4 | Favorable | Unclear | With a warning |
|---|---:|---:|---:|
| Best starting rule | 1 | 0 | 1 |
| ParticleGAN with the option to keep that start | 1 | 0 | 1 |
| Best new proposal per run, combined | 1 | 0 | 1 |
| Average ranks across all proposals | 0 | 1 | 0 |
| Vote across all proposals | 1 | 0 | 1 |
| Average ranks across the best six per run | 1 | 0 | 0 |
| Average ranks across the 24 starting examples | 1 | 0 | 1 |
| Largest trials | 2 | 0 | 1 |

One vote per drug from its largest eligible trial. 2 drugs met our [statistical test](RANK_TRANSFER_EVIDENCE.md) and 1 was unresolved. Warnings can overlap favorable results. They flag an imbalance in reported harms or departures for us to check. A missing report cannot clear a drug. We designed the voting tests after seeing the first results. All these methods reuse the same studies.

Using the size of the effects kept zoledronic acid first when we used only the largest trial for each training drug, capped the scores, removed generated tissue or fitted a simple line with shrinkage. **Even shuffled training values let the search find both statistical signals**, including odanacatib. There are just four test drugs.

[How to check our work](PREFERENCE_METHODS.md) · [Drug by drug](preferences/parents.csv) · [Every trial](rank_transfer/trials.csv) · [Individual rules](preferences/scores.csv) · [Votes and averages](preferences/group_scores.csv) · [Treatment report](../../../RESEARCH.md)
