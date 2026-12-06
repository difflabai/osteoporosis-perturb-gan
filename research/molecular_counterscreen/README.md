# Does the RNA shortlist suppress osteosarcoma cell abundance?

The structure ranked under sodium gluconate differs from the registered drug. On 358 held-out compounds, ALZ v17 detected 3 of 11 large osteosarcoma abundance drops. The direct other-tissue median detected 10.

The catalogue record labeled sodium gluconate supplied a cyclic structure (ChEMBL2068884) with formula C6H9NaO7 and full InChIKey `MSXHSNHNTORCAW-GGLLEASOSA-M`. PubChem’s sodium gluconate is C6H11NaO7, `UPMFZISCCZSDND-JJKGCWMISA-M`. The RNA rank belongs to the encoded structure. In the separate name review the PRISM sample labeled sodium gluconate gave +0.22 log2 median abundance. That measurement cannot validate the ranked chemical. Resolve the identity before spending a confirmation slot on sodium gluconate. [Original ranked structure](../../results/catalog_screen/ranking.csv) · [Registry responses](registry.json) · [Sodium gluconate](https://pubchem.ncbi.nlm.nih.gov/compound/23672301) · [Encoded structure](https://pubchem.ncbi.nlm.nih.gov/compound/23664049)

Six of twelve leads and controls had exact primary measurements across at least three osteosarcoma lines. Tipiracil, a comparison compound, gave −1.24 and −2.00 log2 in the primary and secondary screens. Alpelisib, ranked second, gave −0.15 and −0.51. Human bone culture supplies a more relevant decision endpoint for alpelisib. At 5 µM, selected regions of dentine had 14.5% resorbed area versus 23.1% with vehicle, alongside a loss of osteoblast-lineage mineralization with increasing dose. Keep it as a mechanism comparator. Matched human osteoclast resorption, osteoblast mineralization and viability at plausible free exposure are needed to advance a treatment candidate. [Panel measurements](panel.csv) · [Human bone assay and exposure](../assay_exposure/README.md)

The primary v17 model detected 3 of 11 reserved half-abundance events. The other-tissue median detected 10 with six false flags and had lower absolute error (0.211 versus 0.236). On 98 held-out parents also tested in the hit-enriched secondary screen, ridge had error 0.621 versus 0.653 for v17. In a separate name-only review the carboplatin sample gave −0.15 then −1.59. Its coordinated platinum representation differs from the disconnected source catalogue representation. A single measurement in these dividing tumor lines is insufficient to judge bone-cell selectivity. [Repeat scores](secondary_scores.csv) · [Name review and Broad sample IDs](name_records.csv)

## Predicting the held-out measurement

Training used 738 distinct chemical parents. The frozen test used 358 other parents in 146 chemical groups. The comparison file includes paired 95% percentile intervals from resampling those groups. These intervals condition on the existing training set. [Held-out predictions and observations](scored.csv) · [Errors, precision and sensitivity](comparison.csv)

| Method | Mean absolute error, log2 units | True flags | False flags | Missed flags |
| --- | ---: | ---: | ---: | ---: |
| Development median | 0.320 | 0 | 0 | 11 |
| Other-tissue median unchanged | 0.211 | 10 | 6 | 1 |
| Ridge | 0.215 | 9 | 1 | 2 |
| 15 nearest measured inputs | 0.224 | 10 | 4 | 1 |
| ALZ v17 primary | 0.236 | 3 | 0 | 8 |
| ALZ v17 challenger | 0.236 | 3 | 0 | 8 |

The Broad PRISM study used barcodes to track relative abundance of pooled human cancer cell lines after drug exposure. A lower barcode signal can reflect slower proliferation or cell loss. We used the published replicate-collapsed measurements at exactly 2.5 µM and excluded lines that failed identity checks. The input for each drug was its median response across at least 100 lines outside the target tissue. [Broad study and datasets](https://depmap.org/repurposing/) · [Pinned release](https://doi.org/10.6084/m9.figshare.9393293.v4)

## Reproduction

Each of the four fits uses ParticleGAN 0.16.2, the same Unified v17 primary and challenger settings as the ALZ reference, 3,000 updates and seeds 22 and 251. Each compound contributes one measured pair. The fits estimate their joint distribution, and apply the same local-median readout as the functional-transfer study. Within each seed the two variant settings produced identical generator, critic and prior weights and identical forecasts in this one-condition experiment. The second configuration therefore provides no independent corroboration. [ALZ formulation](../patient_outcomes/formulation.json) · [Checkpoint receipts and development learning curves](fits/) · [Study rules](PROTOCOL.md)

From the repository root in Python 3.11, the following commands verify the release and reproduce the forecasts and scores. The forecast command reads only development measurements, withheld inputs, weights and their receipts. The scoring command joins the outcomes. To regenerate the source-derived CSVs separately, supply a cache directory to the extraction command. It verifies the hashes of the original catalog inputs and the PRISM downloads. [Source manifest](sources.json) · [Complete catalogue coverage](coverage.csv)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt rdkit==2025.9.6
python research/verify_formulation.py --check-pypi
python research/molecular_counterscreen/model.py freeze
python research/molecular_counterscreen/score.py
python research/molecular_counterscreen/extract.py /tmp/prism-19q4 --out /tmp/prism-rebuilt
python research/molecular_counterscreen/names.py /tmp/prism-19q4 --out /tmp/prism-rebuilt/name_records.csv
```

For a fresh fit in a separate checkout, run `model.py fit VARIANT SEED` in this directory for each of the two variants and seeds before running `model.py freeze`.
