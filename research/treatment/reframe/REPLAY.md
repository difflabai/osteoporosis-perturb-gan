# Reproduce the second-lab comparison

[Initial design](https://github.com/difflabai/osteoporosis-perturb-gan/tree/47b6b6e76481aae3a09b5019660c91f13593a0f3/research/treatment/reframe) · [Roster and sparse tests](https://github.com/difflabai/osteoporosis-perturb-gan/tree/2ca0296e2699e190e88cad81a55c67ffd8a9e30f/research/treatment/reframe) · [Numerical record](https://github.com/difflabai/osteoporosis-perturb-gan/tree/d02bddcac22d41ddebd9952a8e73d1dc9d211332/research/treatment/reframe) · [Frozen scores](https://github.com/difflabai/osteoporosis-perturb-gan/tree/8e30ecd7e7ddc78336953419fd04ad5993922860/research/treatment/reframe)

## From the saved tables

From this folder, use Python 3.11, pandas 1.5.3, NumPy 1.26.4, SciPy 1.16.0 and h5py 3.15.1. The site uses the repository report environment.

```sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python3 -B shortlist.py --check
python3 -B compare.py --check
python3 -B judge.py --check
python3 -B -m unittest -q test_reframe
python3 -B ../../build.py --check
python3 -B ../../test_charts.py
```

## From the original files

Download the derived DESeq2 release from [Perturb-Seqr](https://perturbseqr.maayanlab.cloud/download) (Ginkgo reFRAME, revision d1942ab2-51b7-52b9-9d2d-7522275b4fb2). The [Virtual Cell Pharmacology Initiative](https://thevirtualcell.com/) and Ginkgo Datapoints profiled the ReFRAME collection from Calibr-Skaggs at Scripps Research. Also use the [standardized VCPI-0001 and VCPI-0002 files](https://huggingface.co/datasets/anonneurips2026/anonymous-release/blob/f9422b0a271cd68866ee5d66ac3477f25709c245/upload_manifest.tsv). These Ginkgo/VCPI sources are credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We aligned genes, linked structures, transformed the six-level counts and computed scores, coverage, ranks and charts. No endorsement is implied.

Use the [original training environment](../repurpose/requirements.txt), h5py 3.15.1 and pyarrow 22.0.0. Set GX to a writable absolute work folder outside this repository. Set BONE to this checkout. For LUNG use [the lung checkout](https://github.com/difflabai/copd-perturb-gan/tree/b947e237ad0fd03494eb6271417f7d4c22ca92ef) and for NEURON use [the brain checkout](https://github.com/difflabai/alz-perturb-gan/tree/7e1d32acdaf962deaeef9ad1caa463b1e5998632). Prepare the saved [CellGemma and chemical inputs](../growth_transfer/REPLAY.md) and [other-cell profiles](../image_counts/REPLAY.md) under BRIDGE and PRODUCTS. Set TARGETS to the Open Targets 26.09 folder with drug_molecule/00000000.parquet, as in [the earlier registry](../extended/REPLAY.md).

```sh
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0
unset MKL_CBWR
mkdir -p "$GX"
url=https://perturbseqr.s3.amazonaws.com/ginkgo-reframe
curl -fsSL "$url-drug_metadata.parquet" -o "$GX/drug_metadata.parquet"
curl -fsSL "$url.gmt.gz" -o "$GX/sets.gz"
curl -fsSL "$url-deseq2.h5ad.zip" -o "$GX/data.zip"
printf '%s  %s\n' 0b3be1a88484ae16ab5cfbeefe583ff0ea81da24f043f13cb01860914b0e9b8c "$GX/data.zip" | sha256sum -c -
unzip -o "$GX/data.zip" deseq2.h5ad -d "$GX"
hf=https://huggingface.co/datasets/anonneurips2026/anonymous-release/resolve/f9422b0a271cd68866ee5d66ac3477f25709c245
for i in 1 2; do
  name=vcpi_000$i
  curl -fsSL "$hf/$name/${name}_standardized_processed.h5ad" -o "$GX/vc$i.h5ad"
done
python -B get_keys.py "$GX"
python -B register.py --check
python -B response.py development --check
python -B features.py --check
python -B fit.py 22 --check
python -B fit.py 251 --check
python -B shortlist.py --check
python -B response.py listed --check
python -B masks.py --check
python -B check_sources.py --check
python -B compare.py --check
python -B judge.py --check
```

[Source hashes](register.py) pin the structure tables from [PubChem](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest) and the supplementary screen. [The RNA reader](response.py) checks the uncompressed matrix, time, cell type, concentration field and every row ID. [The site](https://thevirtualcell.com/) documents 10 µM at 24 h, and the exported terms specify 10uM. The H5AD identifier ends in 10000.0. We checked the sign of all 255,948 exported up/down gene entries with matching symbols among our 1,200 source rows (1,674 names unmatched). No sign disagreements. Rows with several PubChem identifiers for one parent had identical effects, including missing entries. They contribute only once. The 735 additional IDs had no up/down terms in the export. All 83 of their development or listed rows failed primary coverage. [Orientation audit](orientation.csv) · [Full registry](identities.csv)

## Reading the files

* [All 593](medicines.csv) includes 329 bone-list medicines and 264 from the other searches. `added` denotes the 143 missing the original 10 µM test. `original` denotes 186 with that result. `outside` means outside the bone list. `result` preserves the earlier assessment. `coverage` names the missing-data reason in the new lab. `hit` is the high-level match, `target_call` the earlier one, `repeat` a match in both and `pair_min` a match at both distinct levels within the lower estimate. A blank is unknown. A measured shortfall is zero in these decision columns. `growth` reflects the [earlier PRISM signal](../growth_transfer/prism_features.csv.gz) at 10 µM, with the original call where available. Other growth studies can disagree.
* [New scores by source](listed_ids.csv) and [by drug](listed.csv) use the [development cutoffs](thresholds.csv). `direct` is opposition to the measured direction, `separate` uses generated cells, `external` comes from a different bone cohort. `rank` uses ranks and `signed` uses signed normal scores from raw p values. `closer` compares standardized correlations with three patterns using common genes. `partial` is an unqualified correlation before the coverage rule. [The shorter panel audit](missing_listed.csv) is a sensitivity check.
* [The six-level companion](six_levels.csv) comes from 45,774 standardized rows across 128 plates, with 1,014 solvent wells. Of 3,770 compounds by source name, 3,760 had a PubChem ID. [Five](more_levels.csv) matched the exact catalog entry. Letrozole was the only direct match to our combined family panel. Erlotinib and sertraline hydrochlorides link to their respective parents through explicit catalog relationships. These separate checks use the two named salts. No transfer to a different structure or new donor is assumed.
* [The rankings](scores.csv.gz) use the measured and ParticleGAN inputs and the earlier pretrained networks. Training saw only [eligible development responses](development.csv). [Folds](folds.csv), [proposals](proposals.csv.gz), [weights](weights.csv), [earlier picks](history.csv), [new picks](picks.csv) and [frozen hashes](frozen.json) preserve the ranking. `ParticleGAN` is the reversed-order recovery for seed 22. `ParticleGAN repeat` is seed 251. [Method scores](methods.csv) use ten choices. Unknowns count against coverage. Average precision and Spearman correlation use only drugs with usable measurements. An undefined correlation stays blank. [The bounds](differences.csv) are for the named leader minus the comparator.
* [Additional exposure evidence](exposure_sources.csv) is a hand-reviewed follow-up. Check the sources, units, form and population before transferring any peak. None of these outcomes measures fracture prevention in people.
