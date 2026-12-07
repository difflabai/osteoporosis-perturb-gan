# Can a rare-fracture forecast from women transfer to men?

Among men with primary or hypogonadism-associated osteoporosis, **5/553 on zoledronic acid and 16/574 on placebo** developed a new vertebral fracture on imaging by one year. This was 1.88 fewer per 100 treated (95% CI 0.28 to 3.65 fewer). A model trained on HORIZON-PFT women forecast 1.91 fewer after we increased the frequency of fractures during training, corrected the predicted odds for that change and fitted the two treatment arms separately. Its two absolute risks were still high by about 0.7 percentage points each. [Boonen trial, Figure 2](https://doi.org/10.1056/NEJMoa1204061) · [Registry results](https://clinicaltrials.gov/study/NCT00439647?tab=results) · [HORIZON year-one counts](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2007/022080s000_StatR.pdf#page=7)

| One-year forecast | Treated risk | Placebo risk | Fewer fractures per 100 | Absolute error in men, pp | Absolute error in Japanese ZONE trial, pp |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary separate models | 0.00% | 0.00% | 0.00 | 1.88 | 0.94 |
| Enriched, shared weights | 2.37% | 2.37% | 0.00 | 1.88 | 0.94 |
| Enriched, separate weights | 1.58% | 3.49% | 1.91 | 0.03 | 0.98 |
| Original HORIZON frequencies | 1.49% | 3.72% | 2.23 | 0.35 | 1.29 |
| HORIZON frequencies shrunk halfway to their pooled mean | 2.05% | 3.17% | 1.12 | 0.77 | 0.18 |

The men’s trial had 21 first-year events and ZONE had 17. The enriched separate model recovered the effect’s direction in both. Shrinkage predicted ZONE more closely. The 0.03-point error in men is small relative to the sampling uncertainty. The evidence supports the model as a candidate for further testing. [ZONE clinical study report, Table 2-7](https://www.pmda.go.jp/drugs/2016/P20160927002/100898000_22800AMX00682_K101_1.pdf#page=48) · [Independent trial contrasts and intervals](effects.csv) · [All forecast errors](scores.csv)

At two years, 9/553 versus 28/574 men had a new fracture on imaging. Only 6/588 and 11/611 had a clinically recognized vertebral or nonvertebral fracture during the trial. Serious adverse events occurred in 25.3% and 25.2%, respectively. Fever was reported in 24.3% versus 3.8%, and muscle pain in 21.9% versus 4.1%. Imaging, clinical symptoms and tolerability inform different treatment decisions. The radiographic analysis included participants with a baseline and at least one follow-up image. Four treated and three placebo participants had an evaluable follow-up image only at month 24. We use the denominators in Figure 2. The trial after critical illness will provide a separate test in patients with very different baseline risk. [Boonen trial, Figures 1–2 and Table 2](https://doi.org/10.1056/NEJMoa1204061) · [Frozen BONE ZONE forecast](../prospective/README.md)

For the new fits, each HORIZON event appeared eight times and each nonevent once. We divided predicted event odds by eight within each seed before averaging. The multiplier comes from an earlier experiment. It does not increase the number of observed patients. The enriched separate models used 3,000 updates per arm. The unreweighted comparison also used 3,000 per arm. The shared models used 3,000 total. [Earlier event-enrichment protocol](https://github.com/difflabai/osteoporosis-perturb-gan/blob/6337db931c747380af35ead86405dbb3a96d74d0/research/event_enrichment/PROTOCOL.md) · [Ordinary shared and separate fits](../arm_sharing/README.md)

## Reproducing the analysis

The 12 fits across shared and separate arms use ParticleGAN 0.16.2 with the ALZ Unified v17 formulation, seeds 22 and 251, and the fixed primary and challenger settings. Only development-trial group counts entered training. Check the published scores offline with the first command. The second reproduces one setting and seed with the pinned training dependencies and verifies the installed package against PyPI. Repeat for both settings and seeds to check every result. [Study design](PROTOCOL.md) · [Training counts](development.csv) · [ALZ configuration](../inputs/formulation.json) · [Dependencies](../risk_readout/requirements.txt)

```sh
python3 research/replication_priorities/external_populations/evaluate.py
python3 research/replication_priorities/external_populations/train_models.py vertebral_fracture primary 22 --check-pypi
```
