# How to check the bone formation experiments

[Read the findings](FORMATION.md) · [Comparison that motivated the work](COMPARATORS.md)

## What was fixed when?

The two fracture results were known before training. Each follow-up has its own decision. An encouraging follow-up cannot change a failed earlier decision.

| Question | Record before scoring | Result |
|---|---|---|
| Can a bone-forming profile recognize maturation in new donors? | [Training design](https://github.com/difflabai/osteoporosis-perturb-gan/commit/f4d4edf34941c00be8f36af7b257a06e776c6ad5) · [Predictions for all folds](https://github.com/difflabai/osteoporosis-perturb-gan/commit/16dfa5a1179ffd23db2491f00c149815dfa24257) | [Held out and external](formation/decision.json) |
| Does the receptor change repeat in other cells? | [Time course](https://github.com/difflabai/osteoporosis-perturb-gan/commit/811ce3c5646e9aa545e210fd099885c1462604e2) | [Nine series](formation/timecourse/decision.json) |
| Does the score track two medicines? | [Human test](https://github.com/difflabai/osteoporosis-perturb-gan/commit/373381c9159488574e6b211401549d85952e11d9) | [Two studies](formation/biopsy/decision.json) |
| What if the model saw only the six shared markers? | [Coverage](https://github.com/difflabai/osteoporosis-perturb-gan/commit/e408dc56e1f93757a3da36dfd6dfde702d752091) | [Omissions](formation/coverage/decision.json) |
| Does the focused score transfer to another condition? | [Paired test](https://github.com/difflabai/osteoporosis-perturb-gan/commit/97af91cedd8ac6decb6552a301d6dde435ddaddb) | [Six paired biopsies](formation/paired_lesions/decision.json) |

We used the [published release](RELEASE.md), the ALZ network sizes, Unified v21 and the same corrected label schedule as the other projects. For each training split we selected 256 genes and fitted eight principal components without reserved donors. For each contrast we used the training reconstruction to return from those eight components to all measured genes. The direct comparison skips compression. Two seeds, three checkpoints, multiple visits and bootstrap draws never add donors. [Training plan](FORMATION_PLAN.md) · [All folds](formation/folds.csv) · [All profiles](formation/profiles.npz)

## Replay from a checkout

Use Python 3.11 and the [project packages](../requirements.txt). From `research/treatment/current_v17` set `RAW`, `HGNC` and `BIO` to separate directories outside this checkout. Install the released wheel, leave older historical experiments alone and use a single thread. The first command group uses only committed data.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONHASHSEED=0 PYTHONPATH=..:../trial_effects
python -B formation_human.py --check
python -B formation_coverage.py --check
python -B formation_pairs.py --check
python -B -m unittest test_formation test_formation_pairs
```

### Public inputs

* For `HGNC`, use the [same gene table as the blood check](BLOOD.md) from 12 December 2026, `hgnc_complete_set.txt` with SHA-256 `806c55f9a3527fe220c9d99846677181534529f1231c76e97c015eaa51b96eed`. The live file can change.
* Populate `BIO` with the seven [biopsy inputs](../biopsy/sources.csv) using `python -B ../biopsy/datasets_geo.py "$BIO" --download`. Keep the two fractions separate.
* In `RAW` use [GSE200492](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE200492) for training ([20 donors](https://pmc.ncbi.nlm.nih.gov/articles/PMC10888757/)), [GSE185951](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE185951) for the independent five-donor test, [GSE226565](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE226565) for the time course and [GSE250355](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE250355) only for the paired transfer control. Keep the filenames below. The original count and metadata files remain outside Git. Refreshes of GEO metadata can change a checksum and should trigger review.

```sh
set -eu
geo=https://ftp.ncbi.nlm.nih.gov/geo/series
fetch_formation_file() { curl --fail --location --retry 3 "$1" --output "$RAW/$2"; }
fetch_formation_file "$geo/GSE200nnn/GSE200492/suppl/GSE200492_logCPM-normalized.txt.gz" GSE200492_logCPM-normalized.txt.gz
fetch_formation_file "$geo/GSE185nnn/GSE185951/suppl/GSE185951_hMSCdonor_normalized_counts.txt.gz" GSE185951_hMSCdonor_normalized_counts.txt.gz
fetch_formation_file "$geo/GSE226nnn/GSE226565/suppl/GSE226565_raw_counts.tsv.gz" GSE226565_raw_counts.tsv.gz
fetch_formation_file "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE226565&targ=gsm&form=text&view=full" GSE226565.samples.txt
fetch_formation_file "$geo/GSE250nnn/GSE250355/matrix/GSE250355_series_matrix.txt.gz" GSE250355.matrix.gz
fetch_formation_file "$geo/GSE250nnn/GSE250355/suppl/GSE250355_CPM_TMM_counts.txt.gz" GSE250355_CPM_TMM_counts.txt.gz
file=GSE250355_raw_counts_GRCh38.p13_NCBI.tsv.gz
fetch_formation_file "https://www.ncbi.nlm.nih.gov/geo/download/?type=rnaseq_counts&acc=GSE250355&format=file&file=$file" "$file"
```

### Recompute and compare

```sh
python -B formation_fit.py "$RAW" --prepare --check
python -B formation_profiles.py "$RAW" "$HGNC" --check
python -B formation_eval.py "$RAW" --check
python -B formation_followup.py "$RAW" --check
python -B formation_human.py "$BIO" --check
python -B formation_coverage.py "$BIO" --check
python -B formation_pairs.py "$RAW" "$HGNC" --check
```

To repeat every optimization step use `python -B formation_fit.py "$RAW" --check` with no `--prepare`. That compares all saved arrays including model weights. Each of our 40 CPU refits reproduced every saved array. Other linear algebra libraries or CPUs may produce rounding differences. Check the generated rankings separately from byte identity.

The [treatment checks](FORMATION_HUMAN_PLAN.md) order people across groups. The [paired check](FORMATION_PAIR_PLAN.md) uses changes within a person. We verified each second count file column by reciprocal expression matching outside the 18 named genes. We retained all [marker omissions](formation/paired_lesions/summary.csv). No column order, age, sex or genotype was used to infer who received treatment.
