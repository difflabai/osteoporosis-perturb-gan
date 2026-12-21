# Can changing how we write a molecule change which drug we pick?

**Yes. Vitamin K1 went from first to last among four. Zoledronic acid took its place on the shortlist.** We did not change either drug. We changed only how we wrote the chemical structures. The only drug picked all three times was odanacatib, which [increased stroke risk](https://pubmed.ncbi.nlm.nih.gov/31676222/). We would not use this model to choose a treatment.

![Three ways to write four molecules. Vitamin K1 ranked first, fourth and second. Zoledronic acid ranked third, second and fourth. Only odanacatib stayed in the top two.](../../../docs/notation.svg)

Using more precise arithmetic [didn’t fix the dose comparison](PRECISION.md). The same drug still changed rank.

## What changed?

Google’s CellGemma reads a line of text describing each drug and a profile of bone cells. We used the same [ParticleGAN 0.19.1 profiles](RELEASE.md), name and concentration. The three descriptions of each compound took up the same number of input tokens. We ran **36 prompts twice**, including the blank controls. Repeating any prompt gave exactly the same prediction. Rewriting it could move every drug on the list.

* **Zoledronic acid** reduced new spine fractures on imaging in [a trial in men](https://pubmed.ncbi.nlm.nih.gov/23113482/). It ranked third with the usual text, second with A and fourth with B. Even when we changed its text alone it moved between second and fourth.
* **Vitamin K1** had no usable count for our [chosen fracture test](SECOND_GENE.md). With all the other drugs held fixed, it moved between first and third. Rewriting the whole list moved it as far as fourth. We leave the missing result unknown.
* **Risedronate** entered the top two only when we averaged the two rewrites. It missed our chosen trial test. That one comparison cannot tell us whether it works in other settings.

## Could we fix it by averaging?

We averaged the predicted changes in gene activity before scoring. The three-way average gave the original two choices. Removing the usual text brought in risedronate. Using each drug’s worst rank left **three drugs tied for the second slot**. The tie-break selected vitamin K1. None of these checks reliably recovered both fracture signals.

Using measured cells directly produced the same change of membership with A. A compressed profile consistently picked odanacatib and vitamin K1, still missing zoledronic acid. In this small comparison **ranking by trial size** found both signals. A separate two-drug check on another endpoint had no successful choice. We used the same labels throughout. No new patients were added.

## Can we prevent this error?

A database can describe the same molecule starting from a different atom. Before calling CellGemma, [the new input check](notation_normalize.py) converts equivalent descriptions to a fixed form using RDKit 2025.09.6. It requires a separately verified reference and a full matching InChIKey, including stereochemistry. A salt, different charge, changed stereochemistry or unverified structure is not silently substituted. Supply the verified name and concentration separately. Do not use the check to collapse prodrugs, metabolites or distinct products.

We rebuilt all **48** input templates from the three spellings across all four profiles. [Every normalized input matched its original hash](notation/normalized.csv). The original inputs were already standardized. This gives us repeatable comparisons when we import the same drug from different sources. It does not make the model recognize equivalent molecules on its own. An identical prompt is not independent evidence.

## How to check the result

The [plan](NOTATION_PLAN.md), [three versions per molecule](notation/panel.csv) and [frozen orders](https://github.com/difflabai/osteoporosis-perturb-gan/blob/fa624b423f17fbf0473a75387ce63541ea6a49e7/research/treatment/current_v17/notation/order.csv) describe the comparison. The test uses previously graded studies. We never chose a spelling because of its clinical result. [Every change](notation/swaps.csv) · [Individual ranks](notation/ranges.csv) · [All methods](notation/summary.csv) · [Safety flags and missing outcomes](notation/picks.csv) · [Differences allowing for unknowns](notation/paired.csv)

Use the [verified environment](RELEASE.md) and the frozen [CellGemma comparison](SECOND_GENE_PLAN.md). From this directory, run the archive checks with one thread per numerical library.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B notation_panel.py --check
python -B notation_normalize.py --check
python -B notation_infer.py --check
python -B notation_rank.py --check
python -B notation_eval.py --check
python -B -m unittest test_notation
```

To repeat inference, supply the pinned local snapshot as the positional argument to the panel, normalization and inference commands. Add `--wheel "$W"` to the panel and inference commands. Use the [recorded numerical setup](notation/predictions.json) for exact agreement. The 1 µM comparison holds concentration fixed. It says nothing about exposure in patients.
