# Which apremilast effects are plausible at human exposure?

**Start with the 0.1 µM measurement.** Apremilast already has human use in inflammatory disease. We are checking whether it might limit resorption and preserve formation in people at fracture risk. No measurement here establishes fracture protection. [Decision rules](PROTOCOL.md) · [Human PK inputs](reports.csv) · [Sensitivity analysis](plasma.csv) · [Culture comparison](requirements.csv)

## How much circulating parent was available?

Each row describes a published study exposure. Estimated **unbound plasma** geometric means are in µM. Parent mass is 460.5 g/mol ([PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/11561674)). The [European product information](https://www.ema.europa.eu/en/documents/product-information/apremilast-accord-epar-product-information_en.pdf) reports approximately 68% human plasma protein binding. We used a constant unbound fraction of 0.32, multiplied by the total concentration in ng/mL and divided by 460.5. Average concentration uses the area under the curve over a 12-hour interval divided by 12.

| Reported oral study exposure | n | Predose | Average | Peak |
|---|---:|---:|---:|---:|
| [Japanese participants with psoriasis](https://pmc.ncbi.nlm.nih.gov/articles/PMC9290614/), week 20, 30 mg twice daily | 20 | 0.072 | 0.139 | 0.260 |
| Same study, 20 mg twice daily | 21 | 0.063 | 0.113 | 0.211 |
| [Healthy Korean men](https://pmc.ncbi.nlm.nih.gov/articles/PMC8301552/), day 14, 30 mg twice daily | 12 | Unreported in table | 0.151 | 0.284 |

The primary predose estimate falls **below** 0.1 µM. At 10% free, even the average would be only 0.043 µM. Under a lognormal approximation at 32% free, the primary average would span 0.085 to 0.226 µM between the 10th and 90th centiles. The spread uses a geometric CV of 39.5%. We cannot recover individual time above a concentration or marrow concentrations from these summaries.

## Why the high end is difficult to interpret

* At 1 and 10 µM, the nominal culture concentrations are 7.2 and 72 times the primary estimated unbound plasma average. Equal free exposure would require at most 13.9% and 1.39% free in the medium respectively, assuming no tissue gradient. Unknown binding, distribution and timing could change these comparisons in either direction.
* [Dabeer and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC13781715/) studied mice starting at eight weeks old. They reported increased bone formation, reduced resorption and a possible T-cell mechanism. Their in vitro Wnt10b result used **10 µM**. Their injection study and culture study measure different things. Neither establishes that the same mechanism works after oral exposure in older humans.
* The [arthritis cell study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6391542/) includes 0.1 µM, alongside measurements of total cell number. A decline in cells bearing an osteoclast marker could simply reflect fewer cells. We will evaluate that explanation under the [frozen comparison](PROTOCOL.md).
* [Severe gastrointestinal reactions, weight loss and psychiatric effects](https://www.medicines.org.uk/emc/product/101854/smpc) matter when considering frailty or low body weight. Prior human use supplies exposure and safety information. It provides no indication-specific benefit in osteoporosis.

## Replay

Use the [research environment](../requirements.txt), a writable external cache, the [same Alzheimer’s and COPD trees](../ffar4/model/README.md) and the archived [CellGemma snapshot](../genistein/model/README.md). The scripts fetch and verify the public PMC XML sources and six PubChem parents. The exposure comparison uses Table 2 in each pharmacokinetic report. From this directory run

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B exposure.py "$CACHE"
python -B -m unittest discover
python -B model/response.py "$NEURON" "$LUNG" "$CACHE" --plan
```

The [prompt audit](model/coverage.csv) shows that all four PDE4 genes are present in the underlying profiles and none are explicit source tokens. PDE4B is on the selected maturation panel. The full direction includes all 19,482 symbols. Presence alone cannot show an enzyme was inhibited.
