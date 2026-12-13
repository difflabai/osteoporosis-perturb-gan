# Which of the two distinctive bone hits deserves a closer look?

**Keep RG-108 as a question about exposure and mineral formation. Keep DMOG as a check on whether the marker predicts the right direction.** The first game controller picked both. Neither appeared among the original five choices of any independent comparator. We looked for measurements closer to bone strength only after seeing the [five-slot results](README.md). This is a follow-up to selected hits, with a high risk of finding favorable examples by chance. Both compounds already had published work. We have no basis here for recommending either to prevent fractures.

## What the model actually picked

The source is the [Dhaliwal et al. screen](https://doi.org/10.1038/s41598-018-34511-7) in human mesenchymal stromal cells. The [published supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC6215020.1/41598_2018_34511_MOESM1_ESM.pdf) reports marker and metabolic readings. The screen used a 24-hour exposure at manufacturer-recommended concentrations. We could not establish the actual individual concentrations from these figures. The RNA prompts used 3 µM as an anchor. Do not assign this concentration to the measured cells.

| Compound in Table 1 | Initial MTS | Day 14 MTS | Day 14 ALP per DNA | Position in first game list |
|---|---:|---:|---:|---:|
| RG-108, 64 | 96% | 84% | 122% | 4 |
| DMOG, 79 | 99% | 92% | 121% | 5 |

Values are rounded percentages of control from [the digitized panel](../measured.csv). Both passed the [conservative reading check](../../morphology/README.md). MTS measures metabolic activity. A ratio to DNA cannot establish the amount of useful mineral laid down by the original population.

Removing all CellGemma-derived forecasts after training preserved these five choices, changing order. Removing all neural forecasts dropped DMOG. Removing just the scores containing ChemBERTa dropped RG-108, while removing all neural forecasts brought it back. The [input checks](input_lists.csv) also remove mixed scores and recalculate disagreement. This pattern shows that the choice depends on the other available inputs. It cannot identify a unique model or biological mechanism as the cause.

## Does the signal carry over?

**RG-108.** In human adipose-derived cells, [Gerini et al., Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11763738/#cells-14-00135-f002) reported calcium staining at 1.36 and 1.32 times vehicle at days 14 and 21 with 50 µM RG108 during differentiation. In a different study, [Asgharian et al., Figure 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC11364923/) found no clear improvement in calcium staining or ALP1 expression at three weeks after four days of 5 µM pretreatment, despite increased RUNX expression. These differ in exposure duration, timing, cells and readouts. Comparing the studies cannot establish a tenfold concentration effect.

The most useful question for the authors is whether the same donors show more deposited mineral **per starting culture** with no reduction in viable cells, and what exposure persisted in the medium. Even a reproducible increase would leave bone resorption, tissue exposure, toxicity and fracture outcomes unresolved.

**DMOG.** [Peng et al., Table 3](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0112744#pone-0112744-t003) reported mean ultimate femur loads of 11.85 N after ovariectomy, 13.14 and 14.11 N under two DMOG conditions and 15.31 N in sham controls. That is a mechanical result in mice. In [human adipose-derived stromal cells](https://pubmed.ncbi.nlm.nih.gov/32449039/), DMOG suppressed mineralized matrix formation even under conditions preserving proliferation. The animal study also measured vascular changes. The cell readout alone cannot resolve an effect of the intact tissue environment. A human fracture benefit, usable formulation, tolerable sustained exposure and clinical safety remain undemonstrated here for both compounds.

## Why the gene panel cannot validate the neural predictions

[Gerini et al.](https://doi.org/10.3390/cells14020135) describe NanoString results from two donors. Their [supplement, Table S2](https://pmc-oa-opendata.s3.amazonaws.com/PMC11763738.1/cells-14-00135-s001.zip) lists pathways and selected changes. We removed duplicate symbols across pathways and compared exact names with the [978 landmark genes](../../mechanisms/direction.csv). The [machine-readable counts](gene_overlap.csv) include only the genes listed in these pathways. We did not treat omitted values as zero.

| Time | Distinct names listed | Shared names | Reported changes | Changes with a matching landmark |
|---|---:|---:|---:|---|
| Day 7 | 455 | 59 | 54 | 1, APOE |
| Day 21 | 450 | 50 | 57 | 3, CCNA1, PIK3R3 and PTPRC |

The [forecasts](../../mechanisms/README.md) learn an RNA response from THP1 cells over 24 hours. The source here reports selected fold changes over days in differentiating stromal cells. These sparse matches cannot support a meaningful ranking of the networks. A better comparison needs a complete, independently measured drug response with matched cell type, exposure and time.

To verify the overlap, download the linked archive without unpacking it. From this directory run `python -B check_symbols.py /path/to/cells-14-00135-s001.zip` in the [pinned environment](../../requirements.txt). [The script](check_symbols.py) verifies the workbook hash, gene counts and exact output. [Reproduce the figure](coverage_plot.py) with `python -B coverage_plot.py`. No model training is required.
