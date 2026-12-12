# A concentration check for genistein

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

For example, the [direct osteoclast score](short/ordering.csv) was positive at 50 nM and negative at 10 nM. The direct neuronal score was negative at both concentrations. The direct basal score was positive at both, with daidzein ahead at 50 nM. The complete [pass rules](short/sensitivity.csv) also require robustness across omitted seeds and profiles. None of this warrants using genistein for a new indication. The primary 8,192-token assay comparison still requires the longer predictions.

## Dose check

We froze the [decision rule](PROTOCOL.md) at `f0f5a17`. The [30 prompt batches](prompts.csv) represent **ten expression profiles**, with eight conditions and two blanks in each of three seeds. The assay profile comes from four vehicle arrays in a single line. No exposed sample is in the input. All ten matrices contain ESR1 and ESR2. Neither symbol reaches the first thousand genes in the control or global prompt in any profile. [Coverage](coverage.csv) describes the input, not receptor activity or target engagement.

The panel uses [genistein](https://pubchem.ncbi.nlm.nih.gov/compound/5280961) and [daidzein](https://pubchem.ncbi.nlm.nih.gov/compound/5281708). [All compounds and concentrations](panel.csv) retain the parent SMILES and full InChIKey. Nominal concentrations in the experiment and predicted responses have no direct conversion to a dose in people.

## Replay

Use Python 3.11 and the [project environment](../../requirements.txt). Check out the [ALZ](https://github.com/difflabai/alz-perturb-gan/tree/aea3af9) and [COPD](https://github.com/difflabai/copd-perturb-gan/tree/9303df8) branches at those revisions. Use their repository roots as `NEURON` and `AIRWAY`. Download the [GEO matrix](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE71nnn/GSE71717/matrix/GSE71717_series_matrix.txt.gz) to `SOURCE` and the [GPL570 annotation](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz) to `BONE_DATA`. The loader checks both hashes, the structure checkpoint and the [project inputs](inputs.csv).

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest test_dose
python -B prepare.py "$SOURCE" "$BONE_DATA" "$NEURON" "$AIRWAY"
python -B infer.py "$NEURON" "$AIRWAY"
python -B infer.py "$NEURON" "$AIRWAY" --plan
```

The final command validates profiles, references and prompts without generating tokens. The panel uses [Google's pinned model](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) and the current ParticleGAN 0.18.0 directions. The [assay design](design.csv) follows the individual sample descriptions. The upper two dose labels differ in the GEO overview, as documented in the protocol. A held-dose result will require both forecast tables before opening the treated arrays.
