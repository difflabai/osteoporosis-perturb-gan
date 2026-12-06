# What fracture risk can be ruled out during a bisphosphonate holiday?

After three annual zoledronic acid infusions, 30/486 women who stopped and 14/469 who continued had a new vertebral fracture on follow-up imaging. That is 3.2 more per 100 assessed over the next three years (95% CI 0.5 to 6.0).

## What happened to patients

The HORIZON extension randomized 1,233 postmenopausal women to placebo or three further annual 5 mg zoledronic acid infusions. Paired spine films were available for 486/617 and 469/616, respectively. The crude stop-to-continue risk ratio for a new morphometric vertebral fracture was 2.07. Without assumptions about the 278 participants lacking paired films, the risk difference across randomized participants is poorly determined. Allowing every unmeasured imaging endpoint to take either value gives −21.3 to +23.8 per 100. Death also limits interpretation of a hypothetical later film. There were 51 first clinical fractures in each arm, with a continuation-to-stopping hazard ratio of 1.04 (0.71 to 1.54). The trial recorded transient creatinine increases greater than 0.5 mg/dL in 18 continuing participants versus four stopping. [HORIZON extension](https://doi.org/10.1002/jbmr.1494) · [Trial report, pp. 9 and 15](https://www.novctrd.com/ctrdweb/trialresult/trialresults/pdf?trialResultId=3662) · [Absolute differences and missingness](absolute.csv)

The earlier FLEX trial studied five additional years of oral alendronate after about five years of initial treatment. Clinical vertebral fractures occurred in 23/437 assigned to stop and 16/662 assigned to continue, or 2.8 more per 100 after stopping. Hip fractures occurred in 13/437 and 20/662, respectively. Among women without a baseline vertebral fracture, a post hoc FLEX analysis estimated a nonvertebral fracture risk ratio of 0.50 (0.26 to 0.96) for continuation at femoral-neck T-scores ≤−2.5 and 1.41 (0.75 to 2.66) at T-scores above −2 (interaction P=.019). This supports assessing residual fracture risk when considering a holiday. Each drug, prior duration and fracture site matters. [FLEX trial](https://jamanetwork.com/journals/jama/fullarticle/204789) · [FLEX subgroup analysis](https://pubmed.ncbi.nlm.nih.gov/20200926/)

## Does borrowing from the earlier trial change the conclusion?

FLEX estimated an adjusted morphometric vertebral fracture risk ratio of 0.86 (0.60 to 1.22) for continuation versus stopping. We reversed the direction to forecast the three-year HORIZON stop-to-continue ratio. The target uses the observed two-by-two risk ratio among women with paired films. The oral and intravenous treatments and the observation periods differ. [Earlier trial](https://jamanetwork.com/journals/jama/fullarticle/204789) · [Trial populations and effect scales](anchor.json)

ParticleGAN forecast a risk ratio of 1.42 and the earlier trial alone forecast 1.16. Both underestimated the observed 2.07. Neither the trial alone nor the model could rule out 50% more imaging-detected vertebral fractures after stopping. At a continued risk of 3%, that margin corresponds to 1.5 additional fractures per 100. It is an illustrative research margin. With the observed arm sizes and 3% continued risk, direct enumeration of binomial event counts gave a 2.57% false clearance rate for the half-count trial-only rule and 1.59% for the model under that boundary. These finite-sample rates depend on the continued risk. [Sparse-count sensitivity](sensitivity.csv)

| Evidence used | Estimated loss (Stop/continue risk ratio) | Upper 97.5% bound | Margin cleared | Chance of false clearance at the margin |
| --- | ---: | ---: | --- | ---: |
| Later trial alone | 2.07 | 3.85 | No | 2.50% |
| Prior centered on zero harm | 1.79 | 3.12 | No | 3.06% |
| Earlier trial estimate | 1.84 | 3.21 | No | 2.33% |
| Half the earlier estimate | 1.82 | 3.17 | No | 2.67% |
| Linear regression | 1.92 | 3.34 | No | 1.59% |
| Observed-data kernel | 1.92 | 3.35 | No | 1.54% |
| ParticleGAN, unguarded | 1.92 | 3.34 | No | 1.59% |
| ParticleGAN, with training-range check | 1.92 | 3.34 | No | 1.59% |

The threshold is a risk ratio of 1.50. The upper bound uses the trial estimate alone in the first row and a normal prior in the borrowing rows. At the primary cap, the prior can contribute up to 20% of the combined precision. We hold the earlier results and the new trial’s standard error fixed. The last column describes repeated trials when the true harm is exactly the margin. It is not the chance of harm to an individual. The two ParticleGAN settings gave identical estimates. [Estimates across margins and borrowing weights](borrowing.csv) · [Forecast errors](errors.csv) · [Outcomes under alternative true effects](operating.csv)

### Calibrating the decision

Let the later estimate be `y`, its standard error `s`, the historical center `c`, the maximum acceptable loss `m`, and the prior-to-trial precision ratio `r`. The nominal rule clears withdrawal when `y < m + r(m − c) − 1.96 s √(1+r)`. With a fixed earlier study, the chance of clearing a true loss of `m` depends on both the forecast and the margin. To retain a 2.5% conditional error under the normal approximation for every fixed prior, the cutoff for `y` must return to `m − 1.96 s`. Thus calibration gives the same decision as the later trial alone in this one-dimensional comparison. This result is conditional on the stated sampling model and standard error. [Decision calculation](evaluate.py) · [Calibrated results](decision.json)

## Reproduction

Seven forecasts were frozen from the earlier contrast before the numerical comparison with the later trial. The outcomes of these published trials were available while writing the design. The four saved ParticleGAN fits use the ALZ Unified v17 formulation, two seeds per setting, and eight development drug programs from the other two diseases. Statistical transfer between those programs and withdrawal studies is uncertain. A shared-range check tests only the historical estimate divided by its standard error. [Analysis protocol](PROTOCOL.md) · [Forecast snapshot](https://github.com/difflabai/osteoporosis-perturb-gan/blob/a3bac41/research/withdrawal_margins/forecasts.csv) · [Shared formulation](../patient_outcomes/formulation.json)

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B research/withdrawal_margins/project.py
python -B research/withdrawal_margins/evaluate.py
python -B research/withdrawal_margins/clinical.py
python -B research/withdrawal_margins/sensitivity.py
python -B research/verify_formulation.py --check-pypi
```
