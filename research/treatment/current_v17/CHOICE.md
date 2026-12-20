# Why did more training leave the shortlist nearly unchanged?

**The 768 proposals brought one new compound into contention. It did not pass.** We followed every set of weights the model proposed in our [four-round test](ITERATION.md). The starting rules already had a way to reach 22 compounds with a documented pass. ParticleGAN picked 6 in its final 20.

![The starting search reached 140 compounds. ParticleGAN proposals took that to 141. Both sets contained 22 passes.](../../../docs/choice.svg)

Here a pass required a bone target response with clear comparison and cell health tests. A pass cannot establish fracture prevention. [See the treatment question and supporting trials](EVERYDAY.md).

## What held us back?

1. **The inputs limited who could get picked.** Of 100 compounds known to pass, 39 had at least five competitors in their group with strictly higher values on every one of our 16 inputs. No weighted average with all weights nonnegative could put them in the top five. Including ties decided by the earlier key raised this exclusion count to 40. No two compounds in a group had identical inputs. The remaining compounds are only possibilities. [What we counted](choice/range.csv)
2. **The model proposed different weights that often made the same choice.** The 768 proposals contained 754 distinct weight vectors counted within groups, but produced only 79 different sets of five. Only 32 sets differed from every starting set. The new sets mostly rearranged familiar compounds. [Changes by round](choice/rounds.csv)
3. **Training success did not identify the strongest lists.** If we used the held answers to choose one starting rule in each group, we could get 11 passes. Adding the ParticleGAN proposals kept that number at 11. Restricting that hindsight exercise to rules tied for the most training passes left at most 6. Our actual rule got 6, all 20 outcomes known. Only hindsight can tell us which rule would have done best in each group.

A control failure can undo an encouraging result on the bone target. The simpler rule that considered the weakest of the individual predictions found nine passes. Resolving a tie in training differently would not have reached that result.

## Which alternatives broadened the search?

Each group had 64 starting rules, then 192 proposals for each method. Each rule named five compounds. A **new compound** never appeared on a starting list for that group. The final column scores only the five picks per group from the winning rules. The other columns use the union across attempts, so their counts can exceed 20.

| Method | Distinct sets of five | New compounds | New with a pass | New unclear | Final passes / 20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Starting rules | 136 | 0 | 0 | 0 | 6 |
| ParticleGAN with feedback | 79 | 1 | 0 | 0 | 6 |
| ParticleGAN, fixed examples | 92 | 0 | 0 | 0 | 6 |
| Random weights | 155 | 9 | 2 | 0 | 6 |
| Local changes | 143 | 3 | 0 | 0 | 5 |
| Fitted Gaussian | 75 | 1 | 0 | 0 | 5 |

## Could a small implementation change explain the result?

* **Ranking the inputs.** Among 23,616 single-channel scores, 22 exceeded the largest training value. Converting raw scores to ranks against the training compounds joined some values into ties. The last available slot spanned a tie in 13 of 64 lists after the conversion and 0 before. 11 lists changed membership, replacing 11 positions. Across 320 positions, including repeat appearances of the same compound, passes changed from 61 to 59. [All 16 inputs by group](choice/transform.csv)
* **Restricting the weights.** Converting raw proposals to nonnegative weights summing to one changed the chosen set in 115 of 768 attempts. This is worth testing separately. A different set need not be better.
* **Averaging.** The two final seeds found 6 and 6 passes in 20. In 3 of four groups the two winners chose the same five. In all four groups averaging the weights yielded the same five as at least one winner. [Individual seeds, final rule and shuffled labels](choice/graded.csv)
* **Missing results.** With every unresolved pick credited, the result could reach 6 of 20. With none credited, it stays at 6. The extra choices brought no new confirmed passes. We did not count repeated selections or generated weights as new experiments.

<details><summary>Reproduce the audit</summary>

We knew the [earlier findings](ITERATION.md). This diagnosis uses exactly the original held families, proposals from [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0), no local repair, and the original full-data training labels. Each group has separate families and a fixed key order. We reconstructed each search, verified every winning prediction and recorded all proposed lists before summarizing them. The controls match proposal budgets. The two ParticleGAN searches share the first round. The four groups are the units used for the hindsight calculations. Only training data determined real choices. This audit cannot give a new estimate of clinical efficacy.

[Plan](CHOICE_PLAN.md) · [Locked lists](https://github.com/difflabai/osteoporosis-perturb-gan/tree/fa6284b903f0c980dbefa74eb4b2a02b5e492994/research/treatment/current_v17/choice) · [Breakdown by group](choice/diagnosis.csv) · [Zero-based compound indices in saved key order](recheck/keys.csv.gz) · [Uncertainty for the actual rule](iteration/tests.csv)

Use [the same environment and three repositories](RECHECK_REPLAY.md) and run from this folder.

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES="" PYTHONHASHSEED=0
python -B choice_replay.py --check
python -B choice_eval.py --check
python -B choice_chart.py --check
python -B -m unittest test_choice
```

</details>
