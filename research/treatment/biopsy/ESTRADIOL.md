# A short-term human bone test exposed two different misses

**Use a small resorption panel as a check on screening models. Keep a separate formation measurement.** In 39 postmenopausal women the broad ParticleGAN maturation score was little help distinguishing estradiol-treated biopsies. The linked networks also missed the direction of the drug-specific RNA change. Both tests concern molecular responses. No fracture comparison or treatment recommendation follows.

![Treated and untreated bone biopsies, with uncertainty for two different model tasks](estradiol.png)

[Original protocol](PROTOCOL.md) · [Transfer rules](TRANSFER.md) · [Prediction commit before scoring](https://github.com/difflabai/osteoporosis-perturb-gan/commit/cb3db9e) · [Replay](REPLAY.md)

## What happened in people?

[Farr et al.](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0138347) studied healthy women. The treated group received transdermal 17β-estradiol at 100 µg/day for three weeks. At that early time the authors reported lower serum CTX (−28.6% from baseline) and higher PINP (+55.4%) compared with little change in untreated older women. The early increase in PINP can be transient. The [three-month denosumab comparison](DENOSUMAB.md) had declines in both markers. Duration, population and mechanism differ. Comparing those percentages cannot rank the interventions.

We used [GSE72815](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE72815) to compare 20 treated women with 19 older untreated women. The 19 young women form a separate reference. The contrast is across people, not a within-person biopsy change. Resample women within groups 5,000 times for percentile 95% intervals. The 380 possible pairings reuse people and do not represent 380 independent participants.

## Can we read a lower resorption score?

A treated score below the untreated score earns one point, a tie half a point. We applied previously frozen directions to each biopsy.

| Bone RNA score | Share of pairs with a lower treated score | 95% interval |
|---|---:|---:|
| ParticleGAN, separate training at 3,000 steps | 43.9% | 25.8–62.1% |
| Direct maturation profile | 43.7% | 25.8–61.8% |
| Six matching breakdown genes | 72.1% | 54.5–88.4% |
| SPP1 alone | 64.2% | 46.6–80.5% |
| Eight formation genes | 51.3% | 32.9–69.5% |

The six-gene estimate exceeded the broad model by 28.2 percentage points (paired interval 6.0–50.0). Its **mean** treatment difference still had an interval spanning zero (−0.037, −0.077 to +0.007). Gene omission matters. Removing CTSK or MMP9 brought the ordering interval across 50%. Formation showed essentially no separation despite the reported serum signal. Tissue composition and collection time can change these measurements. [All contrasts](estradiol.csv) · [Paired differences](estradiol_advantages.csv).

**Follow-up on missing symbols.** The pre-specified exact-symbol lookup found six of eight resorption genes in this older file. An audit of the HGNC previous-symbol field found [DCSTAMP](https://www.ncbi.nlm.nih.gov/gene/81501) as TM7SF4 and [OCSTAMP](https://www.ncbi.nlm.nih.gov/gene/128506) as C20orf123. Restoring both shifted the estimate to 72.4% (54.7–88.4%). In the previous denosumab study the six shared markers and all eight ordered 90.7% and 91.1% of pairs respectively in centrifuged bone. Tissue fractions from the same trial are not independent confirmations. [All symbol and omission checks](symbol_check.csv).

## Can we predict the estradiol change before seeing the biopsy values?

We removed the whole chemical family from each response fit and used the frozen CellGemma, chemical and prior assay representations. The earlier neuronal assay networks had encountered estradiol. The primary model uses the THP1 response layer at 10 µM for 24 h. This is a very different exposure and cell context from the human study. Negative cosines near zero mean little directional agreement. All the intervals below include zero.

| Input | Cosine on 943 genes | 95% interval | After removing average fitted prediction |
|---|---:|---:|---:|
| Linked with ParticleGAN | −0.035 | −0.066 to +0.018 | −0.033 |
| Linked with measured state | −0.040 | −0.069 to +0.013 | −0.038 |
| Combined chemistry | −0.034 | −0.068 to +0.012 | −0.031 |
| Fingerprint | +0.038 | −0.025 to +0.074 | +0.044 |
| Mean response | −0.016 | −0.062 to +0.039 | Undefined |

Substituting a generated state improved cosine by **0.0050** (paired interval +0.0001 to +0.0068) on these biopsies. The linked prediction agreed with the observed direction for only 47.6% of genes and fell 0.074 behind the fingerprint. There was one drug, and neither the patient resamples nor the genes show reliability across drugs. This fails the [decision criteria](transfer_decision.csv). [All 12 predictors and additional cell lines](transfer_metrics.csv) · [Paired gains](transfer_advantages.csv).

## What to ask an independent group

Could a separate set of biopsies with matched blood measurements distinguish changes in CTX and PINP in the same women? Keep the six common genes, the version with two restored symbols, CTSK, MMP9 and the broad model fixed. Check change at more than one time. A new candidate would still need a direct erosion measurement per viable cell, a formation assessment, plausible exposure and evidence about fractures and harms.
