# How much fracture protection did 20 micrograms of teriparatide retain?

The Fracture Prevention Trial randomized postmenopausal women with osteoporosis and previous vertebral fractures to daily subcutaneous teriparatide or placebo, with calcium and vitamin D in all arms. Median observation was 21 months. Among women with paired spine films, 64/448 on placebo, 22/444 on 20 micrograms and 19/434 on 40 micrograms developed at least one new vertebral fracture. There were 544, 541 and 552 women randomized. A fracture-free film is the favorable outcome below. [Randomized trial](https://pubmed.ncbi.nlm.nih.gov/11346808/) · [FDA fracture counts, PDF page 39](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2002/21-318_FORTEO_Medr_P2.pdf#page=39)

With 20 micrograms, 9.3 fewer women per 100 with follow-up films had a new vertebral fracture than with placebo. The difference at 40 micrograms was 9.9 per 100. The lower-minus-higher difference in the fracture-free proportion was **−0.6 percentage points** (95% CI −3.5 to +2.3). Estimated retention was 94% (approximate Fieller 95% CI 68% to 127%). The pointwise contrast supports retention of at least half the observed higher-dose benefit. The conservative simultaneous analysis and unrestricted missing-film analysis leave that threshold uncertain. The two original substudies also gave opposite point directions when comparing the two active doses. [Thresholds](contrasts.csv) · [Substudy results](additional_contrasts.csv)

Nonvertebral fragility fractures occurred in 30/544 on placebo, 14/541 on 20 micrograms and 14/552 on 40 micrograms. At least one elevated serum calcium measurement occurred in 8/544, 60/541 and 153/552, respectively. Per 100 women, **16.6 fewer experienced an elevated calcium measurement** on 20 micrograms than on 40 micrograms (95% CI 12.0 to 21.2 fewer). One participant on 20 micrograms and nine on 40 micrograms stopped study drug for elevated calcium. This trial supports the US-labeled 20-microgram dose in the population studied. It demonstrates vertebral fracture prevention and a measurable safety cost to doubling the dose. [FDA nonvertebral fractures, PDF page 49](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2002/21-318_FORTEO_Medr_P2.pdf#page=49) · [FDA calcium table, PDF page 50](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2002/21-318_FORTEO_Medr_P5.pdf#page=50) · [US prescribing information](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/021318Orig1s059lbl.pdf)

## What could the two observed doses predict?

Only comparator and higher-dose counts entered training. The two binary coordinates record inclusion in the endpoint analysis and a documented favorable outcome. Separate arm fits used ParticleGAN 0.16.2, the shared ALZ Unified v17 formulation, 3,000 updates and seeds 22 and 251. Each model generated 4,096 pairs. We pooled generated counts across seeds and used the favorable proportion among included draws. Linear interpolation assumes benefit grows in proportion to dose between the two measured anchors. A plateau assumes the lower dose already delivers the higher-dose rate. Both assumptions were fixed before model fitting.

| Input | Dose assumption | Lower-dose forecast | Error (percentage points) |
| --- | --- | ---: | ---: |
| Observed anchors | linear | 90.67% | 4.38 |
| Observed anchors | plateau | 95.62% | 0.58 |
| Observed anchors | log odds | 91.97% | 3.08 |
| Observed anchors | comparator | 85.71% | 9.33 |
| ParticleGAN | linear | 94.06% | 0.98 |
| ParticleGAN | plateau | 94.69% | 0.36 |

The ParticleGAN plateau forecast had the smallest point error. The two transport settings gave the same probabilities. The difference in per-person log loss between the model and the observed plateau was -0.00025 (conditional 95% interval -0.00520 to +0.00312, smaller favors the model). The interval reflects sampling uncertainty of the held-out arm. [All frozen forecasts and both scores](scores.csv) · [Pairwise loss uncertainty](loss_differences.csv) · [Training receipts and curves](fits)

## Independent study

An independent follow-up study in men reported incident vertebral fractures in 11.7%, 5.4% and 6.0% of the original placebo, 20-microgram and 40-microgram groups. Paired radiographs were available for 279 men and the second film was obtained 18 months after study treatment stopped. Participants could subsequently take other osteoporosis drugs. The calculations use the published rounded rates and compare fracture-free status. Selection for follow-up films and intervening care limit the comparison. [Independent follow-up in men](https://pubmed.ncbi.nlm.nih.gov/15322742/)

When the measured external comparator and higher-dose rates were available, the most accurate of the original simple rules was **external higher-dose plateau**, with an absolute error of 0.60 percentage points. Carrying over the index model’s linear and plateau increments gave errors of 2.05 and 2.67 points, respectively. This was a retrospective check with no refitting. The plateau transfer was added after the index forecasts had been scored. [External predictions and errors](external_scores.csv) · [What was available when each rule was defined](PROTOCOL.md)

Giving each rule the same two index arms and the external comparator, the observed linear, plateau and log-odds forecasts missed the lower-dose rate by 1.35, 3.61 and 0.05 percentage points. ParticleGAN reduced the plateau error from 3.61 to 2.67 points. The observed linear rule was more accurate than the model under the linear assumption (1.35 versus 2.05 points). This comparison was added after examining the external results. [Forecasts with matched inputs](external_scores.csv)

## Interpreting the retained fraction

For observed comparator, lower- and higher-dose rates C, L and H, the descriptive ratio is (L−C)/(H−C). The criterion for retaining a chosen fraction f is L−fH−(1−f)C ≥ 0. This uses the shared comparator once. We report pointwise Wilson-based intervals for these linear contrasts, a conservative simultaneous band from three exact binomial intervals and a Fieller confidence set for the ratio. The 50%, 80% and 100% thresholds are illustrative. These trials were not designed to establish the thresholds as noninferiority margins. If all excluded participants could have had either outcome, the sample lower-minus-higher contrast ranges from -18.6 to +20.8 percentage points. Those bounds address endpoint coverage and omit sampling uncertainty. [Contrast intervals](contrasts.csv) · [Ratio uncertainty](ratio_limits.json) · [Method for linear contrasts](https://www.sciencedirect.com/science/article/pii/S0167947308004623)

## Reproduce

Use the [clinical response replication environment](../clinical_response_replication/README.md). Run the following from the repository root.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/dose_retention/anchor.py prepare
python -B research/dose_retention/anchor.py freeze
python -B research/dose_retention/evaluate.py
python -B research/dose_retention/sensitivity.py
python -B research/dose_retention/external.py freeze
python -B research/dose_retention/external.py score
```

To retrain one arm in a separate checkout, run `python -B research/dose_retention/anchor.py fit higher primary 22` after preparing the two anchor tables. In the external input files, a divisor of 100 converts a published percentage, while a participant-count denominator converts a published count. [Trial anchor counts](anchors.csv) · [Held-out lower-dose counts](lower.csv) · [Additional trial counts](additional.csv)
