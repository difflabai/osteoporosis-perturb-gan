# Which marker would identify a useful osteoclast comparison?

**Keep 4-CMTB as a comparator. Hold TUG-891 as a treatment lead.** The primary ParticleGAN plus CellGemma ranking picked TUG-891 first, and its group showed the least erosion. In a separate assay the **72-hour viability signal was only 42.7% of vehicle**. Fewer viable cells or less metabolic activity could contribute to the result. The corresponding signals for 4-CMTB were 71.7% less erosion with viability at 88.5% of vehicle. A lower signal can be biologically relevant for an antiresorptive. It cannot demonstrate selective suppression of erosion by surviving cells or preservation of bone formation.

![Digitized erosion points against ranks and the separate viability measurements](erosion.png)

## What happened in the comparison?

[Price et al. (2025)](https://doi.org/10.1530/JME-24-0143) measured human osteoclast erosion of bovine bone after 72 hours. At 10 µM, **all four agonists** cleared the 20% erosion screen. All 12 one-slot rules thus have one hit, zero misses and zero unknowns. The [locked lists](https://github.com/difflabai/osteoporosis-perturb-gan/blob/3ece1a8/research/rounds/2026-12-12-ffar4-erosion/picks.json) include four different agents. [Overlap](overlap.csv) · [Outcomes](../../../rounds/2026-12-12-ffar4-erosion/outcomes.csv)

| Probe | Eroded surface | Less erosion vs vehicle | With antagonist | Viability signal vs vehicle | Lower TRAP activity | With antagonist |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TUG-891 | 0.83% | 79.2% [76.5, 81.8] | −28.4% | 42.7% | 28.8% | 11.9% |
| 4-CMTB | 1.13% | 71.7% [69.0, 74.3] | 30.7% | 88.5% | 35.7% | 16.7% |
| Zaprinast | 1.71% | 57.1% [54.4, 59.8] | −17.5% | 65.8% | 32.0% | 12.0% |
| DL-175 | 2.00% | 49.8% [47.1, 52.5] | 47.1% | 105.3% | 22.8% | 26.5% |

Shared vehicle erosion was approximately 3.99%. Both antagonist columns give the decrease relative to the respective vehicle, so a negative number means activity above vehicle. TRAP is an enzyme signal with separate vehicle groups and 7, 5, 6 and 5 visible points per condition respectively. Each erosion group has five visible points. Brackets vary the readings ±2 native pixels with a common zero. They omit biological sampling variability. The study did not randomize people to treatments or measure fractures. [Measurements and reading bounds](assays.csv) · [Digitized points](digitized.csv)

**Viability changes the interpretation.** The HEK293 screen in Figure 1A and the early primary-cell assay in 1C miss the later decrease. Figure 1E and the Results section describe the relevant 72-hour exposure despite the broad heading of the figure. In that assay, [all three TUG-891 points](viability_points.csv) are below the normalized vehicle. The study also flags zaprinast. With just three points, no significant loss for 4-CMTB or DL-175 does not establish equivalence. DL-175's erosion signal barely changed with the antagonist. Do not divide erosion by viability across different samples. Figure 5A tests the presence of bone slices. [All three viability panels](viability.csv)

**A figure detail worth checking with the authors.** The quantitative graph is marked D in the PDF and described as E in the Figure 5 legend. We kept the red lines as fixed in the protocol. The legend calls them medians. In the nine relevant groups, their positions are within 0.51 pixels of the visible arithmetic means. Six are incompatible with the visible medians under the reading bounds. For example, DL-175's visible median gives 32.4% less erosion against the visible vehicle median, versus 49.8% using the lines. No conclusion about how the plot was created follows from digitization. [Summary check](summaries.csv) · [Draft request](query.md)

- With point medians, reductions are 79.9%, 66.9%, 44.6% and 32.4% in the same order. All pass 10% and 20%. All red summaries pass 30%. At 30% DL-175 is unresolved by point medians. The two touching vehicle points allow ±4 pixels each. The distinct group order survives these bounds.
- If the same five donors contributed to both arms, every possible pairing favors each agonist over vehicle on erosion. In contrast, **three to four of five** favor TUG-891 over 4-CMTB at the read centers, or three to five allowing reading error. [All pairing bounds](permutations.csv) assign no donor identities. Cells and points across assays cannot be added as independent donors.
- This is a different comparison from the earlier 39.2% mean of paired reductions. We have no cross-study donor linkage, and [the earlier exposure labels differ](../clarification.md). The two figures cannot give a dose response.

## Did the ranker help?

**No reliable advantage.** Conditional ParticleGAN 0.18.0 plus CellGemma alone identified the strongest erosion summary. It placed 4-CMTB last and got four of six pairs right, versus three for the empirical reference. Nine of the 24 permutations match or exceed four pairs. Twelve match or exceed the gain over the empirical reference. Measured nuclear signal and the prior erosion regression also got four right. Omitting seed 127 changed the primary choice. The required six pairs and stability both fail. [All orders, omissions and probabilities](order.csv) · [Every rule comparison](gains.csv)

The exposure check fails as well. Both FFAR4 probes beat the FFAR1 probe on the primary model in four of six configurations, including the complete prediction. That pattern held in only one of six configurations on the direct reference. Neither analysis can determine the earlier concentration. No compound clears the full advancement conditions. The missing evidence is preserved function in viable cells, preservation of formation and tolerable free tissue exposure, followed ultimately by a human fracture comparison.

The source measurements above were digitized, reorganized and replotted from [Price et al., J Mol Endocrinol 74, e240143](https://pmc.ncbi.nlm.nih.gov/articles/PMC12023344/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The rankings, uncertainty checks and interpretation are ours.

## Calibration history

The [TUG-891 erosion result](../README.md) prompted a second question. In a separate published panel with four nonpeptide agonists, which one would each rule have picked at a common concentration? This is a retrospective calibration. We know the authors’ conclusions. We fixed the [comparison](PROTOCOL.md) and [one-slot rule](ALLOCATION.md) before our own extraction of Figure 5E. An archive check during inference found [PR 47](https://github.com/difflabai/osteoporosis-perturb-gan/pull/47), which had already discussed the study. We saw an approximate 4-CMTB effect in that report after the rules were fixed. It would be incorrect to call this a blind test. The treatment question remains whether a decrease in erosion can be replicated at tolerable exposure with viable cells and preservation of bone formation.

## What would two simple rules choose?

The [receptor abundance rule](abundance.csv) picks DL-175 because the GPR84 measurement was highest in the untreated eight-donor day-nine data. The [direct imaging rule](imaging.csv) instead picks 4-CMTB by the smallest relative nuclear signal. **The difference between the first two imaging choices is too small to resolve from the figure.** The measured imaging response uses the same study as the erosion measurement. It has an information advantage over the forecasts.

| Agonist | Receptor | Donor points visible per group | Decrease in nuclear signal | Figure reading range | Decrease with antagonist present |
| --- | --- | ---: | ---: | ---: | ---: |
| 4-CMTB | FFAR2 | 4 | 32.2% | 28.1 to 36.2% | −2.7% |
| Zaprinast | GPR35 | 4 | 30.9% | 26.7 to 35.1% | 1.6% |
| TUG-891 | FFAR4 | 5 | 25.6% | 21.5 to 29.6% | −1.9% |
| DL-175 | GPR84 | 3 | −2.1% | −6.5 to 2.0% | 4.4% |

These are our estimates from [Price et al., Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC12023344/#fig4), published under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each value uses the red median of the donor summaries in the right-hand plot relative to that panel's own vehicle. Negative numbers indicate higher signal. We read images at native resolution and moved both line centers and the shared zero by up to two pixels. This describes reading sensitivity only. Dense points in the adjacent cell plots are not extra donors. The counts across comparisons are not additive.

## What do the models see?

The [eight exposures](panel.csv) include three different concentration assumptions for TUG-891 and the two mechanistic controls from [the receptor comparison](../ligands/README.md). Only the four single compounds at 10 µM in the table have this matched erosion comparison. Neither FFAR4 nor FFAR1 appears in the top thousand prompt genes. Both are in the original full profiles. [Coverage](coverage.csv). A projected change can reflect other genes. The score does not measure receptor engagement. We include the [full reconstructed RNA](../../current_v17/FULL_RNA.md) as secondary evidence only. It had already missed the test of prediction in new donors.

## What did inference select before the erosion comparison?

The [joint ParticleGAN 0.18.0 model with CellGemma](forecast.csv) picked **TUG-891**. Omitting seed 127 switched its choice to zaprinast. It already fails the stability requirement. The measured mean, empirical reconstruction and separately trained ParticleGAN reference picked DL-175, as did all four whole-expression rules. The model based on prior erosion instead picked zaprinast. [All twelve selections and omissions](allocation.csv)

The [concentration identification check](identification.csv) failed. The 10 µM predictions matched on all six attempts, compared with two at 0.01 µM and zero at 0.001 µM. Neither lower concentration can be resolved by this test. Of [60 decoded sequences](decoding.csv), 56 reached the 8,192-token limit. These include two blanks for each seed and profile. The [mechanism checks](checks.csv) use TUG-1197 and TUG-905 separately from the erosion comparison.

## Replay the inputs and marker comparison

Use the [parent data and downloads](../README.md#replay), [treatment packages](../../requirements.txt), Poppler pdfimages and the [original PDF](https://pmc-oa-opendata.s3.amazonaws.com/PMC12023344.1/PMC12023344.1.pdf). Set `NEURON` and `AIRWAY` to checkouts of the [Alzheimer’s](https://github.com/difflabai/alz-perturb-gan/pull/166) and [COPD](https://github.com/difflabai/copd-perturb-gan/pull/120) branches. The driver verifies shared inputs from [the genistein panel](../../genistein/model/README.md), structures, the frozen Google snapshot and reconstructed vectors. `CACHE` is a folder for PubChem records.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B probes.py "$CACHE" "$AIRWAY"
python -B basis.py "$OSF" "$BONE"
python -B run_probes.py "$NEURON" "$AIRWAY" both --plan
python -B imaging.py "$DATA/PMC12023344.1.pdf"
python -B run_probes.py "$NEURON" "$AIRWAY" osteoclast
python -B allocation.py
python -B erosion.py "$DATA/PMC12023344.1.pdf"
python -B viability.py "$DATA/PMC12023344.1.pdf"
python -B plot_erosion.py
python -B -m unittest test_probes test_whole test_allocation test_erosion
```

The [imaging extraction](imaging.py) opens page 9 only. [Allocation code](allocation.py) requires complete forecasts, both simple comparators and every specified omission. The [erosion analysis](erosion.py) uses the original summary extraction rule and adds sensitivity analyses using [hand readings](points.py). [Viability](viability.py) comes from page 5. Run from this directory.
