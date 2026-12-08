# Keep higher concentrations in the zoledronate calibration series

**Baseline bone erosion could not reliably identify whose osteoclasts needed concentrations above 1 µM.** Five of 46 donor preparations had a fitted midpoint above that threshold. Using the prespecified probability cutoff, ParticleGAN would have shortened the series for 26 donors and missed four of those five. The best simple regression would have shortened 15 series and missed one. Keep the full concentration range when using zoledronate as a positive control for human bone-resorption screens. [Donor-by-donor decisions](donor_decisions.csv) · [Protocol](PROTOCOL.md)

![Held-out dose-range decisions for 46 donors and a dose-response curve that changed after higher concentrations were measured](zoledronate_range.png)

## What was measured

Møller and colleagues measured eroded surface after 72 hours of resorption by human osteoclasts on bovine bone previously coated with zoledronate. Their 46 donors were healthy women aged 40–66. Prior bisphosphonate treatment and a fracture in the preceding two years were exclusion criteria. The published IC50 is the coating concentration halfway to **that donor's maximum inhibition**. The drug's maximum effect ranged from 33% to 100% inhibition. Coating concentration, free drug in the culture and exposure during treatment in a person are different quantities. [Original study, methods and Figures 1–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC7657394/)

We digitized the 46 paired points in Figure 4B. The reconstructed median was 0.259 µM, with a range of 0.060–12.45 µM. The authors reported 0.26 and 0.06–12.57 µM. Our rank correlation between baseline erosion and midpoint was 0.301 and the published figure gives 0.31. Of 38 connected marks, seven contained overlapping symbols. Point IDs follow the figure and cannot link anyone to the demographic table. All five clearly above 1 µM were isolated marks. One additional point digitized to 0.996 µM and is too close for a definitive side-of-threshold call. [Coordinates and fold assignments](points.csv) · [Reproducible extraction](digitize.py)

## What the models predicted

Each donor was held out once. Nearby baselines rounded to the same tenth of a percentage point stayed together. Each fold used training donors for preprocessing, baseline tertiles and model fitting. We ran 12 fits using PyPI ParticleGAN 0.16.2, the identical ALZ Unified v17 specification, both settings, seeds 22 and 251, and 3,000 updates. Each decision used the estimated probability that the midpoint exceeded 1 µM. The omission rule required a probability of at most 10%. [Shared formulation](../replication_priorities/inputs/formulation.json) · [Frozen forecasts](forecasts.csv) · [Weights](weights/)

| Method | Mean absolute error in log₁₀ IC50 | Brier score for exceeding 1 µM | Series shortened, of 46 | High midpoints missed, of 5 |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN, primary | 0.340 | 0.101 | 26 | 4 |
| ParticleGAN, challenger | 0.343 | 0.101 | 16 | 2 |
| Regression on baseline erosion | 0.335 | 0.096 | 15 | 1 |
| Empirical training distribution | 0.351 | 0.098 | 32 | 4 |
| Empirical distribution by erosion tertile | 0.361 | 0.116 | 26 | 4 |
| Keep full series for everyone | — | — | 0 | 0 |

Lower scores are better. No shortcut met the zero-miss requirement. For the primary model, moving the ceiling to 0.9 µM missed five of six high midpoints. At 1.1 µM it still missed four of five. Restricting evaluation to the 31 isolated markers also retained all four primary misses. Earlier checkpoints at 750 and 1,500 steps each missed two. The public study reports the association and data for all donors together. This is within-study cross-validation, with no independent donor cohort. [All scores and checkpoints](scores.csv) · [Coordinate sensitivities](extraction_sensitivity.csv)

## Why keep the high-concentration measurements?

The midpoint lay above 3 µM for two donors and above 10 µM for one. All 46 were below 50 µM, the top common coating concentration in the study. Even with zero of 46 above 50 µM, the one-sided 95% exact upper bound is 6.3% if donors are independently sampled from a comparable population. Covering the midpoint alone cannot establish a plateau. [Ceiling-by-ceiling counts](fixed_ranges.csv)

In the third of the authors' three example curves, a fit using measurements only through 1 µM predicted **1.67% eroded surface at 10 µM**. The measured mean was **5.80%**. At 50 µM the same fit predicted approximately zero and the measured mean was 3.75%. Across this donor's five higher concentrations, the mean absolute error was 3.42 percentage points. For the other two examples it was 0.58 and 0.26. These checks use the figure means and a decay curve anchored to the dotted vehicle baseline. They illustrate extrapolation in three author-selected preparations from the same study. The fit using the full series is an in-sample reference. [Measured responses](example_measurements.csv) · [Every extrapolation](example_extrapolation.csv)

For donor 3, curves predicting **1.68% to 7.73%** erosion at 10 µM fitted the four low-dose observations almost equally well. Their root mean squared errors differed from the best grid fit by at most one vertical pixel of the source panel (0.044 percentage points). This sensitivity describes ambiguity in extrapolation. It is not a sampling interval. [Plateau sensitivity for all three donors](plateau_sensitivity.csv)

**Patient decision.** The donor screen provides no basis for changing a patient's dose or withholding fracture prevention. In HORIZON Recurrent Fracture Trial, 2,127 people were randomized after repair of a low-trauma hip fracture. New clinical fractures occurred in 8.6% receiving zoledronic acid and 13.9% receiving placebo over a median 1.9 years. Participants in both arms received calcium and vitamin D. The 5.3-percentage-point difference is clinical evidence for that population. It cannot validate donor-specific dose selection. [Randomized fracture trial](https://pubmed.ncbi.nlm.nih.gov/17878149/)

## Reproduce

Run from this directory with Python 3.11 and the repository requirements. Extraction uses Poppler's `pdfimages` and Pillow. The [publisher PDF in the PMC open-data archive](https://s3.amazonaws.com/pmc-oa-opendata/PMC7657394.1/PMC7657394.1.pdf) has SHA-256 `98ef3413691275713f24393e015187a9fe64249c3b1a93f32c95f89b1cf33725`. The coordinate scripts check that digest. The following commands verify the recorded arrays and tables and rebuild the figure. Each refit checks the installed ParticleGAN source against the current PyPI wheel before training.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python digitize.py /path/to/PMC7657394.1.pdf
python curves.py /path/to/PMC7657394.1.pdf
for fold in 0 1 2; do
    for setting in primary challenger; do
        for seed in 22 251; do
            python fit.py "$fold" "$setting" "$seed"
        done
    done
done
python forecast.py
python score.py
python figure.py
```
