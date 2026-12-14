# Would apremilast protect bone?

**Keep apremilast as a mechanistic comparison. The evidence does not justify an osteoporosis treatment claim.** The human marrow experiment had fewer cells overall. At the concentration closest to the estimated mean unbound plasma level, we found no corresponding reduction in a mouse cell line’s pit area. CellGemma and ParticleGAN made the same two choices as a simple measured reference. No condition met both cell-count requirements.

![Marrow cell numbers and mouse pit area, as percentages of their own controls.](counts.png)

[Share with investigators](share.md) · [Study rules](PROTOCOL.md) · [Exposure](EXPOSURE.md) · [Choices before digitization](https://github.com/difflabai/osteoporosis-perturb-gan/commit/93ab703) · [Exact readings](heights.csv)

## What the cell counts change

We reconstructed the group means in [Kragstrup et al., Figure 2a and b](https://pmc.ncbi.nlm.nih.gov/articles/PMC6391542/). The human marrow assay used a seven-day comparison, reported n = 6 with SD. The paper reports a 21%, 49% and 73% reduction in TRAP-positive cell counts for the three apremilast levels. Those reductions agree with the graph. Total cells fell even further.

| Condition, nominal µM | TRAP-positive vs control | Total vs control | TRAP ratio ÷ total ratio | Reading range |
|---|---:|---:|---:|---:|
| Apremilast 0.1 | 79% | 56% | 1.40 | 1.24–1.57 |
| Apremilast 1 | 51% | 38% | 1.34 | 1.15–1.57 |
| Apremilast 10 | 27% | 25% | 1.10 | 0.87–1.38 |
| Alendronate 10 | 6% | 7% | 0.83 | 0.36–1.83 |
| Sulfasalazine 30 | 75% | 67% | 1.12 | 1.00–1.26 |

We required a ratio ≤0.80 and ≥80% total cells remaining across the reading range. None retained 80%. Changing the ratio reduction threshold to 10% or 30% did not alter that conclusion. [Both figure resolutions](human.csv) gave the same decision. The very low alendronate counts make that ratio particularly unstable.

This is a **ratio of normalized group means**. A ratio above one does not establish that individual cells became more active. Differentiation, fusion, survival and the composition of the culture can all change counts. The calculation cannot recover paired effects or establish toxicity. A failed condition says little about the clinical effect of the same drug under other exposures. See the separate [fracture evidence](../trial_effects/README.md).

## Function, exposure and patients

* The [human plasma analysis](EXPOSURE.md) put mean unbound parent near 0.139 µM, peak 0.260 µM and predose 0.072 µM. Only the lowest of the three nominal marrow concentrations was below the mean. No free marrow or culture concentration is established here.
* In the [same publication](https://doi.org/10.1177/1759720X19828669), panel 2d shows **mouse RAW264.7** pit area at about 103%, 93% and 69% of control. The paper reports 22% inhibition at 10 µM, whereas our ratio of plotted means implies about 31% (reading range 26–35% reduction). Both put the appreciable change only at the highest level, roughly 72 times the unbound average. Keep the discrepancy open. No independent biological n was recovered for 2d.
* The nominal series in 2c and 2g was **0.111, 0.333 and 1 µM**. Human synovial-cell TRAP secretion was about 109%, 105% and 112% of the unit reference (n = 11). Human osteoblast mineralization was about 138%, 105% and 95% of DMSO (n = 5). The authors did not find a significant mineralization effect. Neither establishes fewer fractures. [Values and reading ranges](relative.csv)
* The 24-week, single-arm [EPos study, Table 2](https://link.springer.com/article/10.1186/s13075-026-03873-z) concerned 20 people with psoriasis at risk of psoriatic arthritis. Four of 18 had structural entheseal lesions at each time. Distal radius measurements were available for 16 at each time. Mean total volumetric density changed from 304.20 to 307.75 (+1.17%, reported p = 0.256) and estimated failure load from 2,332 to 2,353 (+0.91%, p = 0.438). These are changes in group means. The study lacks an untreated comparison and cannot identify a fracture effect. [Transcription](epos.csv)
* A [young mouse study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13781715/) supports further work on immune effects. [Other human cells](https://pubmed.ncbi.nlm.nih.gov/33788924/) suggest disease may matter. To reconsider this for osteoporosis, look for reduced erosion per viable mature human osteoclast with preserved formation at measured exposure in the relevant population. Separate direct effects from arthritis control. Weight loss, gastrointestinal and psychiatric risks matter in frail people.

## What the prediction missed

The primary model used [Google CellGemma E4B](https://huggingface.co/google/cellgemma-e4b), the two existing osteoclast profiles and the [separate 3,000-step ParticleGAN 0.18.0 maturation contrast](../biopsy/PROTOCOL.md) with [ALZ Unified v17](../formulation.json). The [locked rankings](model/order.csv) selected alendronate and sulfasalazine. The same pair appeared in four of five omission tests. Dropping the osteoclast-like profile changed the second choice. Of 48 active predictions, 39 hit the 8,192-token cap and only 18 exceeded the distance between two blanks. Matching an omitted seed to one of the three apremilast concentrations succeeded 6/6, 2/6 and 5/6 respectively. The middle dose failed the required 4/6. All 17 rules got zero qualifying conditions. This panel cannot identify a superior ranking rule. [Coverage](model/decoding.csv) · [Comparisons](performance.csv) · [Decision](decision.json)

**The maturation score can point in the wrong direction for mature cells.** In [Hong et al., Figures 2, 4 and 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11239147/), we used the wild-type mouse comparison only. Each number below is relative to that panel's vehicle. The score measures alignment with a direction opposite human maturation. Mouse CTX-I per osteoclast is a different outcome. Do not infer human bone harm from this comparison.

| Compound and nominal µM | Model score | Differentiation count | Mature count | CTX-I per cell |
|---|---:|---:|---:|---:|
| Forskolin 25 | +0.035 | 0.27 | — | 9.97 |
| Rolipram 0.1 | +0.016 | 1.26 | 1.25 | 2.80 |
| Roflumilast 0.1 | +0.051 | 1.56 | 1.30 | 5.60 |

For forskolin the abstract, results and Figure 2A support fewer osteoclasts. The caption describes an increase. We used the plotted values and preserved this conflict. The direction of every ≥20% change in this table survives independent ±2 pixel variation. The authors describe representative experiments, 2–3 male mice per individual experiment, 3–4 repeats per mouse and SEM. The small vehicle bars amplify fold changes. Independent studies and stages must stay separate.

## Reproduction

Read [the exposure and model setup](EXPOSURE.md#replay). The model prompts and raw draws are archived. To regenerate the study predictions in a separate tree with a suitable GPU, use `--generate --write` on the first command. Use Poppler's `pdfimages` for the primary article. Run from this directory.

```sh
python -B model/response.py "$NEURON" "$LUNG" "$CACHE"
python -B readings.py "$CACHE" --fetch
python -B epos.py "$CACHE" --fetch
python -B -m unittest discover
python -B plot.py
```

[Readings code](readings.py) checks source hashes. We manually marked bar centers and tops at native resolution in the page 8 PDF image and verified horizontal marks near each coordinate. The smaller journal JPEG provides a reading sensitivity on the same graph. In 2a, 2b and 2d the labeled control is the denominator. In 2c we used the unit tick given the study’s DMSO normalization, since no separate DMSO bar was drawn. In 2g the denominator is the labeled DMSO bar. We varied each bar height and reference independently by two pixels. These ranges exclude sampling uncertainty. They are not confidence intervals. No participant records were reconstructed.

The plot and numerical transcriptions adapt Kragstrup et al. (2019), Figure 2, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). [EPos extraction](epos.py) uses Simon et al. (2026), Table 2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived ratios, choices and interpretations are ours.
