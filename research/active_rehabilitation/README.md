# Does adaptability treadmill training increase independent walking after hip fracture?

In a three-arm randomized hip-fracture rehabilitation trial, 24 people received treadmill training with projected obstacles and stepping targets and 23 received conventional treadmill training. At ten weeks, **15/17 versus 16/17** assessed people could walk on level ground without another person’s support or supervision (Functional Ambulation Category ≥4). A walking aid could still be used. The difference was −5.9 percentage points (95% CI −29.0 to +16.9). Seven and six outcomes respectively were missing. The possible difference among all 47 randomized to the two treadmill arms spans −33.2 to +22.1 points. Comparative benefit remains uncertain. The third arm received usual physiotherapy. [Van Ooijen trial](https://doi.org/10.1186/s12877-016-0388-x) · [Counts and intervals](randomized_response.csv)

During subsequent falls surveillance, 4/14 people in the adaptability group and 5/16 in the conventional treadmill group reported at least one fall. Each group reported 11 falls. The authors list 0.81 and 0.77 falls per person-year. For conventional training, the 11 falls divided by 15.14 listed person-years would give 0.73. Follow-up was incomplete, and the trial cannot establish which approach prevents falls. [Van Ooijen trial, fall incidence table](https://doi.org/10.1186/s12877-016-0388-x)

## What could be learned from a pretreatment walking score?

In the independent SWalker cohort, baseline ambulation categories were 0 to 2. Of nine people at category 2, three later reached category 4 or above. In the two target treadmill arms, 32 people began at 2, 14 began at 3 or 4, and one lacked a baseline category. Only category 2 was observed in both studies. Restricting forecasts to the observed source range gives one score for all available target baselines. Using that same score for the missing baseline yields no variation by person. Subtracting any constant from both arms leaves their difference and standard error unchanged. This support check makes a fresh fit unnecessary. The six-week timed walking test used in a previous ParticleGAN study was measured after randomization and would adjust away part of the treatment course. [Source workbook](https://doi.org/10.5281/zenodo.4549307) · [Baseline counts](support.csv) · [Calculation](adjustment.csv)

## What did a weight-bearing robot add to conventional walking aids?

A separate assessor-blinded trial randomized 126 previously mobile adults undergoing total hip replacement for femoral neck fracture. At one month, 63 people per group averaged 51.0 metres (SD 9.6) with visual weight-bearing feedback or 45.2 metres (SD 7.7) with conventional aids in three minutes. The difference was **+5.8 metres** (approximate 95% CI +2.7 to +8.9 from the rounded means and SDs, independent-arm Welch interval). Mean pain scores were 2.2 versus 2.5. The paper lists complications among the observations, but its results give no arm-specific counts. The trial supports an early performance gain in this selected population. Its outcomes leave lasting independent walking and comparative harms unresolved. The device and comparator differ from both SWalker and the treadmill trial. [Liu trial, Tables 1 and 2](https://doi.org/10.1186/s13018-025-06035-0)

## Analysis and replay

This retrospective analysis uses previously examined public trials. A participant is counted once. Report the observed active-minus-control risk difference with a Newcombe 95% interval. The all-randomized bounds assign every missing active and control outcome in opposing directions. Those bounds describe this sample and exclude sampling uncertainty.

For each forecast, compute each participant’s observed outcome (0 or 1) minus their externally estimated probability. The difference of arm means gives the adjusted estimate. Compare interval widths using the same approximate Welch method for both estimates. Subtracting the constant source prevalence reproduces the unadjusted estimate and its Welch interval. Brier score is mean squared probability error, with smaller values better. Attrition can affect both estimates. Prognostic accuracy alone cannot identify who benefits from treatment. [Arm contrasts](randomized_response.csv) · [Adjustment results](adjustment.csv) · [Baseline coverage](support.csv)

Use the project’s participant-outcomes environment and run the following from the repository root.

```sh
python -B research/active_rehabilitation/response.py
python -B research/verify_formulation.py --check-pypi
```
