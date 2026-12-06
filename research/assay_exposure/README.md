# Does alpelisib have a bone-selective effect at plausible exposure?

Keep alpelisib as a PI3Kα mechanism comparator. Its original catalog rank was second. In the 12-drug confirmation panel it ranked third in three RNA contexts and tenth in the fourth, missing the repeat criterion. Human bone-cell experiments found a resorption signal and an accompanying loss of mineralization. Together these results give little reason to advance systemic alpelisib for chronic fracture prevention. [Confirmation ranks](../../results/catalog_screen/confirmation_by_context.csv) · [Rank and exposure calculation](case.json)

At 5 µM BYL719 (alpelisib), resorbed area in selected regions of human CD14-derived osteoclast dentine cultures was 14.5%, versus 23.1% with control. That is 8.6 percentage points less area, or a 37% relative reduction at one tested concentration. The paper also found dose-dependent loss of osteoblast-lineage mineralization and an 8 µM viability IC50 in human mesenchymal stromal cells. The dentine result supplies neither an IC50 nor a donor-level uncertainty interval. Fewer osteoclasts can contribute to the lower area. [Bone-cell study, Figures 5–6](https://doi.org/10.1002/ijc.29040)

The oncology label reports a mean total plasma peak of 2,480 ng/mL at steady state with 300 mg daily, equivalent to 5.62 µM. With 89% binding, the estimated unbound peak is 0.62 µM. The dentine experiment used about eight times that estimated free peak. Free culture concentration, bone exposure and time above a functional threshold were unmeasured. Hyperglycemia was recorded in 65% of PIQRAY-treated patients in the label, including grade 3 in 33% and grade 4 in 3.9%. A retest would need pit area per viable osteoclast and preserved osteoblast mineralization at measured free concentrations spanning the clinical range in independent donors. Zoledronic acid provides the antiresorptive reference with clinical fracture data. [Pharmacology and safety, sections 5.3 and 12.3](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=b20b4e18-7a4b-4500-a08f-06c6dab0ee5b) · [Fracture reference](../candidate_translation/README.md)

## How much does the assay prediction narrow the choice?

With each of four reserved compounds held out of error calibration in turn, Unified v17 passed two at the original 100 nM pit-area threshold and deferred two. E-64 measured 17 nM and cleared the threshold. AAR494 measured 127 nM and was incorrectly passed. Its experimental standard error was 105 nM, so even its observed classification is sensitive to measurement uncertainty. Ridge passed only E-64. The v17 radius using all four calibration compounds at nominal 80% coverage was 0.502 log10(nM), about a factor of 3.18 in either direction. Alpelisib has no matched collagen-release IC50 in the audited data. Preserving the direct dentine result avoids inventing a potency from one exposure. [Decisions by compound](decisions.csv) · [All methods](validation.csv) · [Interval radii](radii.csv) · [Source assays](../functional_transfer/README.md)

## Reproduce the comparison

The original functional forecasts used ParticleGAN 0.16.2 and the ALZ Unified v17 formulation, with two configurations and two seeds. This analysis reuses those frozen fits and keeps the same assay cutoffs. All doses of a compound contribute one calibration score, its largest absolute error. The reserved panel is small and chemically selected. At nominal 90% coverage the finite-sample rank exceeds the number of available compounds, giving an unbounded interval. Nine exchangeable calibration compounds would be the minimum for a finite 90% interval by this rule. A larger sample alone cannot resolve differences between assays or establish coverage in another population. [Analysis protocol](PROTOCOL.md) · [ALZ formulation](../patient_outcomes/formulation.json) · [Conformal method](https://arxiv.org/abs/1604.04173)

From the repository root, the following commands regenerate model forecasts from the original weights, check decisions, and calculate the exposure comparisons. The project-wide replay also checks these outputs against their recorded hashes. [Numeric source values](measurements.json) · [Replay](../replay_treatment.py)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/verify_formulation.py --check-pypi
python research/functional_transfer/reproduce.py
python research/assay_exposure/calibrate.py
python research/assay_exposure/exposure.py
```
