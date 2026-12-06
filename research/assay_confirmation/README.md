# Can a repeat bone-lineage screen identify a misleading abundance result?

Among 232 held-out compounds that initially stayed above half of vehicle abundance, 42 fell to or below that threshold on a second screen. With a budget of 47 retests, direct ranking found 13 of the 42 losses. ParticleGAN found seven. Keep direct measurement before advancing a compound to a bone-function experiment.

We compared the same chemical and the same set of three to five STR-verified osteosarcoma lines across two Broad PRISM screens at exactly 2.5 µM. Of 741 external compounds with seven-dose curves, 710 had enough matched lines. We first took the median of technical columns per line and then the median of the same lines per parent in each screen. We trained on 415 parents and reserved 295 from 281 scaffolds. Barcode abundance can change through slower proliferation or cell loss. Five tumor lines do not establish effects on normal osteoblasts, osteoclasts or fracture risk. [Source release](https://depmap.org/repurposing/) · [Protocol](PROTOCOL.md) · [Paired line measurements](line_pairs.csv)

## Predicting the repeat

| Forecast | Mean absolute error | Events found in retest budget |
| --- | ---: | ---: |
| Unchanged first margin | 0.806 | 13 / 47 |
| Development median | 1.013 | 9 / 47 |
| Ridge | 0.848 | 13 / 47 |
| 15-neighbor median | 0.825 | 7 / 47 |
| ALZ v17 primary | 0.795 | 7 / 47 |
| ALZ v17 challenger | 0.795 | 7 / 47 |

Random ordering would identify 8.5 of the 42 losses on average. ParticleGAN’s primary reduced mean absolute error against the direct first measurement by 0.011 log2 units (95% whole-scaffold interval −0.031 to +0.055 for the reduction). It failed the retest-yield rule. Across the full panel, 806 of 3,463 compound-by-line pairs changed sides of the abundance floor, affecting 424 of 710 compounds. Line-level disagreement can persist even when a parent’s median clears the floor in both phases. [Paired error estimates](paired_errors.csv) · [Disagreement by compound](line_disagreement.csv) · [Individual retest picks](retest_picks.csv)

The prior dose rule omitted 1,459 of 2,223 intermediate concentrations and missed five losses. At 2.5 µM, 193 proposed omissions have comparable measurements here. Five were below the floor in the original seven-dose summary, six in the matched-line secondary median and eight in the primary median. Only one crossed in both matched phases. Y-320 shifted from −2.15 log2 on the primary screen to +0.07 on the secondary. For 627 of 710 parents the secondary median reproduced the earlier value within numerical tolerance. The original curve required complete seven-dose lines and allowed a 0.5% nominal dose tolerance. This analysis required paired lines at the exact recorded concentration. [Original dose analysis](../assay_clearance/README.md) · [Omission audit](omission_audit.csv) · [Every comparison](omission_by_compound.csv)

## Which function should a bone candidate reproduce?

The FRAME biopsy substudy illustrates why a functional control needs both timing and direction. After two months of romosozumab, median mineralizing surface in cancellous bone was 5.6% versus 2.3% with placebo (P = 0.002). At 12 months it was 0.6% versus 3.0% (P = 0.004). Eroded surface was lower with romosozumab at both times, 1.8% versus 3.4% and 1.1% versus 2.9%. Different groups provided the two- and twelve-month biopsies. The differences compare medians between groups. The study also reports double labeling within month-two biopsies, with early increases in mineralization. [FRAME biopsy study, Tables 2–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7027577/) · [Cancellous and endocortical contrasts](functional_context.csv)

In the full randomized FRAME trial, new radiographic vertebral fractures at 12 months occurred in 16/3,321 women receiving romosozumab and 59/3,322 receiving placebo, about 13 fewer per 1,000 with evaluable radiographs. Individual biopsy results cannot explain which participants avoided fractures. Use time-specific formation and resorption as separate functional endpoints, with same-dose survival measured in primary human cells. The trial provides a clinical benchmark for an established drug. None of the tumor-screen compounds earned a fracture-prevention claim. [FRAME fracture trial](https://pubmed.ncbi.nlm.nih.gov/27641143/)

## Reproduction

Four new fits use the ALZ Unified v17 formulation with the released ParticleGAN 0.16.2 wheel. Each variant uses seeds 22 and 251, 64 particles, 16 latent dimensions and 3,000 updates. The ALZ generator, critic and particle learning rates are 0.014, 0.021 and 0.0406. The primary uses transport ε = 0.35 and ρ = 6.0, and the challenger uses ε = 0.45 and ρ = 7.5. Both variants gave identical two-seed forecasts in this run. The receipts record development error at 300, 1,000 and 3,000 updates. [Formulation](../patient_outcomes/formulation.json) · [Training curves and weights](fits/) · [Forecast errors and all threshold counts](performance.csv)

Run these commands from the repository root in the project’s Python 3.11 environment. Source recovery uses RDKit 2025.9.6. Set PRISM_CACHE to a directory for the checksummed public Broad files. The replay recomputes all forecasts and scores from the archived weights. The figure or table source check verifies the original published asset.

```bash
python -m pip install -r research/participant_outcomes/requirements.txt rdkit==2025.9.6 openpyxl==3.1.5
python -B research/verify_formulation.py --check-pypi
mkdir -p "$PRISM_CACHE"
python -B research/assay_confirmation/recover.py "$PRISM_CACHE"
python -B research/assay_confirmation/evidence.py --check-sources
python -B research/replay_treatment.py
```
