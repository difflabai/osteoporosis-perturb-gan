# Which concentrations can a bone-cell screen omit before testing resorption?

On 741 additional compounds, calibrated linear interpolation would have skipped 1,459 of 2,223 intermediate bone-cell abundance measurements and overlooked five losses. The calibrated ParticleGAN supported no omissions. Keep the direct abundance measurement when it determines entry into a primary human bone-function assay.

At 2.5 µM, eight of 193 proposed omissions showed low osteosarcoma abundance in the primary screen and six in the matched-line secondary screen. Only one crossed in both. With 47 retests, direct ranking found 13 later losses and ParticleGAN found seven. [Follow-up in the earlier screening phase](../assay_confirmation/README.md)

At 2.5 µM tipiracil, ParticleGAN predicted about 77% of vehicle abundance in osteosarcoma cells. The measured value was about 25%. After calibration, simple interpolation would have skipped 220 of 300 intermediate measurements with zero observed threshold errors. The model supported no omissions.

The original PRISM readout combines at least three of five osteosarcoma lines at each eligible concentration. The response floor is half of vehicle barcode abundance. Slower proliferation and cell loss can both lower the readout. Tipiracil crossed the floor at 2.5 µM. The full alpelisib series stayed above it through 10 µM even though a separate primary human bone-cell experiment found impaired mineralization. [Seven-dose measurements and human-cell results](../dose_window/README.md)

## Test on held-out chemical scaffolds

The seven-dose series included 100 chemical parents from 61 scaffold groups. We supplied the four alternating measured concentrations and withheld the other 300 concentration responses. Starting at the lowest dose, we counted an omitted measurement only if that dose and every preceding dose were above the loss threshold. This catches a single loss followed by recovery. Sufficient evidence to skip a measurement on this grid concerns only the measured assay endpoint. [Frozen decision rule](PROTOCOL.md) · [Every evaluated compound](evaluated.csv)

| Method | Unadjusted skips | Losses skipped | Adjusted skips | Losses skipped after adjustment | Whole scaffolds covered after adjustment |
| --- | ---: | ---: | ---: | ---: | ---: |
| Smaller adjacent response | 243 | 0 | 220 | 0 | 55/61 |
| Log-dose linear interpolation | 265 | 1 | 220 | 0 | 55/61 |
| Shape-preserving cubic | 284 | 3 | 203 | 0 | 55/61 |
| Dose-specific ridge | 287 | 5 | 172 | 0 | 56/61 |
| ALZ v17 primary | 290 | 7 | 0 | 0 | 56/61 |
| ALZ v17 challenger | 290 | 7 | 0 | 0 | 56/61 |

The adjustment uses the largest overprediction for an entire calibration scaffold, across all of its parents and withheld doses. Each scaffold was evaluated once. Its own measurements were excluded from that fold’s calibration. The original models used a separate development set. The one-sided target is 90% coverage of all hidden responses in a new exchangeable scaffold. The folds share calibration observations, the named candidates were deliberately included and the panel was available in an earlier analysis. These counts are retrospective. [Calibration margins](margins.csv) · [Frozen limits and dose indices](prefixes.csv)

The two simplest adjusted interpolators each covered 55 of 61 scaffolds and skipped 220 measurements. Different results for bound coverage and threshold errors are possible because a missed bound can still fall on the correct side of the assay floor. Measuring all interior doses would skip zero measurements. Both v17 variants missed the prespecified rule for using the model to omit assays. [All methods, parent and scaffold errors](performance.csv)

## Transfer with the original margins frozen

We recovered seven-dose profiles for 741 previously unseen chemical parents spanning 703 new recorded scaffolds in the same PRISM secondary screen. Each profile summarizes the same eligible osteosarcoma lines across the seven concentrations. The first identity audit found nine previously used parents under alternate scaffold strings. We removed matching InChIKeys and all scaffold annotations attached to previously used parents before scoring this panel. The source is the same laboratory release and the endpoint is tumor-cell barcode abundance. [Source release](https://depmap.org/repurposing/) · [Identity filters and study amendment](TRANSFER.md)

There were 296 intermediate measurements at or below half of vehicle abundance. Adjusted linear interpolation would have skipped 1,459 concentrations, including five real losses, and covered 620 of 703 whole scaffolds (88.2%). The smaller-adjacent-response rule skipped 1,478, including three losses. Both rules missed the 2.5 µM carboplatin result, about 33% of vehicle abundance. The primary model before adjustment overlooked 153 losses. Its adjusted rule skipped nothing. The larger panel overturns the original panel’s zero-error result for the interpolation rules. Measure the intermediate dose before advancing a candidate when a missed loss would change the decision.

| Adjusted method | Skipped | Observed losses skipped | Whole scaffolds covered |
| --- | ---: | ---: | ---: |
| ALZ v17 primary | 0 | 0 | 589/703 |
| Log-dose linear | 1459 | 5 | 620/703 |
| Smaller adjacent response | 1478 | 3 | 589/703 |
| Shape-preserving cubic | 1388 | 6 | 615/703 |
| Dose-specific ridge | 1487 | 11 | 591/703 |

The original four saved models produced the external forecasts using only the four measured anchors. We used all original reserved scaffolds to calibrate and applied the resulting margins without retuning on the new panel. Both v17 variants produced identical forecasts. [Frozen external forecasts](external_forecasts.csv) · [All policies](external_performance.csv) · [Every compound and decision](external_evaluated.csv)

### An independent functional benchmark in primary human osteoclasts

Price and colleagues measured the percentage of a bovine bone surface eroded by mature human osteoclasts over 72 hours. At 10 µM, the FFAR2 agonist 4-CMTB reduced the plotted median from about 4.0% with vehicle to 1.2%. Adding the FFAR2 antagonist brought it back to about 2.8%. The authors detected no significant 72-hour viability loss for 4-CMTB. FFAR4, FPR and GPR35 agonists also reduced resorption, but their 72-hour viability signals fell. None showed a detectable viability loss at four hours. Each dot in the resorption plot represents a donor. An unchanged short-term viability test cannot establish that late effects reflect resorption per living cell. [Primary study, Figures 1 and 5 and Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC12023344/) · [Digitized medians](functional_measurements.csv)

GIP at 10 nM lowered the plotted median eroded area from about 3.9% to 1.1%. The same study reported reduced osteoclast viability after 72 hours. In a randomized crossover study of nine postmenopausal women, injected GIP lowered circulating CTX relative to saline from 45 to 120 minutes. Another crossover study measured circulating GIP around 80 pmol/L, about 125 times lower than the nominal concentration in the bone-slice experiment. Circulating concentration and free concentration at bone are different quantities. Neither trial measured fracture prevention. [Bedtime crossover study](https://pubmed.ncbi.nlm.nih.gov/34153529/) · [Receptor-antagonist crossover and measured exposure](https://pubmed.ncbi.nlm.nih.gov/31622777/)

Use 4-CMTB as a mechanistic comparator for a donor-paired resorption experiment alongside vehicle, antagonist and an established antiresorptive. Quantify resorbed area per viable mature osteoclast, same-dose osteoblast mineralization and free concentration in the assay. The data favor this control over a screen based on reductions in resorption alone. Achievable human exposure to 4-CMTB remains unresolved. These GPCR measurements are independent of the held-out tumor-cell predictions.

## Reproduction

The dose forecasts reuse four archived fits of ParticleGAN 0.16.2 under the ALZ Unified v17 configuration, two variants with two seeds each. The checksum, both transport settings and the learning rates are verified against the ALZ reference. The figure readings are approximate. Their coordinates, scales, figure URLs and original file hashes are recorded. No new neural-network fit was needed. [Four original checkpoints](../dose_window/fits/) · [Exact ALZ formulation](../patient_outcomes/formulation.json) · [Figure coordinates](figure_coordinates.json)

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/dose_window/model.py freeze
python -B research/assay_clearance/prefix.py partition
python -B research/assay_clearance/prefix.py freeze
python -B research/assay_clearance/score.py
python -B research/assay_clearance/test_prefix.py
python -B research/assay_clearance/figures.py --check-sources
python -B research/assay_clearance/external_source.py --cache /tmp/prism-dose-source
python -B research/assay_clearance/transfer.py freeze
python -B research/assay_clearance/transfer.py score
```
