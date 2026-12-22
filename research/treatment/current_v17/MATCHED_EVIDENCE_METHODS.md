# How we tested new spine fractures from changes in hip bone density

[Patient summary](MATCHED_EVIDENCE.md) · [Plan](MATCHED_EVIDENCE_PLAN.md) · [Inputs](same_question/inputs.csv) · [Outcomes](same_question/endpoints.csv) · [Harms](same_question/events.csv)

**Retrospective, 22 December 2026.** We selected this drug after seeing earlier results. We recorded the [design](https://github.com/difflabai/osteoporosis-perturb-gan/commit/508edb8a0759d25ecfdadeb3893d031bdb915bb1), [training code](https://github.com/difflabai/osteoporosis-perturb-gan/commit/8e6b75a8648f3f6fb6fc42fa7fd0bf717f282954) and [forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/bae0adc2081f9872dc6f4ef1d6c3a906b723c844) before automated scoring. The outcomes were public and known to us. The comparisons measure errors on a selected drug. They cannot estimate the chance of discovering an effective treatment.

## What did we count?

At 24 months, how many people had at least one new vertebral fracture on imaging? We used **annual 5 mg intravenous zoledronic acid versus placebo**. Positive numbers are fewer people affected per 100. Differences use the reported analysis sets. We kept painful fractures, event rates and time to first fracture separate. These are repeated tests of one treatment, with differences in age, sex, prior fracture and care.

| Study | Total hip density advantage | With a new fracture, drug vs placebo | Fewer per 100 | ParticleGAN | Line |
| --- | ---: | --- | ---: | ---: | ---: |
| [Men](https://www.ncbi.nlm.nih.gov/books/NBK391002/?report=printable) | 2.15 points | 9/553 vs 28/574 | 3.25 | 1.86 | 1.74 |
| [HORIZON-PFT](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2007/022080s000_MedR_P1.pdf#page=50) | 4.69 | 63/2,822 vs 220/2,853 | 5.48 | 4.17 | 4.74 |
| [ZONE](https://link.springer.com/article/10.1007/s00198-016-3736-y) | 4.03 | 10/330 vs 29/327 | 5.84 | 4.45 | 4.92 |

The estimates use the between-arm difference in percentage change in total hip bone density. For each method we predicted a reduction in log odds. We subtracted it from the log odds in the trial’s placebo group and converted back to risk. **The observed control risk is required.** This does not forecast an untreated group’s risk from scratch. The raw log odds errors averaged 0.50 with ParticleGAN, 0.41 for the line and 0.47 for nearby trials.

* **Men.** In the [registry](https://clinicaltrials.gov/study/NCT00439647?tab=results) only 56 versus 63 contributed to the hip estimate at two years (2.31% vs 0.16%). The fracture comparison used many more men. The [published comparison](https://pubmed.ncbi.nlm.nih.gov/23113482/) and [review](https://www.ncbi.nlm.nih.gov/books/NBK391002/?report=printable) report about 1.6% versus 4.9%. Eligibility depended on bone density and prior fracture. The trial allowed a prior scan to stand in for missing follow-up.
* **HORIZON.** We used the 0–24 month row for stratum I in [table 2](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2007/022080s000_MedR_P1.pdf#page=50). This stratum excluded concurrent osteoporosis treatments allowed in stratum II. We kept the trial-level hip estimate already in our [training source](linked/pairs.csv). The frozen input references the figure. [SABRE table 1, row 13](https://doi.org/10.1002/jbmr.4433) supplies the exact 4.69. We did not establish a separate stratum I density group size. This trial-level link across groups cannot establish a within-person association.
* **ZONE.** In [Japan](https://link.springer.com/article/10.1007/s00198-016-3736-y), participants had prior vertebral fractures. The main analysis included 621 women among 661 participants. Hip data at 24 months came from 172 vs 198 people (figure 3c). Counts here give crude risks. Survival estimates in the paper use time under observation. It also reports 5/330 versus 17/331 clinical vertebral fractures. We did not add those cases to imaging counts.

## How much could missing scans change the result?

| Study | Starters, drug vs placebo | Omitted from scan comparison | If neither group has extra cases | Extreme range per 100 |
| --- | --- | --- | ---: | ---: |
| Men | 588 vs 611 | 35 vs 37 | 3.05 | −2.90 to +9.11 |
| HORIZON stratum I | 3,045 vs 3,039 | 223 vs 186 | 5.17 | −2.15 to +11.29 |
| ZONE | 333 vs 332 | 3 vs 5 | 5.73 | +4.83 to +7.24 |

We assigned every person outside the measured comparison a new fracture on treatment and none on placebo, then reversed the assignments. These are bounds on missing group membership, conditional on the counts in the report. They give no protection against earlier scans missing later fractures. **ZONE illustrates why this matters.** 75/333 vs 48/332 did not finish, 8.06 extra per 100 (95% interval 2.16 to 13.92). Only eight were absent from the fracture denominator. We lack the joint outcomes after stopping. See [scan counts and bounds](same_question/observed.csv).

## What could outweigh a benefit?

* [HORIZON, three years](https://www.nejm.org/doi/full/10.1056/NEJMoa067312). Serious atrial fibrillation in the safety population across both strata was reported in 50/3,862 vs 20/3,852, an excess of 0.78 per 100 (0.36 to 1.22). The adjudicated counts differ. In [stratum I](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2007/022080s000_MedR_P1.pdf#page=9) 171/3,035 vs 151/3,031 stopped drug after an adverse event and 66/3,045 vs 56/3,039 left the trial for this reason. These time frames and populations differ from the two-year fracture outcome.
* [ZONE](https://link.springer.com/content/pdf/10.1007/s00198-016-3736-y.pdf#page=8). Fever affected 131/333 vs 11/332. Serious events occurred in 58/333 vs 44/332 (excess 4.16 per 100, −1.33 to 9.65). Adverse events led 12 vs 6 to stop drug. In [men](https://clinicaltrials.gov/study/NCT00439647?tab=results) 11 vs 11 left the study for adverse events.
* [ZEST II](https://clinicaltrials.gov/study/NCT02589600?tab=results). For women in long-term care, the rate ratio for all incident fractures over three years was 1.05 (0.90 to 1.22). This is a different population, outcome and unit. It provides no clear support for broadening this conclusion to all fractures in frail residents.

Drug-specific adverse effects, observed time and joint outcomes matter. Subtracting a three-year rhythm event rate from a two-year spine result would give a misleading measure of net benefit.

## How well did ParticleGAN predict the size of the benefit?

We excluded zoledronic acid, alendronic acid, ibandronic acid and risedronic acid. The [main training data](same_question/training.csv) cover 7 trials of 7 drugs. Each drug had equal weight, divided between its trials. The outcome of the treatment being tested was held out. Each test trial had one vote. Every main test input lay inside the range of magnitudes in training.

| Method | Average absolute error in people per 100, lower is better |
| --- | ---: |
| **ParticleGAN, main estimate** | 1.36 |
| Line through zero on real trials | 1.06 |
| Average of similar real trials | 1.26 |
| Assume no effect | 4.86 |
| ParticleGAN with unrelated inputs and outcomes | 4.98 |
| ParticleGAN without added training noise | 1.89 |
| ParticleGAN on the first half of training medicines | 1.30 |

At 750, 1,500 and 3,000 steps the main errors were 1.35, 1.39 and 1.36. The two final seeds scored 1.35 and 1.38. Neither beat the best simple method. Leaving out each main trial in turn never gave the main model the lead over all the controls. With half the drugs a line missed by 1.11. Allowing the other bisphosphonates back in (13 trials of 10 drugs) gave 1.52 for ParticleGAN and 1.09 for a line. The main model and both measured estimates ordered the three effects correctly. Both the line and the model missed the two-per-100 screen in men and cleared it in HORIZON and ZONE.

The half-size run is a sensitivity check on one fixed subset of the same trials. The small number of trials and a single selected drug make comparisons of tuning choices unstable. The calculations do not pool participants, adjust for all the questions tried or convert a screening threshold into a clinical recommendation.

## Reproduce the estimates

1. [Assemble the contrasts](matched_evidence_trial.py). We transcribed the linked evidence into separate endpoint and safety files. Where possible we calculated an unadjusted difference between independent proportions with a 95% Newcombe interval using Wilson limits without continuity correction. Each source’s adjusted analysis stays separate. We retain the original follow-up and event definitions. Figures are rounded for reading.
2. [Fit and freeze](matched_evidence_fit.py). The [ALZ unified_v17 settings](../formulation.active.json) run on [ParticleGAN 0.19.1](RELEASE.md). Standardize within training data, reversing both signs together to enforce symmetry. This adds no trials. The main model learns a joint distribution of input and outcome from batches with independent Gaussian noise of 0.1 on both standardized coordinates and a variance correction. The broken-pair control samples outcomes independently. The plain fit omits this smoothing. We kept [all runs](same_question/runs.csv), including both seeds (22 and 251). All 10 reached 3,000 steps.
3. [Predict](outside_fit.py) on 4,096 draws per checkpoint per seed with inference noise 0.25. Weight outcomes by proximity to the query using a Gaussian with width 0.5 in standardized units. Subtract the estimate after reversing the query sign and halve the difference. Average the final two seed estimates. Use the same sign convention for real-study controls. This clinical model uses trial summaries alone. The [earlier shortlist](PREFERENCES.md) used separate molecular evidence.
4. [Check](matched_evidence_eval.py) the [locked forecasts](same_question/forecasts.json), [every error](same_question/errors.csv), [scores](same_question/summary.csv) and [omitted-trial checks](same_question/comparisons.csv). The stored generators and priors reproduce the recorded draw hashes.

Use Python 3.11 in the [release environment](../requirements.txt) from this directory. Set `WHEEL` to the published wheel for 0.19.1. The following replay uses the committed inputs without fetching trial records.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B matched_evidence_fit.py --wheel "$WHEEL"
python -B matched_evidence_trial.py --check
python -B matched_evidence_eval.py --check
python -B -m unittest test_matched_evidence
```

For a fresh fit, run the following in the same environment. It trains outside the repository and compares against the committed forecasts.

```bash
MODELS="$(mktemp -d)"
python -B matched_evidence_fit.py --wheel "$WHEEL" --root "$MODELS" --fit $(seq 0 9)
python -B matched_evidence_fit.py --wheel "$WHEEL" --root "$MODELS"
```
