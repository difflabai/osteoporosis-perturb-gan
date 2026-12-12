# The model repeated a genistein signal but missed the measured concentrations

**Do not use these scores to choose a concentration or prioritize a new indication.** A Google CellGemma E4B forecast identified its own concentration in another model run in 10 of 12 comparisons. Against measured RNA it identified **one of four**. Combining its tissue forecasts with ParticleGAN 0.18.0 directions did not clear the control checks for COPD, osteoporosis or Alzheimer’s.

![Nearest predicted concentrations for repeated model calls and four measured exposures](held.png)

## What the model saw

The [protocol](PROTOCOL.md) was fixed before generating either set of responses. We saved the [short forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/549bcca) and [long forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/6b2ddde) before scoring the treated profiles. The input for this calibration came from four vehicle arrays at 24 hours in one Ishikawa endometrial cancer cell line. The [sample labels](design.csv) and [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC4914796/) take precedence over the conflicting [GEO overview](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE71717). This is a transfer from a different assay. It tests concentration matching. It cannot test efficacy in tissue or people.

**Each column asks a different question.** In each seed column we used that seed as the query and the mean of the other two as the reference. The last column compares four measured responses, each averaged over four culture replicates, with the mean model output for every level. The first 12 comparisons use overlapping seeds. There is one four-level assay, with no independent biological replication of the model performance. Sharing the same source profile and subtraction of a common baseline may affect uncentered similarity. For matching we centered each gene over the four levels, which removes any shared response.

## What failed

| [24-hour comparison](match.csv) | Closest dose correct | Assignments at least as good as the true mapping, out of 24 |
| --- | ---: | ---: |
| Primary decoded output, 8,192 tokens | 1/4 | 9 |
| Signed token ranks, 8,192 tokens | 0/4 | 22 |
| Decoded output, 320 tokens | 1/4 | 17 |
| Signed token ranks, 320 tokens | 1/4 | 13 |

A pass required at least three correct and a unique best assignment. The correct assignment had a summed cosine of +0.00175 versus +0.03811 for the best alternative. Across 15,093 genes, even the mean uncentered cosine was smaller for matched levels (+0.00028) than reusing the 10 µM prediction for all four (+0.00693). These are directional similarities, with no dose conversion. [Every comparison](similarities.csv)

The assay itself was imperfectly repeatable. Treat the three ways to divide four replicates into two pairs as overlapping checks. At 24 hours the 12/34 and 14/23 partitions passed in both directions. The 13/24 partition failed. At 8 hours one partition passed in both directions. At 48 hours none did. The 24-hour model forecast also failed against these other time points. They do not provide extra independent calibration sets.

## Applying the predictions to the disease models

The tissue experiment is separate from the one-line calibration. We used the trained [ALZ formulation](../../formulation.json) across all three projects. Measured training contrasts and the joint ParticleGAN direction were required. Empirical and separate fits are also in the [complete ordering](extended/ordering.csv). The four tissue levels were 0.01, 0.05, 1 and 5 µM and have no matching measurements in this assay.

| [Long forecasts](extended/criteria.csv) | Internal matches | Matches at 50 nM | Main control result |
| --- | ---: | ---: | --- |
| Basal airway | 39/48 | 7/12 | Both rules put triciribine ahead of quercetin |
| Cortical neurons | 16/36 | 2/9 | Only the joint direction put saracatinib ahead of atorvastatin |
| Osteoclasts | 16/24 | 4/6 | Both controls were positive on the pooled comparison, but the result failed when either profile was omitted |

The airway and bone joint scores were positive at 50 nM but negative at 10 nM. The joint and direct neuronal scores were negative at both. The lower two levels were chosen for a comparison near reported circulating parent concentrations. They cannot establish free tissue exposure. [Leave-one-out checks](extended/sensitivity.csv) · [Every score](extended/individual.csv) · [Final decision](decision.csv)

Every long response had the corresponding short prefix, including blanks. **259 of 300** reached the longer cap, including 29 of 30 in the assay arm. Output truncation and the assay-specific decoder are substantial limitations. [Decoding audit](extended/draws.csv) · [Shareable methods note](share.md)

## Separate parent predictions

**No positive prediction from the three saved tau and ATP networks.** The [parent replay](assay.csv) scored eight molecules. Genistein and daidzein were new standardized parents. Their closest Tanimoto similarities among 1,516 training parents were 0.41 to luteolin and 0.48 to ipraflavone. Both predictions missed the prespecified assay threshold. This leaves the mechanism of any observed effect open.

| Parent | Worse predicted tau replicate, Z | Lower predicted ATP replicate, Z | Network margin | Three-neighbor margin |
| --- | ---: | ---: | ---: | ---: |
| Genistein | −0.345 | −0.064 | −1.655 | −2.635 |
| Daidzein | −0.378 | +0.273 | −1.622 | −2.138 |

Tau must fall below −2 and ATP must stay at or above −1 in the original [familial AD neuron comparison](https://github.com/difflabai/alz-perturb-gan/blob/aea3af9/paper_watch/drug_screen/README.md). Negative margin indicates a miss. The lower predicted ATP replicate is a viability proxy. Both predicted misses here were driven by tau. Both models also missed atorvastatin when its fold was excluded, despite an observed positive in the source assay. A separate [neurite result](https://github.com/difflabai/alz-perturb-gan/blob/aea3af9/research/treatment/current_v17/PROTOCOL.md) further limits the usefulness of that example. No prediction here measures response at the lower concentrations or preservation of cognition.

## Short predictions before opening treated assay data

**No disease panel passed.** In the [320-token sensitivity](short/criteria.csv), the decoder often recognized its own dose pattern on another draw. Every one of the [300 generations](short/draws.csv) reached the limit. Repeat matching at the same settings measures consistency only.

| Profile | Matched among four concentrations | Matched at 50 nM | Passed the known control checks in the full analysis |
| --- | ---: | ---: | --- |
| COPD basal | 38/48 | 7/12 | No |
| Alzheimer’s neuron | 32/36 | 8/9 | No |
| Osteoclast | 16/24 | 3/6 | No |

For example, the [direct osteoclast score](short/ordering.csv) was positive at 50 nM and negative at 10 nM. The direct neuronal score was negative at both concentrations. The direct basal score was positive at both, with daidzein ahead at 50 nM. The complete [pass rules](short/sensitivity.csv) also require robustness across omitted seeds and profiles. None of this warrants using genistein for a new indication.

## Dose check

We froze the [decision rule](PROTOCOL.md) at `f0f5a17`. The [30 prompt batches](prompts.csv) represent **ten expression profiles**, with eight conditions and two blanks in each of three seeds. The assay profile comes from four vehicle arrays in a single line. No exposed sample is in the input. All ten matrices contain ESR1 and ESR2. Neither symbol reaches the first thousand genes in the control or global prompt in any profile. [Coverage](coverage.csv) describes the input, not receptor activity or target engagement.

The panel uses [genistein](https://pubchem.ncbi.nlm.nih.gov/compound/5280961) and [daidzein](https://pubchem.ncbi.nlm.nih.gov/compound/5281708). [All compounds and concentrations](panel.csv) retain the parent SMILES and full InChIKey. Nominal concentrations in the experiment and predicted responses have no direct conversion to a dose in people.

## Replay

Use Python 3.11 and the [project environment](../../requirements.txt). Check out the [ALZ](https://github.com/difflabai/alz-perturb-gan/tree/206dee9) and [COPD](https://github.com/difflabai/copd-perturb-gan/tree/fa77e65) branches at those revisions. Use their repository roots as `NEURON` and `AIRWAY`. Download the [GEO matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE71nnn/GSE71717/matrix/GSE71717_series_matrix.txt.gz) to `SOURCE` and the [GPL570 annotation](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz) to `BONE_DATA`. The loader checks both hashes, the structure checkpoint and the [project inputs](inputs.csv).

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest test_dose
python -B prepare.py "$SOURCE" "$BONE_DATA" "$NEURON" "$AIRWAY"
python -B infer.py "$NEURON" "$AIRWAY"
python -B infer.py "$NEURON" "$AIRWAY" --long
python -B calibrate.py "$SOURCE" "$BONE_DATA"
python -B figure.py
```

The panel uses [Google's pinned model](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) and the current ParticleGAN 0.18.0 directions. The [assay design](design.csv) follows the individual sample descriptions. The upper two dose labels differ in the GEO overview, as documented in the protocol. The calibration step requires both forecast tables before reading treated RNA.
