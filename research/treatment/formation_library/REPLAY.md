# Replay the bone shortlist comparison

The [plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/051cbe7e83a7a463ce82b7a920d4d54ed1981c3a), [identity rules](https://github.com/difflabai/osteoporosis-perturb-gan/commit/f606a00d08a09f271184c21a7b33591674552400), [features](https://github.com/difflabai/osteoporosis-perturb-gan/commit/d4ed0445cedb9a49081c1a3ab7db68a9fd78aeb5) and [predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/da4b87ddaa4907cae2db1e162854370f96e95bb9) were recorded separately. The paper and named compounds were known. These tests can reject a weak way of picking candidates. They cannot establish efficacy or independent validation.

## Verify archived data

Use the same Python 3.11 environment as the [earlier bone comparison](../wider_tests/REPLAY.md). Set LUNG, BONE and NEURON to the roots of the COPD, osteoporosis and Alzheimer’s repositories, with their wider_tests directories. From this directory the archived replay uses CPU only.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONHASHSEED=0
sha256sum --quiet -c SHA256SUMS
python -B resolve.py --check
python -B confirm.py --check
python -B rna.py --check
python -B states.py
python -B predictors.py --check
python -B outcome_check.py --check
python -B -m unittest test_library
python -B ../../build.py --check
```

## Match the original sources

1. Download [the supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC8962348.1/biomedicines-10-00426-s001.zip) and the [article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC8962348.1/PMC8962348.1.xml) to the same directory. Use `python -B library.py DIRECTORY --check` with pdftocairo and `python -B paper.py DIRECTORY/PMC8962348.1.xml --check`. We verify the hashes, 16 racks, 80 positions per rack, reported coordinates, names and categories. See [Figure 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC8962348.1/biomedicines-10-00426-g002.jpg) and [Table 1](https://doi.org/10.3390/biomedicines10020426). The other 1,269 positions were off the list. Their actual enzyme readings are unknown here.
2. Use the [saved name mappings](mapping.csv), ChEMBL 37 and the LINCS metadata in the earlier comparison. To rebuild the dictionary use the SQLite database with `resolve.py --db PATH --check`. To refresh the [PubChem responses](pubchem.csv.gz), run `fetch.py DIRECTORY` only in a disposable copy. Live name lookups can change. [Conflicting material](IDENTITY.md) stays out. We group the 980 retained primary positions into 974 compounds. The 1,057 keys include a separate replay of the initial dictionary. They must never be used as a single test pool.
3. Set LINCS as in the earlier replay. To re-extract the drug data run `rna.py --cache PATH --extract --check` with a separate cache. To repeat inference use the [CellGemma environment](../wider_tests/REPLAY.md) and `states.py --cache PATH --check`. We ran 3,171 new prompts and reused three references. Cell profiles came from the original [ParticleGAN formulation](../current_v17/RELEASE.md). Every rule uses the same measured labels in a given comparison.
4. Chemical families were recalculated on the union of the earlier and new structures. [Training exclusions](training.csv) supersede the preliminary separate family IDs in compounds.csv. Keep only the earlier 72 signaling compounds as potential training labels, withhold every chemical relative of each test drug and keep prompt levels at 3 µM for earlier and 10 µM for the current study. The primary combination equally weights the percentile ranks of a chemistry and generated-cell model and the reversed four-gene warning score. Those four genes are inferred from the measured genes. [Other scores](axes.csv) include each leave-one-gene-out version. The two measured genes are COL1A1 and SPP1.
5. Interpret a leaderboard pass only as inclusion in the reported eleven. The first-five probability uses a hypergeometric distribution with 550 entries and five positives. The chance of missing every positive in ten random choices is 1 minus the probability of one or more. Resample full chemical families with replacement, holding predictions fixed, for intervals. [Full decision](decision.json) · [Ranks in every comparison](predictions.csv.gz) · [Shared picks](overlap.csv).
