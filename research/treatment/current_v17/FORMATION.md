# We found a blind spot in the bone model

**We still haven’t found a new treatment.** The first screen picked the drug with more new spine fractures in both [trials](COMPARATORS.md). When we trained ParticleGAN on cells that **build** bone, it picked teriparatide both times. We knew the results when we made the change. A simple average made exactly the same picks.

| Which cells did we use? | Against risedronate | Against alendronate |
|---|---|---|
| Cells that break down bone | Risedronate | Alendronate |
| Cells that form bone | Teriparatide | Teriparatide |
| Both, given equal weight | Risedronate | Alendronate |
| Fewer new spine fractures on scans | Teriparatide | Teriparatide |

**The practical lesson is to keep both cell types separate.** We also need evidence that a drug actually changes what those cells do. Choosing the tissue that gives the right answer after reading a trial would overstate what we can predict. The [trial results and harms](COMPARATORS.md) still stand. None of these tests measures repair of lost bone.

## Did the model recognize an actual drug response?

We looked for changes in bone tissue that matched the direction of a blood marker of formation. In the [denosumab study](../biopsy/DENOSUMAB.md) that marker fell at three months. In the [estradiol study](../biopsy/ESTRADIOL.md) it rose at three weeks. We asked how often a woman on treatment had a lower bone RNA score in the first study or a higher one in the second, compared with a woman in the control group. **50% is chance.**

![Denosumab. ParticleGAN using all shared genes got 52 percent of pairs in order. Using six genes it got 93 percent, compared with 92 percent using measured weights. For estradiol those numbers were 50, 60 and 61 percent.](../../../docs/formation.svg)

| How we scored each biopsy | Denosumab · 15 women vs 15 | Estradiol · 20 women vs 19 |
|---|---:|---:|
| ParticleGAN, all shared genes | 118/225 · 52% | 191/380 · 50% |
| Original eight markers | 197/225 · 88% | 185/380 · 49% |
| Six markers in common | 199/225 · 88% | 184/380 · 48% |
| Six, weighted by measured change as cells mature | 207/225 · 92% | 233/380 · 61% |
| Six, weighted by ParticleGAN | 209/225 · 93% | 229/380 · 60% |

There were **30 and 39 women**, respectively. Each appears in multiple pairs. We resampled women, keeping groups separate. The blood results apply to groups and cannot label an individual biopsy. The studies used different treatments, time points and participants. This table cannot compare how well the medicines prevent fractures.

* **The broad score failed.** Its 95% intervals were 31–73% and 32–69%. The change in the average score pointed the wrong way for estradiol. A second fraction of the same denosumab biopsies gave 101/225. A control trained with half the stages exchanged managed 72% on estradiol alone (unadjusted shuffle P = 0.020). With many scores and a miss on the second denosumab fraction we would not promote that result. [All scores](formation/biopsy/metrics.csv) · [Paired differences](formation/biopsy/paired.csv)
* **Missing genes did not explain the gap.** SP7 and IBSP were missing from the training panel. Even without them the plain six-marker average beat the broad score by 36 percentage points on denosumab (95% interval 18 to 56). The original study helped identify markers, so this is a favorable comparison for them. [Coverage](formation/biopsy/symbols.csv) · [Earlier marker check](../tissue_check/README.md)
* **Narrowing the list helped.** The follow-up ParticleGAN score used the same six genes and their learned directions. Its 95% intervals were 81–100% and 42–77%. Against direct weights the differences were +0.9 points (0 to 3.6) and −1.1 points (−3.2 to 0). Both methods beat the equal-weight average on the estradiol point estimate, but uncertainty included chance. Dropping COL1A1 brought the denosumab result down to 76%. [All omissions and both scales](formation/coverage/metrics.csv) · [Differences](formation/coverage/paired.csv) · [Weights](formation/coverage/weights.csv)

## Could we trust those six genes in new samples?

**No.** In [another study of denosumab](https://pubmed.ncbi.nlm.nih.gov/38378678/), six people had biopsies of the same bone lesion before and after six months. They had **fibrous dysplasia**, a different condition. The study found more mature bone tissue in lesions after treatment. We asked whether the six-gene score would increase. It did so in **one of six**, with either ParticleGAN or measured weights. On a separate check, markers of bone breakdown fell in **all six**.

The broad model rose in five of six. So did a six-gene control trained with exchanged labels. The broad model’s mean change had a 95% interval of −0.09 to +1.23. We cannot switch scores based on which one works here. All twelve samples matched across two public count files using 19,005 genes outside the tested panels. The six-gene model still got one of six on both other count scales. The tissue mix and disease differ, and there was no untreated group. This challenges transfer of the reading. It adds no osteoporosis patients or fracture results. [Matching](formation/paired_lesions/pairs.csv) · [Within-person changes](formation/paired_lesions/scores.csv) · [All checks](formation/paired_lesions/summary.csv)

## Why did changing cells change both drug choices?

Both original picks act at the same target, FDPS. Teriparatide acts through [PTH1R](https://pubmed.ncbi.nlm.nih.gov/23354087/). We compared the size of each target’s RNA change with the changes at 13,241 genes shared by both cell types. A high percentile means a large change.

| ParticleGAN profile | PTH1R | FDPS |
|---|---:|---:|
| Cells forming bone | 98th | 52nd |
| Cells breaking down bone | 3rd | 93rd |
| Average of those percentiles | 51st | 73rd |

As bone-forming cells matured, PTH1R increased in **20 of 20** people left out of training and **4 of 5** in a separate study. We required all five at day 14. All five agreed at day 7. Only CTSK passed our direction rule across both studies. CALCR and SOST had no training measurement. The direction of a change alone cannot tell us which drug to use. [Targets](formation/targets.csv) · [Individual changes](formation/genes.csv.gz) · [Choices](formation/choices.csv)

A further study supplied **nine specimen series** with uncertain linkage between people. PTH1R rose in nine at day 7, seven at day 14 and eight at day 21. Six had a day 28 reading and all six rose. At day 21 we saw increases in five of the six series with no recorded batch change and six of seven after excluding two with potentially overlapping donors. Yet the PTH1R change exceeded the FDPS change in only **five of nine**. All three healthy specimens passed that comparison, one of three in each of the other two groups. [Details by specimen and day](formation/timecourse/targets.csv) · [Checks by source](formation/timecourse/directions.csv)

## Did learning the profile help?

We held out four people at a time and refit every step of the training pipeline on the others. ParticleGAN 0.19.0 used the [same training settings](LABELS.md), two random seeds and both stages in each update. We replayed all 40 fits and restored the final generators. In the table, 1 means the predicted and measured changes point in exactly the same direction across genes, 0 means no alignment. Each external result uses the average over the five training folds.

| Data | Measured | Compressed | ParticleGAN |
|---|---:|---:|---:|
| 8 training people, day 21 | 0.827 | 0.827 | 0.824 |
| 12 training people, day 21 | 0.834 | 0.834 | 0.831 |
| 16 training people, day 21 | 0.836 | 0.836 | 0.834 |
| 5 outside donors, day 14 | 0.260 | 0.260 | 0.270 |
| 9 outside specimen series, day 21 | 0.253 | 0.253 | 0.248 |

The difference against the direct average was −0.0024 in held-out people (95% interval −0.0068 to +0.0018). The training sets overlap. Exchanging the stage labels for half the training people dropped the model score to −0.054. ParticleGAN beat both alternatives on four of five outside donors and just one of nine further specimen series. Its estimates of **how much** genes changed were less accurate than predicting no change in both outside studies. The measurement scales differ. [Learning curves](formation/metrics.csv) · [Paired intervals](formation/paired.csv) · [Outside study](formation/timecourse/summary.csv)

**What could change the decision?** Test whether a model trained on bone-forming cells can flag an actual loss of bone-forming activity when a drug is present. Compare it with the [earlier drug screen](CONTEXT.md), measured weights and chemistry alone on the same compounds at comparable levels. Check cell health separately. A better lab check would still need evidence on fractures, function, exposure and harms.

[Study plans, data and replay instructions](FORMATION_REPLAY.md) · [Back to the search](https://difflabai.github.io/osteoporosis-perturb-gan/)
