# From the saved cultures to a new biopsy

Use Python 3.11 with the [research packages](../requirements.txt), the [current source files](../current_v17/README.md) and a local folder outside the repository for the seven [public source files](sources.csv). Keep the tissues separate.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export GEO_DATA=/path/to/local/biopsy
export OSTEO_DATA=/path/to/local/osteoclast
python -B datasets_geo.py "$GEO_DATA" --download
python -B reference.py "$OSTEO_DATA"
python -B measure.py "$GEO_DATA"
python -B turnover.py "$GEO_DATA"
python -B -m unittest test_biopsies
```

The reference command replays all three folds and both seeds in both ParticleGAN 0.18.0 variants, reconstructing 19,482 genes and checking the older published vectors. For the small clinical files, the loader verifies checksums, labels and exact sample names including their prefixes. Its treatment comparison never assumes that count columns are in metadata order or that samples in two files correspond by their numeric suffixes. Values of undefined standardized differences and their resamples are omitted and the available counts reported. With default flags the scripts compare against the committed tables.

## Estradiol response transfer

Work with the three project checkouts and exact models in the [family comparison](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/mechanisms/REPLAY.md). Use its environment, local training partition and chemistry caches. That step needs only training responses. Use the original GSE72815 files from the public manifest. The only additional inference uses the frozen parent at both THP1 states and their blanks. The 12 predictions per cell context and the two known cellular responses are in [transfer.csv.gz](transfer.csv.gz).

```sh
python -B estradiol.py --prepare
python -B estradiol.py
python -B measure.py "$GEO_DATA" --estradiol
python -B tissue.py "$GEO_DATA"
python -B -m unittest test_estradiol test_biopsies
```

Use `python -B estradiol.py --forward --device cuda:0` to check GPU inference on matching hardware. The default replay verifies the committed inputs and recomputes forecasts. For a first registration add `--write` to generation and commit the prediction hashes and files before measuring the older treated and untreated groups. Add `--write` to the two measurement commands only when rebuilding the committed outcomes.

The [post hoc symbol check](symbol_check.py) reads the pinned [HGNC snapshot](https://github.com/difflabai/copd-perturb-gan/blob/research/treatment-focus/research/treatment/decline/DATA.md) as `hgnc_complete_set.txt` in the parent of `$GEO_DATA`. It rejects ambiguous mappings and checks the original result first.

```sh
python -B symbol_check.py "$GEO_DATA"
python -B figure.py
python -B -m unittest test_symbols
```
