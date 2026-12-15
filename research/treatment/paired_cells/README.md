# Can other cells tell us which measurements to make for osteoporosis?

**No reliable shortcut emerged.** We checked 138 medicines with known results in THP1 leukemia cells. Other cells missed both medicines that changed gene activity enough at two levels.

**2 of our 22 planned comparisons** had readings near both levels in at least three other cell lines. Across 17 matches, **none met the gene target twice**. We still need the measurements in THP1. A result in another cell type cannot rule a medicine in or out.

[See which medicines have matching data](missing.csv) · [See every decision](../bounds/current.csv) · [Return to the drug search](https://difflabai.github.io/osteoporosis-perturb-gan/)

## Did this help with bortezomib?

**No other cell line covered the missing lower reading.** Eight lines had pairs at higher concentrations. All eight missed the gene target and had a growth warning. They leave the question about the lower level open.

An [independent study of human cells](https://pubmed.ncbi.nlm.nih.gov/18575758/) found a change in a bone formation marker at low concentrations. The effect on cells that break down bone varied. That does not supply the missing gene measurement. [Safety and exposure matter](../bounds/README.md#which-drug-needs-the-least-new-data). This is a gap in our evidence, not a reason to use bortezomib for osteoporosis.

## What happened when we hid known answers?

We took medicines with two reliable gene readings and a single estimate of the highest free drug level in blood. We hid both readings in THP1 and checked the same medicine at similar levels in other cells. Each cell line contributed one result. We used the middle score across lines.

| What we could compare | Medicines |
| --- | ---: |
| Known pair with one blood estimate | 149 |
| At least one other cell line near both levels | 145 |
| Three or more other cell lines near both levels | 138 |
| Of these, met the gene target twice in THP1 | 2 |
| Of these, correctly flagged by other cells | 0 |

Pralatrexate and gemcitabine cleared the gene target twice in THP1. The other cells missed both. Both medicines also slowed growth. After excluding results from the same research projects, 21 medicines still had enough comparisons. This check found no new reason to rely on the shortcut.

## Where could more data help?

We had a single blood estimate for 123 unresolved medicines. For 24, we found two levels within that estimate in other cells. These levels can differ from the levels we picked for follow-up. We kept separate results for each cell line.

Of 302 drug and cell line pairs, 3 met the gene target twice. Only one also met the separate growth target at both levels. **Capivasertib cleared the gene and growth checks in one of 86 lines. The other 85 did not give the same result. No majority supported a follow-up.**

Neither of the two older releases included an in-range measurement for these gaps. The independent sci-Plex 3 study lacked THP1. Azacitidine’s blood estimates vary, so it was outside this single-estimate test. Removing the 10 µM ceiling on our archive did not add a single pair to these gaps. A useful follow-up would measure bone breakdown and formation together under a realistic exposure. This search does not show that any drug prevents fractures.

## How did the models do?

For 138 medicines from 126 chemical families, the average error in the weaker of two gene responses was 0.03745 using other cells and 0.03178 using a typical result from unrelated drugs. The 95% interval for the difference ran from 0.00234 to 0.00923. The typical result was more accurate here. A lower error is better. The [registered rule](PROTOCOL.md) also required enough positive cases to test whether a model could spot them.

For 52 of these medicines we had [earlier predictions](../levels/README.md) for both levels. We kept those predictions fixed. The ParticleGAN model combined other cells with chemical features, our assay networks and CellGemma. We also repeated the check using the disease pattern from ParticleGAN 0.18.1. Neither approach found a reliable positive pair.

| Same 52 medicines | Average error |
| --- | ---: |
| Middle score from other cells | 0.03485 |
| ParticleGAN | 0.02530 |
| Single method chosen during training | 0.02444 |
| Regression | 0.02411 |

The original repeat stopped at step 449. The reordered run was a sensitivity check and stays outside this table.

These are retrospective lab comparisons. They cannot establish safety or clinical benefit. The published drug decisions are unchanged.

[Fixed matches](https://github.com/difflabai/osteoporosis-perturb-gan/commit/42c277cbf5c3a9e0da96c3f2081289e40127a5a3) · [Measured and estimated scores](comparison.csv) · [All comparisons](performance.csv) · [How to reproduce this](REPLAY.md)
