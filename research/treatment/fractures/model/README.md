# Can osteoclast RNA add information beyond density and chemistry?

The [comparison plan](../PROTOCOL.md) fixes the clinical endpoints, molecule groups and tests. The [panel](panel.csv) contains twelve organic parents validated against PubChem. Nine contribute to development. The additional three are tiludronic, etidronic and clodronic acid. The nominal 100 nM concentration matches our [earlier comparison](../../bisphosphonate/README.md). Differences in exposure, mechanism and treatment regimen make this an intentionally demanding control for prediction across drugs. The prompts do not model patient exposure.

We use the unchanged Google CellGemma E4B snapshot, ALZ sampler and Tahoe decoder, [two osteoclast profiles](../../current_v17/README.md) and the [full reconstructed directions](../../current_v17/FULL_RNA.md). A batch has 12 active and two blank prompts. Repeats change the order and seed. We subtract the average blank vector, compute a mean for each drug within each profile, project onto the negative maturation direction and average across profiles. Model seeds are technical repeats. All genes available in both spaces enter each comparison. [Input fingerprints](inputs.csv) · [Sampling plan](prompts.csv)

## What did the model distinguish?

The [84 outputs](draw_qc.csv) include 72 drug responses and 12 blanks. Of these, 57 drug and 11 blank sequences reached the 8,192-token limit. Centered [same-drug retrieval](retrieval.csv) across seeds succeeded 19/36 times on day nine and 14/36 on the second profile, above a uniform reference of 1/12. The other control failed. Alendronic acid and tiludronic acid exceeded the distance between two blank predictions in only three of six runs each. The prespecified minimum was four for every drug. In total 50 of 72 responses exceeded the blank distance. Recognizing a molecule does not validate its effect on bone resorption.

The [trial comparison](../FOLLOWUP.md) gave higher primary vertebral error after adding the joint score, including every profile and seed omission. The [forecasts](../model_forecast.csv) were committed before checking the selected validation ratios. [Projections](projections.csv) · [Consensus and omission checks](scores.csv)

## Replay

Use the [parent packages](../../requirements.txt). Set `NEURON` and `AIRWAY` to checkouts of [the Alzheimer’s branch](https://github.com/difflabai/alz-perturb-gan/pull/166) and [the COPD branch](https://github.com/difflabai/copd-perturb-gan/pull/120). Follow the [sampling dependencies](../../genistein/model/README.md) for the model snapshot. The cache path is outside git. The planning command checks the sealed inputs without consuming the held outcomes.

```sh
python -B compounds.py "$CLIN/pc"
python -B score_panel.py "$NEURON" "$AIRWAY" --plan
python -B -m unittest test_panel
```

To generate missing batches on a GPU use `python -B score_panel.py "$NEURON" "$AIRWAY" --generate --device cuda:1 --write`. Existing batches must match the sealed prompts before reuse. Once all draws are in place, omit the extra flags to check the decoded scores on CPU.
