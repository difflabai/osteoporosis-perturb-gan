# Can we skip the lower test?

**Too soon to tell. The shortcut kept both repeat signals, but we only had two to check.** Colchicine raised a growth warning at the lower level. Pralatrexate cleared that check there, but growth fell at the next level. Neither passed our two-level test.

We hid a real measurement near 1 µM, about a tenth of the higher concentration. We tested the shortcut on 120 of 158 medicines in a human immune cell line used as a proxy for bone research. Each had at least two plates at both levels. These tests measure gene activity after 24 hours. They cannot establish a benefit in people.

![7 drugs passed the earlier method, 3 when combining plate readings and 2 on both parts of the repeat check.](../../../docs/lower-dose.svg)

## What changed when we checked the same samples?

We matched 120 drugs by identity and exact concentration to our [earlier analysis](../levels/README.md). It used a published summary of gene changes. Here we combined gene measurements with one vote per plate, then calculated the score. We also scored the first plate and the rest combined separately. We call that a repeat only if both pass. These are technical checks on related data.

Of 7 above the earlier cutoff, **3** also cleared the new one on the combined reading and **2** passed all three checks. We used the two methods’ own development cutoffs (0.0763 and 0.1240). Both the scoring and the cutoff changed. This comparison was added after looking at the test results. [Match each drug](overlap.csv) · [Earlier rankings on the same drugs](earlier_methods.csv)

Colchicine’s 1.11 µM reading was above the blood estimate and had a growth warning. Pralatrexate’s 1.11 µM reading fit our estimate and had no warning. It also cleared the gene target at 3.33 µM, where growth did raise a warning. Tirbanibulin passed only after combining plates and raised a warning at the lower level. No medicine moved up.

## Would we lose a signal?

We tried skipping a test only when the entire prediction range fell below the cutoff. We would have skipped **88 of 120**. We would have missed none of the 3 signals on the combined readings and kept both repeats. At the lower concentration’s own cutoff it skips just one test, missing none of 12 combined signals or five repeats.

When we used a cutoff based on the lower concentration, the saving fell from 88 tests to one. We’d keep measuring. The range covered the combined readings for 119 of 120 medicines and every member of 109 of 110 chemical families. We used the worst error per family in 25 separate calibration families to set a nominal 90% range. Coverage of typical drugs says little about the few that pass.

Among 17 incomplete cases with a high reading and no qualifying repeat test near 1 µM, that level fit 1 lower blood estimates. The shortcut would set aside 1 of them. Those are projections. **Zero gaps were filled.** The blood estimates are earlier estimates for free drug. They do not establish sustained exposure in tissue. [Check every reading and gap](cases.csv) · [Try the other thresholds](screening.csv)

## Did ParticleGAN help?

The simple regression on the higher reading had smaller mean squared error than either full ParticleGAN run. Neither difference excluded zero in the [family resampling check](contrasts.csv). Replacing generated inputs with measurements left both sets of ten picks unchanged. Seed 22 stopped at step 11 and finished with the planned reversal of the example order. Seed 251 finished on its first run.

| Model | Mean squared error | Mean absolute error | Combined signals in ten | Repeats in ten |
|---|---:|---:|---:|---:|
| Training mean | 0.001918 | 0.03204 | 1 | 1 |
| Copy high | 0.003642 | 0.04552 | 3 | 2 |
| High regression | 0.001641 | 0.03212 | 3 | 2 |
| Ridge | 0.001650 | 0.03104 | 2 | 2 |
| Extra trees | 0.001623 | 0.03151 | 3 | 2 |
| Dose ParticleGAN retry | 0.001647 | 0.03093 | 2 | 1 |
| Dose measured substitute retry | 0.001648 | 0.03093 | 2 | 1 |
| Dose ParticleGAN repeat | 0.001745 | 0.03121 | 0 | 0 |
| Dose measured substitute repeat | 0.001745 | 0.03119 | 0 | 0 |

Smaller error is better. The mean predictor ties every drug, so its ten use the frozen key order. “Retry” uses the same seed with the example order reversed. “Repeat” in a model name denotes seed 251. The first run uses seed 22. These are two searches on one data set.

120 of 120 drugs shared at least one plate between the high and low levels. The correlation in ranks was 0.29 between the combined readings. It was 0.202 comparing the first high plate with separate lower plates (117 drugs), and 0.114 between the first low plate and the remaining low plates. Plate and drug effects can be hard to separate.

[All 61 rankings](performance.csv) · [Learning curves](curve.csv) · [Plate checks](plates.csv) · [Plate IDs](matches.csv) · [Study plan](PLAN.md) · [How to verify](REPLAY.md)
