# When should we question an apparent effect in bone cells?

Of the 17 compounds with unusually low activity in bone cells, **13 also raised a warning in neurons**. The five warnings ParticleGAN caught were all in this group. It missed the four seen only in bone cells. An inexpensive screen based on an existing cell count caught seven warnings, including two confined to bone cells.

![In 20 picks ParticleGAN caught five bone warnings, all seen in another tissue. Cell counts at 3.33 µM found seven, including two seen only in bone cells.](../../../docs/three-checks.svg)

## What changes for the drug search?

**Check living cells alongside any promising bone result.** Mitoxantrone lowered the bone reading by 87% and 88%, with two very low neuron energy scores (−4.94 and −4.50). Albendazole lowered it by 73% and 66%. In another lab the neuron survival readings were 25% and 47% of control, respectively. A weak signal could reflect fewer cells. Before interpreting a marker change, measure direct counts and net mineral deposition at a plausible active exposure. None of these tests measures fracture prevention.

## Where the three screens agree

We matched the same **774 chemical structures** across three screens. Matching does not guarantee identical salts, exposure or uptake. Warnings were fixed [before comparing the models](THREE_PLAN.md). An alert means a low lab reading for that compound in that assay. It cannot establish harm or benefit in patients.

| What triggered an alert | Any alert in this tissue | Only in this tissue | Also in at least one other |
|---|---:|---:|---:|
| Airway growth below −1.96 in either donor, 5 µM | 30 | 24 | 6 |
| Bone cell ATP inhibition above 30% in any well, 2.5 µM | 17 | 4 | 13 |
| Neuron ATP below −1 in either repeat, 5 µM | 86 | 69 | 17 |

In all, 114 compounds had a warning. Only two had all three. ATP is a marker of cell energy. In the original tests, 24 of the 30 airway warnings appeared in both donors. Only 21 of the 86 neuron warnings appeared on both measurements from the same donor. Four bone warnings had readings on both sides of the cutoff. Only 352 of 774 compounds had multiple bone readings. See the [overlaps](three/overlap.csv) and [individual values](three/observations.csv.gz).

**A separate survival check.** We could match 529 compounds to [another neuron experiment at 2 µM](https://pubmed.ncbi.nlm.nih.gov/29166618/). The original rule flags survival below 90% of control. After seeing the data we also looked at very low readings, below half of control. We cannot tell whether adding the neuron warning improves on the bone warning alone because no bone-only case had this separate measurement.

| Earlier warnings | With a survival test / all | Below 90% | Below 50% |
|---|---:|---:|---:|
| Bone and neuron | 8 / 13 | 8 | 8 |
| Bone alone of these two | 0 / 4 | — | — |
| Neuron alone of these two | 45 / 73 | 26 | 1 |
| Neither bone nor neuron | 476 / 684 | 297 | 1 |

Five of those eight come from one family. Another two belong together. Six of eight had both tau scores below −2. The compounds in that table were observed in one donor in the [separate assay](https://github.com/difflabai/alz-perturb-gan/blob/c58765002dbaa3d74895475fc6099e3128ec64ee/research/treatment/current_v17/AMYLOID.md). We need an independent check in unrelated compounds before using this pattern to exclude anything.

## Did the combined model help?

**No clear advantage.** We asked each rule to choose five compounds from each of four groups, keeping entire chemical families out of fitting. The goal here was finding warnings, so a higher number means the rule found more potential problems. Energy production fell in bone cells at 2.5 µM. With 20 picks a random list would find 0.46 on average. ParticleGAN found **5**. It needed at least two extra warnings and a gain that held up to resampling against every [required alternative](THREE_FIT_PLAN.md).

| How we chose 20 | Found | Only here | Families found | Extra found by ParticleGAN, 95% range |
|---|---:|---:|---:|---:|
| Two other tests, regression | 4 | 0 | 3 | -2 to 4 |
| All inputs, regression | 2 | 0 | 2 | 0 to 8 |
| Starting rule | 3 | 0 | 2 | 0 to 5 |
| **ParticleGAN** | 5 | 0 | 4 | — |
| Optimize pairs instead | 5 | 1 | 4 | -2 to 4 |
| Without the two other tests | 6 | 1 | 4 | -2 to 1 |
| Without CellGemma | 4 | 1 | 3 | 0 to 4 |
| Without generated cell states | 6 | 1 | 5 | -2 to 3 |
| Without images, RNA and counts | 6 | 1 | 5 | -3 to 4 |
| Other tests only | 6 | 0 | 3 | -2 to 4 |
| CellGemma only | 2 | 1 | 2 | 0 to 8 |
| Shuffle training outcomes | 1 | 0 | 1 | 0 to 8 |
| New random proposals | 5 | 0 | 4 | 0 to 2 |
| Small changes to good rules | 5 | 0 | 4 | 0 to 4 |
| Cell count at 3.33 µM | 7 | 2 | 5 | -3 to 0 |
| Cell count at 10 µM | 6 | 1 | 4 | -2 to 1 |

Ranges use 10,000 resamples of families inside each group with the predictions held fixed. They describe variation in this panel, excluding uncertainty from fitting. Negative differences favor the comparison. The two count rows are separate comparisons. Each uses a different concentration in an unrelated cell line (A549). The 3.33 µM and 10 µM inputs each cover 311 compounds. Their 20 picks all had measurements. RNA covered 708 and images covered 516. Missing inputs got a neutral rank. The [full results](three/results.csv.gz) include availability alone and ties at the last slot. The count rules had ties at the cutoff in three and two groups, respectively. ParticleGAN had 0. All ties used the same structure key order.

## What we checked in the models

* **What was new.** We expanded the earlier three-screen match from 587 to 774. Of 345 families, one includes 204 structures. With that family removed we found 5 warnings in 20, with stricter identities 5 and in the earlier set 5. We rebuilt the lists from fixed scores for these [subsets](three/subsets.csv). All outcomes were already public. This is a retrospective development test.
* **Connected networks.** CellGemma received the same compound text with each tissue’s measured, compressed and ParticleGAN-generated inputs, plus a reference. We checked 12,400 inputs across the three projects, reusing 3,048 exact matches and computing 9,352 new ones. At 5 µM, all 774 drug prefixes and the blank [agreed](three/prefix.json) before the tissue information. Results from the target assay were kept out of that compound’s predictors. Its other two tissue measurements were available by design.
* **Search.** [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0), Unified v21, learned from the best 24 of 64 starting rules with 16 inputs. For each of two seeds it proposed 24 new mixtures after 1,200 steps. We kept the starting rule if none improved on it. At full training, proposals won 8 of eight training comparisons. The two seeds separately found 5 and 5 warnings. The combined model found 6, 5 and 5 as we increased training families from a quarter to half to all. There were no warnings in one 158-compound training subset at a quarter. Both seeds used equal weights there. We completed 94 fits. Ordering across families was correct in 74.3% of eligible pairs. Rank correlation with the continuous reading oriented toward risk was 0.137.
* **Audit.** Inspect [predictions before grading](https://github.com/difflabai/osteoporosis-perturb-gan/blob/9b6c47bad540a19baa5a2fd5ed9c49cf9a86fdb3/research/treatment/current_v17/three/lock.json), [chosen compounds](three/picked.csv.gz), [training runs](three/training.csv), [weights](three/weights.csv), [comparisons](three/tests.csv) and the [decision](three/decision.json). The results for the other tissues use the same split. [Airway results](https://github.com/difflabai/copd-perturb-gan/blob/61d258a50ad9399e11a69737c188124dd20e1fef/research/treatment/current_v17/three/tests.csv) · [Neuron results](https://github.com/difflabai/alz-perturb-gan/blob/c58765002dbaa3d74895475fc6099e3128ec64ee/research/treatment/current_v17/three/tests.csv).

<details><summary>Reproduce the results</summary>

Use these three repositories at their corresponding revisions. Set LUNG, BONE and NEURON to their absolute checkout paths. The linked revisions contain the code, fitted choices and raw numbers. Use the [model instructions](CONTEXT.md) for the CellGemma snapshot.

* [copd 61d258a5](https://github.com/difflabai/copd-perturb-gan/blob/61d258a50ad9399e11a69737c188124dd20e1fef/research/treatment/current_v17/three/lock.json)
* [osteo b50bfea8](https://github.com/difflabai/osteoporosis-perturb-gan/blob/b50bfea8e7dda6d129d663652431330166c0764b/research/treatment/current_v17/three/lock.json)
* [alz c5876500](https://github.com/difflabai/alz-perturb-gan/blob/c58765002dbaa3d74895475fc6099e3128ec64ee/research/treatment/current_v17/three/lock.json)

From research/treatment/current_v17 in each checkout, with the Python environment used for [the first readings](FIRST.md), run

```sh
export PYTHONPATH=..:../trial_effects
python three_base.py --check
python three_net.py "$GEMMA" --check
python three_read.py --validate --check
python three_fit.py --check
python three_eval.py --check
python three_chart.py --check
python -m unittest test_three test_three_fit test_three_chart
```

The default replay uses the saved vectors and proposals. To run model inference use three_net.py with the snapshot, --cache pointing to a private working directory and --check. Use --refit with three_fit.py to train proposals again. Inspect the [plan](THREE_PLAN.md) for the data sources and the outcome-free change to group allocation.

</details>
