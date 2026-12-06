# How often did hip-fracture prevention replicate for the same bisphosphonate?

Hip fractures were uncommon in several trials. None of the four bisphosphonate programs met the two-trial hip-specific test after adjustment across drugs. Direct randomized evidence supports clinically important fracture prevention in particular settings, including zoledronic acid after a recent hip fracture.

## What the randomized trials show

In HORIZON PFT, postmenopausal women with osteoporosis had fewer hip fractures on yearly zoledronic acid (52 versus 88 participants, published hazard ratio 0.59, 95% CI 0.42 to 0.83). In HORIZON RFT, participants starting infusions within 90 days of hip-fracture repair experienced fewer new clinical fractures overall (24-month risks 8.6% versus 13.9%). The hip-specific estimate was less precise (HR 0.70, 0.41 to 1.19). The studies address different patients. Fever and musculoskeletal symptoms were more frequent after active infusion, and the post-repair trial excluded creatinine clearance below 30 mL/min. In another population of older women with osteopenia, intermittent zoledronate reduced fragility fractures over six years (122 versus 190 women, HR 0.63, 0.50 to 0.79). This evidence supports assessment after hip fracture and distinguishes preventing any new clinical fracture from preventing a second hip fracture. [HORIZON PFT](https://doi.org/10.1056/NEJMoa067312) · [HORIZON RFT](https://doi.org/10.1056/NEJMoa074941) · [Osteopenia trial](https://doi.org/10.1056/NEJMoa1808082)

In the risedronate HIP trial, the estimate favored treatment among women aged 70–79 recruited for osteoporosis. In older women recruited mainly for nonskeletal risk factors there was more uncertainty. Age and enrollment criteria changed together. The model’s 99% probability of a favorable interval in the combined HIP trial used its achieved precision. [HIP randomized trial](https://pubmed.ncbi.nlm.nih.gov/11172164/) · [Earlier hip-fracture comparisons](../trial_replication/README.md)

## An independent trial outside the original panel

FOSIT randomized 950 postmenopausal women with low bone mass to alendronate 10 mg daily and 958 to placebo for one year, with calcium in both groups. At least one clinical nonvertebral fracture occurred in 19 versus 37 women (reported relative hazard 0.53, 95% CI 0.30 to 0.90). Reported upper gastrointestinal adverse events occurred in 21.3% versus 19.3%. Figure 3 combines hip and femur in one category, approximately 0.21% versus 0.31%, corresponding to two versus three participants. Enumerating the 12 possible hip-only allocations gives a crude difference from 2.11 additional to 3.13 fewer hip fractures per 1,000 with alendronate, before sampling uncertainty. The smallest one-sided Fisher p-value over all allocations was 0.126. The matched hip-only panel therefore excludes this trial. [FOSIT report](https://pubmed.ncbi.nlm.nih.gov/10550467/) · [Original Figure 3](https://www.natap.org/2008/images/031708/fracture-4.gif) · [All feasible allocations](hip_bounds.csv)

## Evidence for benefit in at least two trials

The outcome is a lower risk of hip fracture over the reported follow-up. For each drug we test the hypothesis that at most one distinct trial population benefited beyond the specified margin. One exceptionally positive trial cannot establish replication. The Bonferroni partial conjunction test uses the second-smallest one-sided trial p-value multiplied by the number of trials minus one. Holm adjustment covers the four drugs within the disease. The primary margin is any benefit, with a one-sided family threshold of 0.025. Larger margins are illustrative, with separate adjustment at each margin. This retrospective test uses selected public trials and unadjusted endpoint contrasts. Each trial’s original outcome hierarchy and multiplicity analysis still matter. [Protocol](PROTOCOL.md) · [Partial conjunction method](https://doi.org/10.1111/j.1541-0420.2007.00984.x)

| Drug | Distinct trials | Two-trial p | Adjusted p |
|---|---:|---:|---:|
| Alendronate | 2 | 0.2722 | 1.0000 |
| Ibandronate | 2 | 0.9540 | 1.0000 |
| Risedronate | 3 | 0.7059 | 1.0000 |
| Zoledronate | 4 | 0.3278 | 1.0000 |

Hip fracture tests at zero reduction use one-sided Fisher exact p-values on the observed counts. At nonzero margins we use a constrained score test of the risk ratio. Crude event risks do not account for censoring. [All trial estimates and margins](evidence.csv) · [Adjusted results](replication.csv)

## Could the first trial predict a favorable confirmation?

We replayed the 16 previously fitted ALZ Unified v17 checkpoints for the four drugs using ParticleGAN 0.16.2. In each case the model had seen one initial estimate from each of three other drugs. We reweighted its draws by the first estimate for the target drug, gave each seed equal weight, and integrated over the uncertainty of a separate confirmation estimate. The event is a lower two-sided 95% normal confidence limit exceeding the chosen margin. These probabilities describe a trial result. They cannot estimate a particular patient’s chance of benefiting. Sparse hip events make the achieved standard error especially outcome-dependent. [Earlier model fits](../trial_replication/README.md) · [Forecast code](forecast.py)

In the first column of probabilities the later trial supplies its achieved standard error. The second column assumes the later trial has the same standard error as the earlier one. This second calculation can run before anyone knows the later trial’s size or outcome. We added it after inspecting the achieved-precision results. [Planning amendment](PLANNING.md) · [Probability curves at three levels of planned precision](planning_curves.csv)

| Confirmation trial | Probability at achieved precision | Probability at first-trial precision | Favorable interval observed |
|---|---:|---:|---|
| FIT 2 | 36% | 26% | No |
| BONE | 16% | 26% | No |
| VERT Europe | 25% | 32% | No |
| HIP | 99% | 32% | Yes |
| ZEST | 6% | 83% | No |
| Reid 2018 | 24% | 83% | No |
| HORIZON RFT | 55% | 83% | No |

Both scores measure probabilistic accuracy and smaller values are better. We averaged over confirmations within a drug before averaging across the four drugs. The Gaussian method learns a mean and variance from the other three initial trials. The empirical method retains the three discrete estimates. Both update with the target drug’s first result. The same-drug method propagates its first estimate and sampling uncertainty. The zero-benefit model has a 2.5% one-sided false-positive probability at the primary margin.

| Forecast | Brier, achieved precision | Brier, first trial’s precision | Log loss, achieved | Log loss, first trial’s precision |
|---|---:|---:|---:|---:|
| ParticleGAN | 0.0763 | 0.2788 | 0.2864 | 0.7917 |
| Three other drug estimates | 0.0763 | 0.2787 | 0.2864 | 0.7916 |
| Gaussian model | 0.0723 | 0.2600 | 0.2796 | 0.7291 |
| Same drug’s first trial | 0.1630 | 0.3300 | 0.4830 | 0.8952 |
| Fixed zero benefit | 0.1194 | 0.1194 | 0.4833 | 0.4833 |

ParticleGAN missed the prespecified comparison across the three data-based alternatives. At achieved precision, adding between-trial variation of one anchor standard error gave a zero-margin Brier score of 0.0989 and log loss 0.3581. Over the design-based scenarios, the largest absolute difference between the primary ParticleGAN and discrete empirical forecast probabilities was 0.01 percentage points. The two ParticleGAN settings gave identical forecasts. Four distinct drug programs offer limited evidence about calibration in other programs. [Every forecast and observed result](validation.csv) · [Sensitivity to one omitted drug](benchmark.csv) · [Both forecast score comparisons](planning_scores.csv)

## Reproduce

Use the [shared research environment](../clinical_response_replication/README.md). From the repository root, run the following commands.

```sh
python research/verify_formulation.py --check-pypi
python research/replicated_benefit/test_replication.py
python research/replicated_benefit/forecast.py
python research/replicated_benefit/score.py
python research/replicated_benefit/planning.py freeze
python research/replicated_benefit/planning.py score
python research/replicated_benefit/sites.py
```
