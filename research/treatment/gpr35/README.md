# What a receptor screen changes for osteoporosis

**Keep GPR35 as a mechanistic question. No drug earned an osteoporosis retest on these results.** The structure model retrieved five potent agonists in five tries in a medicinal chemistry series. A similarity rule did just as well. The two methods then found zero of two high signals in a broad library. Both signals had weak dose-response results. The more important gap is whether a measured reduction in bone resorption can be separated from loss of viable cells.

## Why pursue this receptor at all?

A [human osteoclast study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12445851/) reported less resorbed area after treatment with TC-G 1001 or zaprinast. Blockade and knockdown supported GPR35 involvement. Both agonists increased apoptosis. Reduced activity could follow from having fewer living cells. This is a useful control for distinguishing inhibition of function from cell loss. It does not establish fracture prevention.

We found GPR35 RNA in 8/8 mature day 9 samples and 8/8 osteoclast-like samples. Median expression declined from 95.9 counts per million at day 0 to 4.4 at day 9 in the first study. Only five people had both times, and it fell in all five. In another dataset the osteoclast-like median was 0.87. We also detected the transcript in both sets of four samples from a third study on its own normalization scale. These are RNA measurements. They do not quantify accessible protein, selectivity or the response to an agonist.

The gene is represented in the decoder and both measured reference vectors. It is absent from both 1,000-gene source prompts and the stable network reference. The receptor was a functional lead from the published experiment. It was not discovered by CellGemma. [Expression](marker_expression.csv) · [Five pairs](marker_paired_expression.csv) · [Prompt and network coverage](marker_coverage.csv)

## Did machine learning improve selection?

The [design](PROTOCOL.md) and [ranked lists](https://github.com/difflabai/osteoporosis-perturb-gan/commit/28a62ef) preceded inspection of the held-out responses. The Tanimoto kernel ridge model used 255 distinct historical chemical connectivities. The closest-neighbor rule used 68 historical positives. The third rule counted ionizable acid groups.

| Outside measurement | Positives overall | Model | Nearest positive | Acidity | Expected by chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| Agonist EC50 ≤1 µM, newer series | 48/66 | 5/5 | 5/5 | 2/5 | 3.64/5 |
| Same, below 0.60 similarity to training | 36/52 | 5/5 | 5/5 | 3/5 | 3.46/5 |
| ≥50% of maximum, [EUbOPEN screen](https://doi.org/10.6019/CHEMBL5209801) | 2/434 | 0/10 | 0/10 | 0/10 | 0.046/10 |
| Same, below 0.60 similarity to training | 2/433 | 0/10 | 0/10 | 0/10 | 0.046/10 |

**The five hits have one common limitation.** All five model selections belong to one connected chemical cluster at 0.60 similarity. Three overlap the nearest-neighbor picks. On the exact measurements across 62 parents the model's rank correlation was 0.460 versus 0.136 for nearest neighbor and 0.127 for acidity. The model's first five had median or single reported EC50s between 11.8 and 390 nM. This is a series of research compounds, including [related diacids](https://pubmed.ncbi.nlm.nih.gov/33630609/). Random selection had a 19% chance of five hits. The series is enriched for activity.

On the larger screen, continuous rank correlations were 0.056, 0.075 and 0.050. Pranlukast led both structure rules with an observed 39.02% signal, short of the 50% criterion. Losartan gave 1.53%. Four chemical parents occur in both tests. The only two above the library threshold, CHEMBL484929 and CHEMBL300004, had 61.47% and 69.32% signals. Both had [later EC50 bounds](https://www.ebi.ac.uk/chembl/explore/assay/CHEMBL5442716) above 10,000 nM. These are single-concentration responses with poor potency evidence. The two test sets are partly dependent. [All four overlaps](shared.csv)

We resampled entire chemical clusters 10,000 times, retaining shared picks and rescaling each list to its original budget. One represented cluster cannot support an interval for transfer to different families. Uniform outcomes can give a degenerate bootstrap. We report no interval in either case and give the cluster counts. The [learning curve](learning.csv) is descriptive. With data through 2014 the rank correlation was 0.178 on newer exact EC50 measurements. It rose to 0.458 through 2017 and 0.460 through 2018. No endpoint or model was changed on the strength of these outcomes. [Performance](performance.csv) · [Overlap and uncertainty](differences.csv) · [Selected outcomes](results.csv)

## Could a current medicine reach the target?

**Lodoxamide is a test reagent worth distinguishing from a practical medicine for bone.** [Human receptor experiments](https://pubmed.ncbi.nlm.nih.gov/24113750/) report agonism. [One ChEMBL assay](https://www.ebi.ac.uk/chembl/explore/assay/CHEMBL4042612) records 4,000 nM and [another](https://www.ebi.ac.uk/chembl/explore/assay/CHEMBL5330768) 41.1 nM. A 4 nM record carries a potential transcription-error flag and is excluded. Cell system and readout matter. The [ophthalmic product information](https://www.novartis.com/us-en/sites/novartis_us/files/alomide.pdf) reports no detectable plasma lodoxamide in 12 volunteers at a limit of 2.5 ng/mL. That limit corresponds to about 8 nM parent at 311.64 g/mol. It is a detection limit, not measured free bone exposure. Historical oral studies of a [different ester](https://pubmed.ncbi.nlm.nih.gov/7410746/) do not establish exposure from the drops.

The [known loop diuretics](https://pubmed.ncbi.nlm.nih.gov/22236570/), cromolyn and [flavonoids including luteolin](https://pmc.ncbi.nlm.nih.gov/articles/PMC4025658/) are separate pharmacological examples. GPR35 reporter data, including two luteolin EC50s of 3.2 and 7.24 µM, cannot substitute for measured effects on living bone cells. Luteolin's airway growth signal supplies no extra bone evidence.

Among the historical [marketed structures](catalog.csv) we found 1,322 eligible, distinct US-listed connectivities without GPR35 records. All were below 0.49 similarity to the training set. Some [model choices](picks.csv) have serious indication and formulation limitations. No unseen catalogue prediction qualifies from this failed broad-library test. Excluding a drug for prior receptor data means only that its response was not a new question.

Before changing priority we would need direct human receptor activity and measured unbound exposure from the proposed product. The [functional threshold](PROTOCOL.md) is a reduction of at least 30% in resorbed area with at least 80% viability at the same exposure in at least three independent donors, with bone formation preserved. Secondary endpoints cannot answer whether long-term treatment reduces fractures with acceptable harms.

## Reproduce

Use [the pinned environment](../requirements.txt), Python 3.11, the original four expression files and the additional file listed in the [bone exposure analysis](../bone_exposure/README.md). ChEMBL 37 data are from [EMBL-EBI](https://www.ebi.ac.uk/chembl/) under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The derived ChEMBL tables here carry the same license. [Registry and exclusions](registry.csv) · [Counts](coverage.csv) · [Fitting inputs](training.csv) · [Held-out values and qualifiers](held_records.csv) · [Complete rankings](ranking.csv)

```sh
python -B records.py /path/to/gpr35.json
python -B -m unittest test_receptor
python -B rank.py /path/to/gpr35.json
python -B evaluate.py /path/to/gpr35.json
python -B learn.py /path/to/gpr35.json
python -B markers.py /path/to/data /path/to/third-study
```

Rank only uses activity values on training rows. It groups by neutralized parent connectivity, with a deterministic representative isomer. This prevents a stereoisomer from crossing the split but can hide potency differences. Historical greater-than values enter training at their bounds. Test compounds with uncertain potency retain that status. The assay descriptions mix cell systems and readouts. The acid rule counts carboxylic, sulfonic and phosphoric acids and tetrazoles. Compound selection used a frozen historical product table. Current availability, exact excipients and route suitability require separate verification.
