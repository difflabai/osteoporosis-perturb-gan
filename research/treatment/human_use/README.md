# A fracture result the original trial filter missed

**Retain daily oral minodronate as a vertebral fracture benchmark for women with established osteoporosis.** It links inhibition of bone resorption, changes in human turnover markers and fewer new vertebral fractures. The model cannot pick which patient will benefit. A new drug would have to do more than change the expression of the same enzyme.

## Start with the fracture

In a [double-blind Japanese trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC2708326/) 704 postmenopausal women aged 55–80 with low bone density and one to five prior vertebral fragility fractures were randomized. Both groups received calcium and vitamin D. The trial excluded prior bisphosphonate exposure, serum creatinine above 1.5 mg/dL and out-of-range calcium, among other criteria.

| Trial comparison | Active | Comparator | Absolute difference |
|---|---:|---:|---:|
| Minodronate 1 mg daily vs placebo, two-year new radiographic vertebral fracture | 10.4% | 24.0% | −13.6 percentage points |
| Same trial, clinical nonvertebral fracture at six sites | 2.7% | 3.5% | −0.8 points, inconclusive |
| [Eldecalcitol 0.75 µg vs alfacalcidol 1 µg daily](https://pubmed.ncbi.nlm.nih.gov/21784190/), three-year new vertebral fracture | 13.4% | 17.5% | −4.1 points |

These are trial exposures. The control, baseline risk and duration differ. Compare arms within rows. The first vertebral risks are Kaplan–Meier estimates with incomplete follow-up. The reported relative risk was 0.411 (95% CI 0.267–0.634). The two estimates correspond to about 14 fewer affected women per 100 over two years in that trial population. Hip protection, pain relief and recovered independence remain unestablished here.

At six months urinary DPD and NTX, markers of resorption, had fallen 42.4% and 49.5% from baseline on minodronate. Formation markers also fell. This confirms biological activity at the tested regimen. It does not establish free exposure within bone, repair of lost bone, or a favorable long-term balance in low-turnover disease. In [the safety table](https://pmc.ncbi.nlm.nih.gov/articles/PMC2708326/#Tab3), gastrointestinal events occurred in 173/354 vs 155/342 and serious events in 49/354 vs 65/342. The study cannot rule out uncommon or late harms. A [monthly schedule study](https://pubmed.ncbi.nlm.nih.gov/21932114/) used lumbar density as its primary endpoint. Do not attribute the daily regimen’s fracture reduction to another regimen. The [zoledronic acid trial in men](../trial_effects/TRIALS.md) answers a different question.

The active vitamin D comparison enrolled 1,054 people in Japan and added vitamin D₃ for low 25-hydroxyvitamin D. The vertebral result used a **prespecified 90% interval**, HR 0.74 (0.56–0.97). The wrist result was post hoc. [Increased serum calcium](https://pmc.ncbi.nlm.nih.gov/articles/PMC3790837/) was more frequent on eldecalcitol, 21.0% vs 13.5%. Two people vs none had hypercalcemia. A stand-alone claim about superiority for hip fractures would exceed these data.

## Can the model recognize a high-resorption donor?

Minodronate inhibits [FDPS](targets.csv), while the two vitamin D analogues map to the vitamin D receptor. Using ParticleGAN 0.18.0 and ALZ Unified v17, the separate fits correctly predicted **higher FDPS and lower VDR** during maturation in each of [three held groups](directions.csv). A second [unpaired comparison](external.csv) found the same directions across eight OC-like and eight peripheral blood samples. Direct means also gave those directions. A shared VDR value cannot discriminate between the two active treatments.

We then projected the pair onto the measured day-nine RNA in [eight donors](../ffar4/README.md) with measured erosion. These were untreated differences. The [plan](https://github.com/difflabai/osteoporosis-perturb-gan/blob/0ae65cb/research/treatment/human_use/EROSION.md) reused a known study and its original splits. For each fold only training donors contributed to fitting the model or calibrating to the endpoint.

| Input | Held RMSE in percentage points of erosion |
|---|---:|
| Training mean | 2.70 |
| Direct pair | 2.80 |
| Separate ParticleGAN pair | 2.80 |
| TRAP | 2.86 |
| VDR alone | 2.89 |
| FDPS alone | 3.47 |

The learned pair [missed all criteria](decision.csv). Its squared error was 7.4% above the mean baseline, rank correlation was −0.14 and it beat the mean on only three of eight one-person omissions. Its permutation P was 0.266 before correction. With a single gene the normalized ridge kernel is unchanged by any nonzero weight. We verified that identity for both genes. [Learning curves](learning.csv) show why the sample matters. Using two training labels gave 25.43 points of error and 16 negative predictions. A six-label subset covers just two held people. These analyses provide no rationale to select patients or choose a vitamin D analogue by RNA.

## Reproduce

[Question](SCOPE.md) · [Drug identity and assay availability](coverage.csv) · [Reported values](measurements.csv) · [Absolute differences](contrasts.csv) · [All methods](functional.csv)

Use the [source files and environment](../human_targets/cells/README.md#replay). Run `python -B activity.py "$BONE_DATA" "$OSF"` in this directory. The script replays the fitted supports, all 40,320 permutations, omissions and the curves. Use the shared case panel script in the COPD PR for target and arithmetic checks. These papers were selected for their mechanisms and prior use, without a condition on country or approval.
