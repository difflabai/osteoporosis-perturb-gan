# How to reproduce the other cell tests

This is a retrospective comparison. The [rules](PLAN.md), [crosswalk](mapping.csv) and any new lists were committed in [139de826f](https://github.com/difflabai/osteoporosis-perturb-gan/commit/139de826fea159bd229ae718836a7b0368355c55) before joining the results. Some earlier model work used the same data. A new comparison of existing labels cannot be counted as fresh evidence of generalization.

## Where the data come from

[Responses](../morphology/responses.csv) and [plot readings](../morphology/training.csv) supply the joint screen. [doses.csv](doses.csv) records concentrations transcribed from the 20 examples on pages 7 and 8 of the [supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC6215020.1/41598_2018_34511_MOESM1_ESM.pdf#page=7), SHA-256 `8fc3227926ae8fe3db05714784c615f6bd17e80e359b5fa4ff1cedff2056abcd`. These examples were selected for their results. Do not apply a common concentration to the rest of the screen. The [other study](../cell_state/observed.csv) measured the marker alone. A marker without cell health data cannot count as a joint pass.

We match the full parent InChIKey. The name alone is insufficient. See [mapping.csv](mapping.csv) for entries kept apart and [cells.csv](cells.csv) for the readings. One compound can appear in several panels or at several levels. The [unique product rows](lookup.csv) count each accepted ingredient once in this project. The [panel totals](counts.csv) should not be added together.

## Interpret the comparisons

* [comparison.csv](comparison.csv) uses the [product blood estimates](../plasma_review/current.csv) and [other compound estimates](../wider_plates/drugs.csv.gz). We check the smaller and larger positive estimates separately. An upper bound alone can rule out a concentration but cannot put one in range. Nominal culture concentrations and free blood peaks are different quantities. These checks do not show how much drug reaches the tissue, for how long, or whether it is safe.
* Find the closest gene concentration within a factor of 1.25. Show the closest repeated one separately. A blank means the comparison is unavailable. Keep gene and cell outcomes separate. There is no imputation. Read [the plate analysis](../individual_wells/README.md) for the comparisons to controls.
* [benchmarks.csv](benchmarks.csv) gives the denominator for each planned comparison. [eligible.csv](eligible.csv) reports prior use in RNA or tau work. Only four products qualified. The code skips the ten-place comparison. No models are refitted.

## Run offline

From this directory, use Python 3, RDKit 2025.09.6 and NumPy 1.26.4. The original external files above are optional for checking the transcription.

```sh
sha256sum -c --quiet SHA256SUMS
python3 -B register.py
python3 -B measured.py
python3 -B link_cells.py
python3 -B rank_cells.py
python3 -B lookup.py
python3 -B -m unittest test_cells
(cd ../../.. && python3 -B research/build.py --check && python3 -B research/test_charts.py)
```

By default the scripts compare the calculated outputs with the saved files. The five table scripts accept `--write` for an intentional rebuild. Preserve the original registration if changing the rule. The site builder renders the chart and links through [publish.py](publish.py). [Results](README.md)
