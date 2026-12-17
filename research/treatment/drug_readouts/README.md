# Could any ranking spot a warning for bone formation?

**All 22 rankings missed both warnings in their first five picks.** A drug could look good on bone breakdown while also slowing formation.

![None of the four methods found either of two warning signals in its first five picks.](../../../docs/drug-readouts.svg)

Of 48 compounds, two had a clear drop in alkaline phosphatase per unit DNA, a marker of bone formation. AGK2 was at 63% of control and scriptaid at 64%. Two other compounds had no reported formation reading. These missing values remain open.

Both combinations chose the same five compounds. The version using ParticleGAN ranked scriptaid 35th and AGK2 38th. For bromosporine, the formation marker was above control, yet the metabolic signal fell below 70% at least once. Lower cell number or altered metabolism could explain that second measurement. Treating the formation result as an all-clear would be misleading.

Even a perfect ranking of two warnings would fall short of our five-warning minimum. Requiring a nearby RNA measurement left 37 compounds, still with both warnings. The combined rankings missed both again.

**What changes now?** One of the five picks, bromosporine, raised a separate concern about cell activity. Measure both formation and cell health before advancing a compound.

## How we compared the same compounds

The tissue score measures similarity to the average gene change after denosumab in centrifuged bone samples. We flagged formation when the full day 14 reading range was at most 70% of control. A metabolic reading under 70% at either visit is recorded separately. The 3 µM RNA reference is an anchor from the earlier screen. We cannot assume the same active exposure in the formation study.

We matched drug identities across the [RNA study](../lincs/README.md) and the [CellGemma comparison](../cell_state/README.md). Each method could pick five different compounds from the same 48. The chemical models had to predict each of the 33 chemical families without training on its results. We gave an equal vote to the gene score and to a ranking built from chemistry and Google CellGemma. Only the source of cell profiles changed between the two combinations. One used measured cells, the other [ParticleGAN 0.18.1](../current_v17/RELEASE.md) models fitted separately to the two groups.

These outcomes were already public and familiar from earlier work. The [new plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/83241ba7fecd6811e239a70f043f6137e409d9e8) and [new rankings](https://github.com/difflabai/osteoporosis-perturb-gan/commit/e59608456a48b378932c42648bb98b5760a5f362) were committed before scoring them together. The results show how each method would have done. A new test on other compounds is needed before changing how we select drugs.

Check [why the missing results matter](../morphology/README.md) and [the different response to denosumab](../tissue_check/README.md).

[Bone formation study](https://doi.org/10.1038/s41598-018-34511-7) · [All rankings](rankings.csv.gz) · [First ten picks and measurements](slots.csv.gz) · [Results](results.csv) · [Uncertainty](intervals.csv) · [Reproduce](REPLAY.md)
