# What would separate FFAR4 from FFAR1 in the bone erosion result?

**Compare TUG-891 with TUG-1197 and TUG-905 before prioritizing any new molecule.** First [resolve the exposure](../clarification.md). The measured response to TUG-891 in five donors justifies finding out whether a chemically distinct FFAR4 agonist gives the same effect. We found no confirmed selective replacement in either held comparison. The two reference compounds were already known when we [froze the experiment](PROTOCOL.md).

## Which result could change the decision?

- **Second FFAR4 probe.** [TUG-1197](https://pubmed.ncbi.nlm.nih.gov/27570890/) has human FFAR4 EC50 values of 123–234 nM in the [source records](controls.csv). There is [separate evidence of no detected FFAR1 activity](https://pmc.ncbi.nlm.nih.gov/articles/PMC5582618/). A missing FFAR1 EC50 entry cannot by itself prove selectivity. An antagonist IC50 cannot substitute for agonist testing.
- **FFAR1 probe.** [TUG-905](https://theses.gla.ac.uk/8144/) has recorded human FFAR1 EC50 values of 9–46 nM and a human FFAR4 value of 43,652 nM. Like the other reference, these values come from transfected cells and differ by assay. [TUG-891](https://pmc.ncbi.nlm.nih.gov/articles/PMC3807074/) varies across assays, with paired values of 158 and 33,884 nM for FFAR4 and FFAR1 in the held mass readout.
- **Decision.** Give FFAR4 higher priority only if both FFAR4 probes reduce erosion per surviving mature cell in independent human donors, the FFAR1 probe separates, and the effect tracks measured engagement. Similar results for all three compounds would leave the mechanism unresolved. Fewer cells alone, reduced formation, or lack of tolerable active exposure would block advancement. There is no established human free bone exposure or fracture benefit for these probes in this analysis.
- GW9508 favors FFAR1 in these records. Fasiglifam has [liver safety concerns](https://pubmed.ncbi.nlm.nih.gov/31066974/). The fatty acids have incomplete or overlapping activity in this table. Phytosphingosine has [separate airway evidence](https://pmc.ncbi.nlm.nih.gov/articles/PMC12394999/) and no matching EC50 entry here. None can be credited with the [observed osteoclast result](../README.md).

## What did the models recover?

We trained separate chemical models on 719 and 1,739 distinct pre-2020 parents for FFAR4 and FFAR1. These tests concern **human receptor activity**. They cannot establish exposure, viability, bone or airway function. Neither CellGemma nor ParticleGAN supplied these chemical predictions. [Predictions and five choices per rule before opening responses](https://github.com/difflabai/osteoporosis-perturb-gan/commit/ae27b99) · [Readings](readings.csv) · [All choices](chosen.csv)

Confirmed passes are shown first. Parentheses count uncertain results *in addition* to confirmed passes.

| Study and threshold | Full test set | TUG-891 similarity | Three neighbors | Kernel ridge |
| --- | ---: | ---: | ---: | ---: |
| [Dynamic mass](https://doi.org/10.1016/j.bmcl.2020.127650), both receptors | 0/24 (+4) | 0/5 (+1) | 0/5 | 0/5 (+1) |
| [Inositol phosphate](https://doi.org/10.1021/acsmedchemlett.2c00160), both receptors | 0/48 | 0/5 | 0/5 | 0/5 |
| [Calcium](https://patents.google.com/patent/US11261186B2/en), FFAR4 alone | 354/580 (+186) | 2/5 (+2) | 3/5 (+1) | 4/5 (+1) |

For paired tests we required FFAR4 EC50 ≤300 nM and FFAR1 EC50 ≥3,000 nM. The mass assay’s four unresolved readings are reported as <100,000 nM at both receptors in ChEMBL. The two inositol phosphate hits at 150 nM for FFAR4 also had FFAR1 values of 140 and 160 nM. This study of allosteric modulation covers one connected chemical family. Without a confirmed selective positive among these 72, we cannot tell which rule would retrieve one.

**Why four of five is inconclusive.** The patent reports bands. ChEMBL lists the 200–2,000 and 2,000–20,000 nM groups at 1,100 and 11,000 nM. We retained the [database analysis](hits.csv), then restored the [source intervals](patent_intervals.csv) above. The first band straddles 300 nM. Either baseline could tie ridge. None of the 354 below 200 nM is guaranteed below 30 nM. The five ridge choices belong to the same connected component as 519 other structures. The [lower bound](patent_gains.csv) on the additional number recovered over either baseline is at most zero. This assay has **no FFAR1 measurement**.

Across five training subsets, quarter, half and full ridge fits found means of 4.0, 4.4 and 4 confirmed calcium hits in five, versus 3.8, 4.2 and 3 for neighbors. More training data did not consistently help. In the [comparisons on exact entries](relations.csv), ridge correlations with FFAR4 potency were 0.62 over 20 mass entries and 0.28 over 48 phosphate entries. The corresponding FFAR1 correlations were −0.62 over eight and −0.20 over 48. The patent’s nominal correlation uses two assigned levels, with no exact values in the original. [Learning curves](patent_hits.csv) · [Paired cluster resampling](gains.csv) · [Assay-specific results](observed.csv)

## Replay

Use [the research environment](../../requirements.txt), Python 3.11 and an empty cache directory in `$FFA`. [PubChem](https://pubchem.ncbi.nlm.nih.gov/docs/pug-rest) provides reference structures. ChEMBL 37 data are from [EMBL-EBI](https://www.ebi.ac.uk/chembl/) under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The ChEMBL-derived tables carry the same license. We standardized structures and responses, grouped into families and added estimates and labels. A changed API release can break the [pinned counts or hashes](hashes.csv).

```sh
cd research/treatment/ffar4/ligands
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B records.py "$FFA" --names
python -B records.py "$FFA"
python -B rank.py "$FFA"
python -B records.py "$FFA" --test
python -B evaluate.py "$FFA"
python -B -m unittest test_controls
```
