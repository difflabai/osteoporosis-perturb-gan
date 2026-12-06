# Can baseline independence guide selection for robotic walking after hip fracture?

The available records cannot support that selection. Only one of ten SWalker recipients entered with a Barthel Index above 30. Each training fold had zero or one recipient above the cutoff. Both fits therefore pooled baseline groups. Allocation was nonrandomized.

The hip-fracture rehabilitation dataset compares 10 participants who received robot-assisted gait training with 24 who received conventional rehabilitation. It records change in Barthel independence and walking recovery. The active group started with more dependence. [Study registry](https://www.isrctn.com/ISRCTN28049001) · [Source workbook](https://doi.org/10.5281/zenodo.4549307)

## What baseline function added

Across folds, the crude between-arm difference in Barthel change was +8.67 points. The earlier analysis adjusting for baseline function and age estimated +4.5 points (95% CI −8.1 to +17.0). The simple arm means predicted the crude contrast to within 0.17 points on average. ParticleGAN missed by 5.30 points. Neither estimate removes selection bias. A randomized comparison with both rehabilitation arms represented across baseline independence levels would address the treatment decision. [Group counts](support.csv) · [Held-out effects and uncertainty](contrasts.csv) · [Exploratory interaction](interactions.csv) · [Results at each burden](policies.csv)

No SWalker participant recovered walking without a recorded aid, compared with two of 24 conventional-rehabilitation participants. Nine of ten and 18 of 24 respectively recovered some walking. The workbook distinguishes assisted walking from unaided mobility. Small arm counts and nonrandom allocation leave comparative effectiveness uncertain. [Functional event counts](functional_events.csv) · [Parent clinical analysis](../baseline_prognosis/README.md)

## Held-out predictions

The model learned observed change in each treatment arm. The baseline cutoff and group means were calculated on training participants. Each participant was held out once. The first error measures agreement with held-out group differences. The second compares predicted and actual change under the treatment each participant received. Both are mean absolute errors in Barthel points, weighted by the number of held-out participants. Lower values indicate closer agreement. [Results by fold](scores.csv)

| Prediction | Error in group treatment difference | Error in observed change |
| --- | ---: | ---: |
| Arm mean | 0.17 | 10.74 |
| Arm-by-group mean | 0.17 | 10.74 |
| Equal-weight average of both means | 0.17 | 10.74 |
| ParticleGAN primary | 5.30 | 11.20 |
| ParticleGAN challenger | 5.31 | 11.51 |

At the middle trade-off of five Barthel points, the primary model did not beat both uniform choices in both folds. The two folds come from one cohort. Independent data would be needed to validate a choice of treatment. [Decision rule](PROTOCOL.md) · [Checks by fold](decision.json)

## Independent early rehabilitation cohort

A separate in-hospital study found a 12.5-point larger Barthel improvement with a smart walker than with a conventional walker (95% CI 2.7 to 22.3). Patients chose the device. This supports a randomized test of early daily function and leaves device selection by baseline independence unresolved.

Participants received standard rehabilitation after hip-fracture surgery in Taiwan. They selected a smart or conventional walker and trained during their hospital stay. Of 41 enrolled, 32 supplied complete measurements, 16 per group. Four withdrew, three had surgical complications and two needed intensive care. The smart-walker group improved 39.06 Barthel points and the conventional group 26.56. At discharge their raw difference was +7.81 points (95% CI −4.48 to +20.10). Adjusting for baseline Barthel using the arm-level paired measurements gave +11.06 points (+1.67 to +20.45). Self-selection, the omitted patients and unmeasured differences in prognosis limit the comparison. [Primary study, Tables 2 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC13769956/) · [Measured outcomes](smart_walker.json) · [Reconstructed estimates](external_effects.csv)

The frozen SWalker ParticleGAN predicted a between-arm change difference of +3.37 points. The empirical arm means predicted +8.67. Their absolute errors against +12.50 were 9.13 and 3.83 points, respectively. Both approaches substantially underestimated recovery within each arm. These studies used different devices and follow-up. The external report provides arm-level summaries, so the original baseline cutoff cannot be evaluated independently. [External forecasts](external_forecasts.csv)

The change in walking category favored the smart walker by 0.50 categories (unadjusted 95% CI −0.06 to +1.06). The authors’ sex-adjusted estimate was +0.71 (+0.10 to +1.32). Gait speed improved by a nominal 0.05 m/s more, and its association was uncertain after adjustment for sex. Quality of life also had a wide interval. Continued unaided walking after discharge would be a more direct endpoint for the independence decision. [Functional outcomes and sensitivity analyses](https://pmc.ncbi.nlm.nih.gov/articles/PMC13769956/)

## Why the two ParticleGAN settings previously produced identical weights

The shared ALZ configuration uses ParticleGAN 0.16.2, Unified v17, and positive prior noise. In the prior prognosis study the generator produced three values together. On the checksum-matched training inputs the released trainer took its vector pullback update on all four traced steps of each fold. This bypassed the generator operation where the two configurations use different transport constants. The prior 3,000-step fits yielded bit-identical generator, critic and prior tensors at each matched seed.

Here the generator predicts one change score with treatment arm included as a condition. In the traced treatment batches, the generator called the transport loss. All four new matched-seed checkpoint pairs differed at 3,000 steps. In a controlled probe, varying the number of conditions from one to four preserved the route. Changing a variable scalar to a constant scalar or a two- or three-coordinate input selected the pullback route. The change in route explains the earlier duplicate fits for these inputs. It supplies no additional patients or independent confirmation. [Recorded calls](route_probe.csv) · [Checkpoint comparisons](paired_fits.csv) · [Released dispatch predicate](https://github.com/HyperGAN/ParticleGAN/blob/v0.16.2/particlegan/_unified_v17/prior.py#L1540-L1575) · [Released training loop](https://github.com/HyperGAN/ParticleGAN/blob/v0.16.2/particlegan/training.py#L1048-L1116)

## Reproduction

The parent study reader verifies the source workbook by SHA-256. The original participant folds and the shared two configurations, seeds 22 and 251, and 3,000 updates per fit are recorded in the repository. The subgroup analysis is retrospective. Welch intervals describe individual held-out group contrasts where both arms have at least two observations. There is no multiplicity adjustment. [Clinical design](design.json) · [Training formulation](../patient_outcomes/formulation.json) · [Package release](https://pypi.org/project/particlegan/0.16.2/)

```sh
python -m pip install -r research/baseline_prognosis/requirements.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B research/conditioned_benefit/evaluate.py
python -B research/conditioned_benefit/routing.py
python -B research/conditioned_benefit/interactions.py
python -B research/conditioned_benefit/external.py
python -B research/verify_formulation.py --check-pypi
```

To retrain a single checkpoint in an isolated checkout, run `python -B research/conditioned_benefit/learn.py fit 0 primary 22`.
