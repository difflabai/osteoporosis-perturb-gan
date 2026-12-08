# Which donor cultures merit a confirmatory bone-formation assay?

**Use measured day-7 alkaline phosphatase (ALP) as the comparator for the next donor panel. Retire this generator for donor selection.** At a budget of three among eight human marrow cultures, the highest ALP values selected two of the three strongest bone-forming cultures. The final ParticleGAN selected the three weakest. The average bone area after eight weeks in mice was **9.55%** for ALP picks, **0.54%** for model picks and **5.31%** across all eight. These assays measure ectopic bone formation in mice. A clinical graft decision requires evidence on healing, harms and function in people.

![Measured and synthetic donor assays and histology of all eight held cultures](donor_selection.png)

## What happened to the forecasts?

Using 34 nonimplanted donors with complete ALP and mineralization measurements, we fit the two ALZ reference settings of ParticleGAN 0.16.2 Unified v17 with seeds 22 and 251. All eight implanted donors were held out together. The two settings produced identical archive arrays for a given seed. We froze the individual predictions and separately locked the ranking by the later day-14 Alizarin Red (AZR) measurement before scoring implant histology. The study’s overall findings about ITGA11 were public when we designed this retrospective test. [Study](https://doi.org/10.1038/s41413-026-00536-2) · [Original data](https://osf.io/s8nfb/) · [Frozen early predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/0f506cc746b21ce25bd6007c4f86f5762278ce58) · [Day-14 freeze](https://github.com/difflabai/osteoporosis-perturb-gan/commit/9a5e60e1fb4b4d2f020593d042a7b1e9399add35)

| Rule applied to all eight donors | True top three recovered | Mean bone area among the three selected | Mean absolute error for day-14 AZR |
| --- | ---: | ---: | ---: |
| ParticleGAN at 3,000 steps, either setting | 0 | 0.54% | 0.365 |
| Five nearest training donors | 2 | 9.55% | 0.216 |
| Ridge regression on day-7 ALP | 2 | 9.55% | **0.155** |
| Measured day-7 ALP | 2 | 9.55% | — |
| Measured day-14 AZR | 2 | 9.55% | — |
| Uniform random selection, expectation | 1.125 | 5.31% | — |
| Development mean AZR, constant forecast | — | — | 0.350 |
| Three best donors in hindsight | 3 | 9.87% | — |

Both final fits generated a very narrow distribution of ALP. For seeds 22 and 251, its standard deviation was 2.44% and 1.25% of the observed training value, respectively. All eight held ALPs were inside the observed training range and outside each seed’s generated range. The nearest-sample readout therefore gave just two distinct AZR forecasts across eight donors. Both final forecasts were near 0.30. Fresh draws chose the same three donors. At 750 steps the direction was reversed and two true top donors were recovered, tying direct ALP. Switching checkpoints after inspecting the results would require a new test. [Checkpoint and draw coverage](draw_coverage.csv) · [All frozen scores](early_scores.csv) · [Prediction errors](azr_errors.csv)

Removing any one implanted donor and reranking the other seven, the generator recovered zero of their top three every time. ALP recovered two or three. At budgets two and four, ALP found one and four true top donors respectively, versus zero and one for the generator. Among the 56 possible triples, two achieved at least the direct ALP selection’s mean bone area and all 56 matched or exceeded the generator’s. These are descriptions of this donor panel. Selection into the original implant cohort and differences between culture sources limit inference beyond it. [Held donor measurements](held_measurements.csv) · [All budgets](implant_performance.csv) · [Omit-one-donor results](omit_one.csv)

## Did the day-zero marker travel?

Of seven Odense implant donors with cultured-cell ITGA11 fluorescence, the three highest values selected the three strongest bone formers. Direct ALP selected two on these same seven, with a mean bone area only 0.31 percentage points lower. In four separate paired sorting comparisons the high-ITGA11 fraction mineralized more in the dish each time, with a median high/low ratio of 1.75 (range 1.42–3.23). CD73-high fractions mineralized less in all four comparisons and CD151-high fractions did better in two of four. These measurements address within-donor dish behavior. They do not show that increasing ITGA11 would improve healing. [Paired measurements](paired_mineralization.csv) · [Authors’ analysis](https://github.com/drarauch/InvitroHeterogeneity)

We then froze the same marker direction at a second site. Six of 14 Stanford donor cultures had both marker and mineralization measurements. The three highest marker intensities recovered only **one of the three** highest AZR values, with rank correlation **−0.66**. Two fracture-site samples and four femoral-head samples contributed under common platelet-lysate culture conditions. The Stanford file contains neither implant histology nor day-7 ALP. This weakens the case for a portable marker-only rule. A new, independently measured implant cohort would be needed to establish whether the original between-donor result transfers. [Second-site freeze](https://github.com/difflabai/osteoporosis-perturb-gan/commit/37bf7e4eb381d574e9e727d55c09d37aa9ea7d71) · [All six observations](stanford_outcomes.csv)

## Reproduce

From the repository root with Python 3.11, install the local requirements into a clean environment. The first command below downloads the source, compares the current PyPI version and wheel against the pinned ALZ specification, refits all four archives and verifies the arrays. All commands run in verification mode by default. The early forecast command also restores the saved generators and checks all 4,096 draws per seed. The protocol records score timing, donor exclusions, tie-breaking and the advancement threshold. [Protocol](PROTOCOL.md) · [Reference formulation](../replication_priorities/inputs/formulation.json)

```sh
cd research/stromal_potency
python -m pip install -r requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B fit.py /tmp/stromal-potency --jobs 4
python -B forecast.py early /tmp/stromal-potency
python -B forecast.py day14 /tmp/stromal-potency
python -B score.py /tmp/stromal-potency
python -B stanford.py score /tmp/stromal-potency
python -B diagnostics.py /tmp/stromal-potency
```
