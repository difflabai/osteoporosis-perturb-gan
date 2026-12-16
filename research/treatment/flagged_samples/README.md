# Could we use samples the lab rejected?

**We checked 78 samples the lab had flagged. Including them would let us compare three more medicines. None would meet the gene target twice.** All 180 usable bone readings paired with flagged samples fell short in the estimated blood range. That leaves no positive results to learn to recognize in this group.

The lab marked some measurements as unreliable because the counts varied too much. We took every sample with only that flag and asked two questions. Would we find anything new by counting it? Could we at least use it to predict which result would repeat?

## Would any medicine move up?

**Capivasertib, glipizide and indomethacin** would each gain a second concentration if we accepted rejected samples. Every such pair missed. These medicines remain unresolved.

**Secnidazole** already had six levels in our individual sample review. The flagged samples would add another six. None of the twelve averages cleared the gene target, even when we included the rejected samples.

The reliability test has a different problem. None of the 180 in-range readings on usable plates passed the gene threshold. We can estimate prediction errors here, but there is no successful example to test whether a model can find one. At higher levels, selumetinib, mirdametinib and tirbanibulin each crossed the threshold once. The experiment used a leukemia cell line. We would need to see less breakdown of bone without impairing its formation at a realistic exposure before reconsidering a medicine.

## What if we counted them all?

| Search | Already had two levels to inspect | Extra comparisons if we ignore the flag | Met the gene target twice |
|---|---:|---:|---:|
| COPD | 31 | 23 | 0 |
| Osteoporosis | 14 | 3 | 0 |
| Alzheimer’s | 0 | 0 | 0 |

The 45 previous comparisons each lacked a repeat. The extra 26 would require counting a rejected plate as evidence. Pooling all 574 flagged readings in range with usable readings still yielded **zero pairs** over the threshold. The same held with ParticleGAN’s reconstructed disease patterns. Of the 71 pairs only 18 had reassuring growth data at both levels, 3 raised a concern and 50 lacked enough growth data. All 711 original questions stay open.

[Each unresolved comparison](impact.csv) · [Which levels changed](open.csv) · [Every selected pair](pairs.csv) · [Totals](impact_summary.csv)

## Do the flags still help us make a prediction?

**At higher concentrations they carry some information. At levels we might reach in blood we couldn't rely on them.** We used medicines excluded from training and checked the predictions against other lab plates. We compared errors with always predicting the training average. A smaller error is better.

| Method | Lung, all 1,575 levels | Lung, 520 in range | Bone, all 563 levels | Bone, 180 in range |
|---|---:|---:|---:|---:|
| Take the flagged reading as is | 34% worse | 46% worse | 28% worse | 56% worse |
| Combine models without generated inputs | 11% better | 2% better | 18% better | 7% worse |
| Combine all 16 estimates | 11% better | 2% better | 18% better | 7% worse |
| ParticleGAN diagnostic, seed 22 | 6% better | 1% worse | 13% better | Under 1% worse |
| ParticleGAN diagnostic, seed 251 | 6% better | 5% better | 5% better | Under 1% better |

The combined model used gene readings, their quality, chemical structure and CellGemma. Its improvement across all levels was larger than we would expect from sampling different drug families alone. Within range, the uncertainty includes both improvement and worsening. A simple model using only the concentration and technical details did about as well there. These are **relative changes in mean squared error**, not estimates of health benefits.

**ParticleGAN 0.18.1 did not win.** Both full runs stopped with numerical errors. Recomputing the failed operations in higher precision let us finish both runs, separately marked as diagnostics. The better run found one of two above-target lung readings in its ten in-range picks. CellGemma also found that one. Neither method had enough positive observations to establish reliable selection. [What failed and what we changed](REPLAY.md#numerical-check)

[Plan before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/blob/a29a7fbc7841b5629dbbb8ee1a74b50ee6053aa2/research/treatment/flagged_samples/PLAN.md) · [Locked lists](https://github.com/difflabai/osteoporosis-perturb-gan/tree/09bc47a03082e2b7c51633314914f9133f61ef6a/research/treatment/flagged_samples) · [All model results](performance.csv) · [Family intervals](intervals.csv.gz) · [Replay](REPLAY.md)
