# Could lab timing explain an encouraging bone result?

**We can’t rely on this blood score to choose a drug.** ParticleGAN identified the sample with lower bone density in 86% of pairs within one study and 53% in the next. The first study processed most of the two groups on different days.

![First study, later scan 94% and ParticleGAN 86%. Second study, later scan 49% and ParticleGAN 53%.](../../../docs/blood-test.svg)

We checked the time the lab scanned the gene chips. These dates describe sample processing. They tell us nothing about when a patient had a bone density scan.

## What happened to the original 86%?

We trained on blood monocytes from 20 postmenopausal women with low bone density and 20 with high density in [GSE56815](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE56815). Moving from half to full training raised the held-out score from 78% to 86%. The average measured difference alone got 89%.

In 42 postmenopausal women from [GSE56814](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE56814), ParticleGAN put the sample with lower density higher on the risk score in **220 of 416 pairs** (53%, 95% interval 34–72%). The average got 232 (56%). Half is chance. The two further tests got 38% in [26 younger women](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE7158) and 40% in [ten women](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE62402). These archives don’t establish whether all participants are distinct. We didn’t add their counts.

## A shortcut in the training data

1. **Check the dates.** Only two of 19 days in the first study included both groups. Only four of 400 pairs shared a day. Simply choosing the later scan identified the low-density sample 94% of the time, versus 49% in the second study. This is a descriptive comparison across all pairs. A separate test that used the labels of training samples from the same day, falling back to the training proportion, averaged 86% and 64% in the two studies.
2. **Compare samples processed together.** None of the four pairs remained together within a held-out fold. We couldn’t do our planned three-way split by date in that group. In the second study, 18 of 416 pairs shared a day. The frozen ParticleGAN score got 10 of 18 right and the average got 12. The 18 pairs share 22 samples. Retraining in the second study and withholding entire days gave 37% overall, with eight of 18 same-day pairs right.
3. **Remove measured lab effects.** The main set of 18 technical control probes gave 49%. A separate set of 24 gave 74%. Removing two major patterns from those 24 brought the model from 86% to 72% inside the first study and from 53% to 50% in the second. Adjusting for the main set gave 82% and 52%. These checks can also remove real differences. They cannot tell us how much signal came from processing.
4. **Double the training sample.** Adding women before menopause brought the outside score to 63% (45–80%). The simple average also scored 63%. On the 18 same-day pairs the model still got 10 right. Training and testing with both menopausal groups together in the first study gave 84% when holding out whole days. That comparison changes the population and leaves only 11 same-day pairs.

[Scan-day plan](BLOOD_DATES.md) · [Dates and overlap](blood/timing/layout.csv) · [Date-only checks](blood/timing/timing_only.csv) · [All models and pairs](blood/timing/results.csv) · [Technical controls](blood/controls/diagnostic.csv) · [Adjusted results](blood/controls/check.csv) · [Other groups](blood/outside.csv)

**What would change the decision?** We need a comparison with both density groups represented on the same processing days and enough new days to hold out. Before advancing pitavastatin, azacitidine or raloxifene on an RNA signal, check bone breakdown, bone formation and cell health at a credible exposure. The outcome that matters is fewer fractures with tolerable harms.

## Did ParticleGAN learn the difference?

Yes, within the limits of the input we gave it. On 7,818 shared genes, we ranked RNA abundance within each sample. We fitted the 256 most variable genes, eight components and a mapping back to all genes on training samples alone. At full training size, average agreement with the direction in those eight components was **95%** by cosine similarity. Perfect alignment would be 100%. This measures agreement with training data. The [outside comparison](blood/transfer.csv) is what tests usefulness.

We used [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) with Unified v21 and [both labels in each update](LABELS.md). We kept three folds, two training sizes, two seeds, all 12 main fits and the 750, 1,500 and 3,000 update readings. Including sensitivity checks, we ran 60 fits. They add no people. We compare with the observed difference, the same eight components without the generator and the difference using every training sample. None of the paired 95% ranges on the main outside test ruled out a tie with any of the three.

The intervals use 5,000 resamples of the evaluation participants or arrays, preserving the outcome groups. The same draws compare the methods. They hold the trained models fixed and do not account for earlier searches. We use the archive’s preprocessing and cannot rule out effects shared across samples. The [follow-up questions](BLOOD_FOLLOWUP.md) came after we saw the main result. A separate [drug test](BLOOD_RULES.md) uses CellGemma. No drug responses entered these disease scores.

[Original plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/8b21bf65ca14fc12a9f649fcf7abfb0be1093f7b) · [Saved models and directions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/646b6f76cdaecadc49f0b2239e1aefc732de1585) · [Checks fixed before evaluation](https://github.com/difflabai/osteoporosis-perturb-gan/commit/3c580f4ebfb671b496b338bad78b96d046680bfa) · [First results](https://github.com/difflabai/osteoporosis-perturb-gan/commit/ed4715d9b4a382efc312b56d9813f00d8a81b512) · [Learning curve](blood/validation.csv) · [Training agreement](blood/tracking.csv) · [Paired differences](blood/paired.csv)

<details>
<summary>Reproduce the comparison</summary>

From this directory use Python 3.11 with the [pinned packages](../requirements.txt). The first two commands check the published files without downloading any individual samples.

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B -m unittest test_blood
python -B blood_chart.py --check
```

Keep the archives and participant data outside the repository. Use a new private `CACHE` folder. Put [OP3](../donor_check/REPLAY.md) `GSE279945_sc_counts_processed.h5ad` in `OP3`. Only untreated control wells supply cell profiles here. Set `GEMMA` to the [frozen snapshot](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) for its gene list. In `RAW`, use the [HGNC table](https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt) from 12 December 2026, [GEO series matrices](https://ftp.ncbi.nlm.nih.gov/geo/series/) and [platform annotations](https://ftp.ncbi.nlm.nih.gov/geo/platforms/) for GSE56815, GSE56814, GSE7158 and GSE62402, with GPL96, GPL5175 and GPL570. Use the compressed matrix and annotation files unchanged. Check [file names and SHA-256](blood/data.json). For the [exon array](https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPL5nnn/GPL5175/soft/GPL5175_family.soft.gz), extract the first platform table to `GPL5175.table` between the two table markers, including the header and preserving the line endings. The headers script retrieves just the first 64 KiB of each compressed public array file.

```sh
umask 077
python -B blood_vehicle.py "$OP3" "$CACHE"
python -B blood_data.py "$RAW" "$CACHE" "$GEMMA" --check
python -B blood_fit.py "$CACHE" --lock --check
python -B blood_axes.py "$CACHE" --check
python -B blood_subsets.py "$RAW" "$CACHE" --lock --check
python -B blood_validate.py "$RAW" "$CACHE" --check
python -B blood_controls.py "$RAW" "$CACHE" --diagnostics --check
python -B blood_controls.py "$RAW" "$CACHE" --lock --check
python -B blood_controls.py "$RAW" "$CACHE" --score --check
python -B blood_headers.py "$RAW" "$CACHE"
python -B blood_dates.py "$RAW" "$CACHE" --info --check
python -B blood_dates.py "$RAW" "$CACHE" --lock --check
python -B blood_timing.py "$RAW" "$CACHE" --check
```

These commands use the released model states. To retrain, also run the four commands with `--lock --check` a second time, removing just `--lock`. The CPU fits use deterministic settings. Reproducing every bit also depends on the numerical libraries and hardware.

</details>
