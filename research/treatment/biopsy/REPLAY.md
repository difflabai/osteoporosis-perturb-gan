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
