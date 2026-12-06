# Can a four-dose bone-cell screen identify sustained loss of abundance?

Alpelisib stayed above half of vehicle abundance in five osteosarcoma lines across seven concentrations, while separate human bone assays showed impaired mineralization and osteoclast formation. The tumor assay cannot clear this drug for osteoporosis.

Among four named compounds from the confirmation panel, tipiracil crossed the half-abundance floor first at 2.5 µM and again at 10 µM. Alpelisib, axitinib and cobimetinib showed no such sustained crossing. All four series cover the same five osteosarcoma lines for each drug. At the two concentrations bracketing the published 5 µM human osteoclast dentine assay, median alpelisib abundance was 70% at 2.5 µM and 59% at 10 µM in the cancer lines. These brackets cannot supply a measured osteosarcoma response at 5 µM or an osteoblast safety threshold. [Case curves](case_curves.csv) · [Clinical and assay calculations](clinical.json)

In primary human cells, the resorbed dentine area was 14.5% at 5 µM versus 23.1% with vehicle. Mineralization declined with dose, osteoclast formation was completely inhibited at 15 µM, and the authors reported roughly 30% fewer mature osteoclasts at 10 µM. In the tumor-bearing MOS-J mouse experiment, the 50 mg/kg daily dose reduced cortical thickness and other cortical parameters in the contralateral tibia. This combination of findings argues against advancing systemic alpelisib for fracture prevention. Its dentine concentration was about eight times the estimated unbound plasma peak of 0.62 µM at the labeled oncology regimen. A future claim of useful selectivity would require reduced resorption per viable osteoclast, preserved osteoblast mineralization and measured active exposure in the same range. [Bone experiments, Figures 5–6 and Supporting Information 7](https://doi.org/10.1002/ijc.29040) · [Human exposure evidence](../assay_exposure/README.md)

For future concentration screens, retain tipiracil as a comparison compound with directly measured abundance loss and keep an established antiresorptive as the functional control. Osteosarcoma barcode abundance can change through proliferation or cell loss. It supplies no fracture outcome and cannot adjudicate the chemical-identity failure of the earlier sodium gluconate entry. [Original identity audit](../molecular_counterscreen/README.md)

![Measured concentration series for the named compounds and the response threshold](case_curves.png)

## What can be learned from four concentrations?

Supply four alternating anchors on a seven-concentration grid. Define a crossing as two adjacent concentrations with responses at or below half of vehicle barcode abundance. Every adjacent pair includes an anchor. Starting at the lowest concentration, measure an intervening dose only when at least one of its two neighboring anchors meets the floor. Stop at the first qualifying pair. This identifies the first observed crossing exactly. A solitary low reading can still matter biologically, and a response between sampled concentrations remains unknown. [Study protocol](PROTOCOL.md) · [Exhaustive check on all 128 threshold patterns](score.py)

The four-anchor rule recovered the first measured crossing for every one of the 100 held-out compounds. It used 455 of 700 possible concentration measurements, saving 245 (35.0%) on this retrospective panel. If the question is only whether *any* crossing exists, the primary v17 forecast used 449 concentrations by choosing which informative dose to measure first. Log-dose linear interpolation used 449 under the same stopping rule. Savings count concentrations and assume comparable repeated assays. Turnaround, additional controls, wells and fixed plate costs were not measured. [Counts by policy](verification.csv) · [Every assay decision](assay_cost.csv)

### Use the rule for a new curve

Supply the four observed anchor responses as log2 relative abundance, in ascending concentration order. This example uses rounded measured values for tipiracil. The first command returns the next required concentration, 2.5 µM. The second supplies that measurement and returns the first confirmed pair. For a new compound, repeat with each requested interior reading until the tool returns a decision. The tool covers this seven-dose grid and the study’s fixed threshold. [Decision tool](next_dose.py)

```sh
python research/dose_window/next_dose.py --anchors 0.75 0.60 0.44 -4.36
python research/dose_window/next_dose.py --anchors 0.75 0.60 0.44 -4.36 --reading 2.5 -2.00
```

## Forecasts on held-out scaffolds

Training used 208 compounds. The 100 evaluation compounds came from 61 scaffolds, with 22 in the largest group. Every compound contributed three withheld observations and four observed anchors. The candidate compounds and every member of their scaffolds were reserved. Both ALZ variants used the same original formulation and produced identical predictions within this study. The primary model missed the promotion rule. Error is in log2 abundance units. [All comparisons, equal-scaffold errors and paired intervals](comparison.csv) · [Predicted and observed dose responses](scored.csv)

| Method | Mean absolute error | Missed crossings | False crossings | Correct onset among observed crossings |
| --- | ---: | ---: | ---: | ---: |
| Development median | 0.406 | 15 | 0 | 0/15 |
| Lower anchor | 0.381 | 8 | 0 | 6/15 |
| Upper anchor | 0.578 | 0 | 34 | 9/15 |
| Linear interpolation in log dose | 0.349 | 1 | 17 | 12/15 |
| Shape-preserving cubic interpolation | 0.334 | 3 | 2 | 12/15 |
| Dose-specific ridge | 0.309 | 5 | 0 | 10/15 |
| ALZ v17 primary | 0.336 | 6 | 0 | 8/15 |
| ALZ v17 challenger | 0.336 | 6 | 0 | 8/15 |

Recover the seven highest nominal concentrations from the Broad PRISM 19Q4 secondary screen. Require structure-matched parents and a common subset of at least three STR-verified osteosarcoma lines per parent across all seven levels. The secondary screen selected compounds using prior activity. [PRISM release and data](https://depmap.org/repurposing/)

## Reproduction

Run from the repository root with the reference CPU environment. Each variant used seeds 22 and 251 and 3,000 updates. The model conditions on the withheld dose and predicts from its two measured flanks. Baselines include a cubic interpolant using all four anchors. Replay reads model weights and checks the dose predictions before scoring. [Pinned ALZ settings](../patient_outcomes/formulation.json) · [Four fitted models and learning curves](fits/) · [Measured curves](curves.csv)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt rdkit==2025.9.6 scipy==1.16.0 matplotlib==3.10.9
python research/verify_formulation.py --check-pypi
python research/dose_window/prepare.py
python research/dose_window/model.py freeze
python research/dose_window/score.py
python research/dose_window/cases.py
python research/dose_window/clinical.py
python research/dose_window/plot.py
python research/dose_window/recover.py /tmp/prism-19q4 --out /tmp/dose-rebuild
```

To refit in a separate checkout, run `python research/dose_window/model.py fit VARIANT SEED` with each combination of `primary` and `challenger` and seeds 22 and 251.
