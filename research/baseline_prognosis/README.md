# Does robot-assisted walking after hip fracture lead to independence from walking aids?

In the nonrandomized SWalker cohort, 9/10 people in robotic rehabilitation and 18/24 in conventional rehabilitation recovered some walking. None of the 10 SWalker participants and 2 of 24 controls recovered walking without a recorded aid. Adjusting for age and initial function left a 4.5-point Barthel Index difference with a wide 95% interval (−8.1 to 17.0).

The 34 participants were nursing-home hip-fracture patients in a nonrandomized comparison of SWalker and conventional rehabilitation. Mean age was about 87 years in both groups. The robotic group entered with substantially worse daily function (mean Barthel 28.0 versus 41.0). Mean scores at the follow-up assessment were 40.0 and 44.4. A comparison of final scores alone favored conventional care, while change and baseline adjustment favored SWalker. The adjusted interval spans clinically different outcomes. Selection, rehabilitation duration and care setting limit causal interpretation. [Trial registry](https://www.isrctn.com/ISRCTN28049001) · [Clinical publication](https://pubmed.ncbi.nlm.nih.gov/35580104/) · [Individual measurements](https://doi.org/10.5281/zenodo.4549307)

The released field labeled independent walking was positive in 6/10 and 12/24. Its definition differs in practice from walking with no recorded device. A conventional walker alone was recorded for 8/10 and 5/24. The no-aid field gave 0/10 and 2/24. The any-walking field gave 9/10 and 18/24. Those distinctions matter when the goal is getting around unaided. The workbook provides no comprehensive harms assessment or comparable follow-up for recurrent fractures. [Walking outcomes and intervals](events.csv) · [Authors’ report](https://doi.org/10.1109/TNSRE.2022.3175688)

A separate randomized trial of 126 people after total hip arthroplasty for femoral neck fracture found better one-month walking and hip-function measures with visualized load-bearing feedback than with conventional walking aids. It tested a different device and population. That evidence supports evaluating early mobility directly in a randomized SWalker comparison with common follow-up and an explicit definition of independent walking. [Independent trial](https://pubmed.ncbi.nlm.nih.gov/40682167/)

## How much does baseline function explain?

The endpoint was Barthel Index at the end of rehabilitation. ANCOVA adjusted for baseline Barthel Index and age. Positive differences favor the first arm. The intervals use HC3 robust standard errors. They describe complete records and do not correct for selection, multiple outcomes or missing participants.

| Comparison | Difference in change (95% CI) | Baseline-adjusted difference (95% CI) |
|---|---:|---:|
| SWalker versus Conventional rehabilitation | 8.67 (-3.23 to 20.56) | 4.49 (-8.05 to 17.04) |

Nine of ten SWalker participants had an age and baseline Barthel combination inside the control group’s observed range. In nine baseline-matched pairs, improvement differed by 5.0 points, including across equally good matches. The control upper-quartile Barthel score of 50 exceeded every treated participant’s baseline score. A subgroup prediction at that value requires extrapolation. Baseline adjustment cannot recover the effects of unmeasured selection. [All clinical contrasts](effects.csv) · [Baseline overlap and matching sensitivity](overlap.csv)

## Did ParticleGAN improve prognosis?

The test forecast each reserved comparison participant’s follow-up using only pretreatment measures. Each fold’s training data contained comparison participants from the opposite fold. The analysis used 24 distinct comparison participants across the two test folds. A participant’s post-treatment outcome never entered their own forecast. Errors below are in Barthel points. Smaller values indicate more accurate forecasts. [Errors by fold](scores.csv) · [Arm-level differences after prognostic adjustment](residuals.csv)

| Forecast | Mean absolute error | Root mean squared error |
|---|---:|---:|
| Carry baseline forward | 10.42 | 18.76 |
| Baseline plus mean control change | 10.80 | 19.14 |
| Mean control follow-up | 16.63 | 21.64 |
| Linear regression | 12.64 | 22.07 |
| Kernel on the observed controls | 15.32 | 22.10 |
| ParticleGAN primary | 15.07 | 22.03 |
| ParticleGAN challenger | 15.07 | 22.03 |

The primary model failed the requirement to beat every simple method on both metrics overall and in each fold. For each paired seed in both folds, the primary and challenger yielded exactly equal generator, critic and prior tensors. Their agreement provides no independent confirmation. The models estimate prognosis under comparison care. Identifying who benefits from assignment requires a credible treatment interaction. [Model decision](decision.json) · [Paired tensor comparisons](fit_comparison.csv) · [Interaction estimates](effects.csv)

## Reproduction

The two seeds (22 and 251) and two configurations use the shared ALZ Unified v17 trainer on ParticleGAN 0.16.2 for 3,000 updates each. Install the study requirements, then run the commands below from repository root. The reader fetches the original workbook and checks its SHA-256 digest. The repository stores aggregate results, model weights and their training receipts. The prognostic comparison was retrospective. The linked event counts and the range over equally good matches are exploratory. [Registered analysis and amendments](PROTOCOL.md) · [Sources and field definitions](design.json) · [ALZ model settings](../patient_outcomes/formulation.json)

```sh
python -m pip install -r research/baseline_prognosis/requirements.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B research/baseline_prognosis/clinical.py
python -B research/baseline_prognosis/patient_events.py
python -B research/baseline_prognosis/evaluate.py
python -B research/baseline_prognosis/compare_fits.py
python -B research/verify_formulation.py --check-pypi
```

To refit a single checkpoint, run `python -B research/baseline_prognosis/learn.py fit 0 primary 22` in an isolated checkout. The two folds, variants and seeds are listed in the training receipts.
