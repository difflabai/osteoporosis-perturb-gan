# Eight compounds had above-control ALP despite a low metabolic signal

**Pair the formation marker with an independent check on the cells.** Among 77 compounds with identifiable alkaline phosphatase (ALP) and MTS measurements, eight had MTS below 70% of untreated control at least once. All eight had ALP per DNA **above** control. Seven remain below the MTS threshold allowing ±2 pixels on both the treatment and control bars. Suramin is borderline at day zero. These are descriptive readings from [Dhaliwal et al.](https://doi.org/10.1038/s41598-018-34511-7). MTS can fall with fewer cells, less activity per cell or an assay effect. This screen does not establish harm in patients, net bone formation or fracture prevention.

![Five missing formation values had low MTS. A separate eight had high ALP but low MTS.](formation.png)

[Question for the investigators](share.md) · [Full readings](responses.csv) · [Original supplement, pages 2 to 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC6215020.1/41598_2018_34511_MOESM1_ESM.pdf)

## The missing measurements change the question

Table 1 has 84 numbers. Two share the name oxamflatin and the plots show it once. Excluding the two ambiguous numbers leaves **82** individually identifiable compounds with both MTS results. The ALP figure lacks five of those names. Every one had MTS below 70% at day zero, day 14 or both. The plots alone cannot establish why ALP was absent. Treat those entries as unknown. Training on reported ALP alone could omit relevant failures.

For **CAY10603**, three image neighbors predicted ALP around 34%, the chemical kernel 76% and the combination 68%. The measured ratios were approximately **119% for ALP, 92% for initial MTS and 66% for day-14 MTS**. The latter remains between 63% and 68% with ±2 pixels on both bars. This favors checking counts and exposure before using the ALP value. The paper describes manufacturer-recommended concentrations. We could not establish the active free concentration for this compound. The result cannot be transferred to [ACY-1083](https://github.com/difflabai/copd-perturb-gan/blob/34221d4/research/treatment/hdac6/README.md).

## Did prediction add value?

We trained on a [different experiment](INPUTS.md) and committed the [five choices per method](https://github.com/difflabai/osteoporosis-perturb-gan/commit/6922b7b) before opening the validation figures. Selected article examples were already known. The 64 training parents included 28 warnings. The new protocol, exposure duration, normalization, cell source and chemical library differed. Mean activity shifted from 76% in training to 139% among the 48 readable validation parents.

| Ranking | Warnings in five within training, held families | Warnings in five on transfer | Transfer average precision | Mean absolute error in control units |
| --- | ---: | ---: | ---: | ---: |
| Training mean | 0 | 0 | 0.059 | 0.647 |
| Three chemical neighbors | 5 | 0 | 0.033 | 0.710 |
| Three image neighbors | 0 | 0 | 0.079 | 0.755 |
| Chemical kernel | 4 | 0 | 0.036 | 0.631 |
| Image kernel | 2 | 0 | 0.124 | 0.652 |
| Equal mixture | 3 | 0 | 0.072 | 0.642 |
| Image response length | 1 | 0 plus 1 unknown | 0.112 | 0.633 |

* **Do not adopt the ranking.** Of 50 mapped compounds, 48 had ALP readings. Valproic acid and chaetocin were missing. Only AGK2 (63%) and scriptaid (64%) met the warning definition, fewer than the required five. The mixture ranked them 16th and 27th. Both were among the named examples. No positives remained among the 40 readable compounds outside the ten article highlights. The training mean is tied throughout the external pool.
* The mixture's average precision differences against the chemical kernel and three chemical neighbors were +0.036 and +0.038. The respective 95% family intervals were +0.005 to +0.164 and +0.013 to +0.154, conditional on the families available. **1,315 of 10,000 draws had no positive** and were excluded from the intervals. The mixture missed the slot, sample size and error requirements. The positive lower endpoints do not overcome these failures.
* At quarter, half and full training the mixture's mean absolute error was 0.648, 0.643 and 0.642. The full chemical kernel had lower error. A 60% cutoff gave zero positives and 80% gave three. Requiring MTS ≥70% twice left 43 compounds with the same two ALP warnings and zero hits. Seven of 50 had low MTS at least once, including both missing ALP entries. A seven-center restriction gave one warning in five for the mixture. This was a different, smaller pool.
* The 10 µM agonist [erosion test](../ffar4/model/PROTOCOL.md) has a separate endpoint and set of interventions. No efficacy or safety inference about those compounds follows here.

## Reproduction and attribution

[Plan](PROTOCOL.md) · [Frozen choices](FREEZE.md) · [Inputs](INPUTS.md) · [Source coordinates](readings.csv) · [Transfer predictions](forecasts.csv) · [Selections](slots.csv) · [All comparisons](performance.csv) · [Per-output errors](errors.csv) · [Learning curves](curves.csv) · [Overlap](overlap.csv)

[measure.py](measure.py) checks the committed forecasts, picks and PDF hashes. It finds gray bar interiors at the native baseline and a single horizontal black edge wider than the error cap. Each response divides by NT within that plot, checked against the unit tick. Panel C places number 58 after 64. The ambiguous bar remains in the coordinate table. The intervals describe digitization alone. Error bars, individual donors and biological variability cannot be recovered from these means. Data and figure adapted from Dhaliwal et al. (2018), Supplementary Figures 1–3, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with normalization, transcription, thresholds and graphics added here.

Save the supplemental PDF under its original name in LAB. In this directory run `python -B measure.py "$LAB"` and `python -B figure.py`. In the COPD checkout under `research/treatment/morphology` follow the [shared fit instructions](https://github.com/difflabai/copd-perturb-gan/blob/34221d4/research/treatment/morphology/FIT.md) and run `python -B assess.py osteo "$BONE"` with BONE set to this repository root.
