# Could the new bone model catch a warning before testing a drug?

**The new model missed both warnings in its first ten choices.** They came 30th and 32nd out of 37. A ranking based on chemistry also missed both in ten. We would still test cells that build bone.

![The model reached the first low formation reading at rank 30. Four genes picked both warnings but the result depended on one gene.](../../../docs/cell-context.svg)

We wanted to flag a **drop in a marker of bone formation**. The [other laboratory](../wider_tests/README.md) measured alkaline phosphatase per unit of DNA after 14 days. We counted a warning when the upper end of the reading was at most 70% of control. Two results were uncertain. We tracked low cell activity separately. A normal marker reading cannot rule out harm.

**Our first five** were Pyroxamide, Bromosporine, GSK-J4 (hydrochloride), Trichostatin A and 5-Azacytidine. [Check individual results, identity and exposure](context/choices.csv).

**AGK2 and scriptaid** had readings of about 63% and 64% of control. The earlier four-gene score found both in its first five. [Removing CTSK left it with neither](../wider_tests/README.md). It was one of several secondary comparisons. The new ranking put bromosporine second. Its separate cell activity reading was just 65% on day 14.

Azacitidine came fifth. A preserved marker in one test does not clear the [conflicting growth readings](../quality/README.md). For this drug we would still need less bone breakdown with formation and cell health preserved at relevant exposure.

## Could we have picked better tests?

We ranked **37 compounds from 27 chemical families** that also had drug RNA data near the test level. Of these, 2 met the target, 2 were unresolved and 6 had a separate warning. The four-gene score is an earlier secondary comparison. A hit here is a reason for caution. These results were already public. We recorded [the rule](https://github.com/difflabai/osteoporosis-perturb-gan/blob/6ba3450aabcc91d48ef161133233806c1566ed05/research/treatment/current_v17/CONTEXT_PLAN.md) and then [the predictions](https://github.com/difflabai/osteoporosis-perturb-gan/tree/baddaf87211f16a6438edf637e5c199c1022b3a7/research/treatment/current_v17/context) before scoring this new run.

| Ranking | Target in 5 | Unknown in 5 | Warnings in 5 | Target in 10 | Average precision |
|---|---:|---:|---:|---:|---:|
| ParticleGAN → CellGemma | 0 | 0 | 1 | 0 | 0.0489 |
| Direct average → CellGemma | 0 | 0 | 1 | 0 | 0.0479 |
| Average in eight dimensions → CellGemma | 0 | 0 | 1 | 0 | 0.0479 |
| Earlier ParticleGAN combination | 0 | 0 | 1 | 0 | 0.0474 |
| Earlier measured combination | 0 | 0 | 1 | 0 | 0.0474 |
| Chemistry | 0 | 0 | 1 | 0 | 0.0471 |
| Three similar compounds | 0 | 0 | 2 | 0 | 0.0491 |

Average precision gives more credit to targets found early in the whole list, omitting unknown outcomes. Our model and the simpler eight-dimensional average shared **5 of five picks**. The direct average shared 5. The improvement in average precision over the simpler eight-dimensional average was 0.0010 (95% interval 0.0000 to 0.0069). 8,728 of 10,000 paired resamples of chemical families could be scored. Predictions stayed fixed. [The rule to justify another test](context/decision.csv) did not pass.

- **More training data.** At a quarter, half and all available families, average precision was 0.0475, 0.0533, 0.0489. Full training started with 72 compounds in 66 families. Each prediction excluded its own family, leaving at least 72 compounds. The tests came from another study.
- **Stricter identity checks.** 0 targets and 0 unknown in five from 36 compounds.
- **Drop the RNA requirement.** The new CellGemma and chemistry ranking alone found 0 targets and 0 unknown in five from 79 compounds. There were 3 targets and 5 unresolved in that larger set.

[All 31 comparisons and training sizes](context/results.csv) · [Paired differences](context/intervals.csv) · [How far the rankings moved](context/changes.csv)

## Did the new model actually change CellGemma's input?

ParticleGAN learned the difference between [day 9 and day 0](LABELS.md) in cells that break down bone. Eight people contributed day 9 samples and five contributed baseline samples. We kept the denosumab tissue comparison fixed. We learned the link to the formation marker in a separate study and tested it on a different set of compounds. This asks the prediction to carry across both laboratories and cell types.

We used [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) with Unified v21, both labels in each update, three training folds and two seeds. We took the difference between the two groups after 3,000 updates. We also computed the difference without ParticleGAN, both directly and after compressing cells to the same eight coordinates. Each difference was added to a shared reference. The same conversion turned each profile into a ranked gene list for Google CellGemma.

- Of 1,000 genes, 972 were in both the generated list and the compressed average. 31 were in exactly the same position. The direct average shared 971 genes, 28 in the same position.
- We ran [608 inputs](context/inference.json) through CellGemma E4B, including blanks. The drug-only portion was unchanged in 152 of 152 comparisons across the four inputs. After subtracting the matching blanks and reference response, median cosine similarity to the generated features was 0.991 for the compressed average and 0.991 for the direct average.
- We gave chemistry and CellGemma equal weight when predicting each laboratory reading. For the primary ranking, we averaged the percentile rank of that prediction with the existing tissue rank. The extra check changing the tissue score used 975 matching genes. [What we specified](CONTEXT_PLAN.md) · [What changed](context/input_genes.csv)

## Reproduce the comparison

Use the [screen environment](../wider_tests/REPLAY.md) and [release setup](RELEASE.md). Run here with one CPU thread per numerical library. The saved outputs support the ranking and outcome checks without a GPU.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset MKL_CBWR
python -B context_rank.py --check
python -B context_score.py --check
python -B context_chart.py --check
python -B -m unittest test_context
```

Use the two [osteoclast studies](RELEASE.md) in `DATA`. Here the second directory argument is unused. Set `CACHE` to the same folder. For the model check use the pinned [Google CellGemma snapshot](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) as `GEMMA`. The second command checks the prompts and saved features. For a fresh inference run append `--cache "$EMPTY_DIR"` with the recorded GPU environment and a fresh working directory for the cache.

```bash
python -B context_data.py "$DATA" "$CACHE" --check
python -B context_forward.py "$GEMMA" --check
```
