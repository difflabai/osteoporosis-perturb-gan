# Which marker would identify a useful osteoclast comparison?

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
python -B -m unittest test_probes test_whole test_allocation
```

The [imaging extraction](imaging.py) opens page 9 only. [Allocation code](allocation.py) requires complete forecasts, both simple comparators and every specified omission. Erosion is held until all picks are committed.
