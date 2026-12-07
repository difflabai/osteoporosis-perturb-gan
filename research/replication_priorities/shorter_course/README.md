# How much did a second zoledronate infusion add in early postmenopause?

Women aged 50–60 with T scores between −2.5 and 0 were randomized to zoledronate at baseline and year five, zoledronate followed by placebo, or placebo at both visits. **New radiographic vertebral fractures were documented over ten years in 23/351 assigned one infusion and 22/352 assigned two**, versus 39/351 assigned placebo twice. The primary publication’s two planned tests compared each active strategy with placebo, used multiple imputation for missing radiographs, and adjusted P values for multiplicity. Here the question is the incremental value of the second infusion. The crude fractions use the randomized denominators. [Trial report, table 2](https://doi.org/10.1056/NEJMoa2407031)

The two active groups received the same treatment in years 0–5. Among women with evaluable interval imaging in years 5–10, **13/300** on the single-infusion strategy and **13/297** on the repeat strategy had a new radiographic vertebral fracture. The twice-placebo group recorded **32/311**. The direct repeat-versus-single risk ratio was 1.01 (95% CI 0.48–2.14). The same figure reports fewer major osteoporotic fractures with repeat treatment (20 versus 28), with a wide reported relative estimate of 0.71 (0.41–1.24). These women had no previous clinical hip or spine fracture. Results in an older, higher-risk patient starting annual treatment address a different decision. [Years 5–10, Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13017583/#dgaf569-F1)

## How much extra risk is compatible with the counts?

The reduced-minus-continued difference was **+0.3 events per 100** (two-sided 95% interval −3.4 to +4.0). The one-sided 95% upper limit was **3.4 extra events per 100**. The one-sided count limit falls below five additional documented fractures per 100. A two-per-100 tolerance remains unresolved. The tolerances are illustrative. These score intervals cover the documented binary outcome under binomial sampling and omit uncertainty due to incomplete observation. [Arm counts](target.csv) · [Newcombe intervals](effects.csv) · [Tolerance checks](tolerances.csv)

Across the full ten-year trial, 991/1,054 participants had at least two evaluable spinal radiographs. For the separate years 5–10 comparison, the figure’s denominators were 51 and 55 below the original randomized totals in the single and repeat groups. A post hoc sensitivity uses the original totals and holds the repeat group at its 13 recorded fractures. Eight additional single-arm fractures among the 51 outside the interval comparison would put the one-sided upper bound above five extra fractures per 100. This is a hypothetical change in event counts. Eligibility, missing scans and survival affect which outcomes could actually be observed. [Trial methods](https://doi.org/10.1056/NEJMoa2407031) · [Interval counts](https://pmc.ncbi.nlm.nih.gov/articles/PMC13017583/#dgaf569-F1) · [Assumptions](followup.csv) · [Missing-event sensitivity](followup_sensitivity.csv)

## Could an earlier trial predict the reduced-course risk?

In HORIZON PFT’s extension, older women with osteoporosis who had received annual zoledronic acid for three years were rerandomized. New morphometric vertebral fractures occurred in 30/486 evaluable women who switched to placebo and 14/469 who continued for another three years. The younger prevention trial changed both the interval between infusions and the baseline fracture risk. [HORIZON extension, Figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3427916/)

Each method received the earlier arm counts and the observed continued-course count in the target trial. The target reduced-course arm was excluded from fitting and calibration. All publications were already available and had been inspected. The numerical predictions were committed before scoring. The public ALZ Unified v17 settings were fitted separately per source arm with ParticleGAN 0.16.2, 3,000 updates and seeds 22 and 251. The training data contained only treatment assignment and documented events. [Analysis plan](https://github.com/difflabai/alz-perturb-gan/blob/8e66ccaaa62b1b9166abea84faf4ca018cc478df/research/replication_priorities/shorter_course/PROTOCOL.md) · [Earlier trial counts](development.csv) · [Frozen forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/blob/0d4b1d42fdb8501010fea610e53a2bffb7ae0425/research/replication_priorities/shorter_course/forecasts.csv)

| Forecast | Reduced-course risk | Error (percentage points) | Brier score |
| --- | ---: | ---: | ---: |
| No incremental effect | 6.4% | 0.18 | 0.0612 |
| Earlier odds ratio | 12.5% | 5.95 | 0.0648 |
| Half the earlier log odds ratio | 9.0% | 2.42 | 0.0618 |
| Earlier absolute difference | 9.6% | 3.00 | 0.0621 |
| ParticleGAN primary | 12.5% | 5.92 | 0.0647 |
| ParticleGAN challenger | 14.1% | 7.51 | 0.0669 |

The earlier HORIZON trial led the primary ParticleGAN to forecast a 12.5% ten-year documented fracture risk with one infusion. The observed risk was 6.6%. Simply carrying over the two-infusion group’s risk gave 6.4%. The source trial established a vertebral-fracture benefit for three more annual infusions in its population. It overstates the evidence for a second dose at year five in these younger women. [Target scores](scores.csv) · [Paired differences in Brier score](brier_contrasts.csv)

For the odds-based forecasts, we applied the source odds ratio (reduced versus continued) to the target continued-course risk. Count estimates used a Jeffreys half-event correction. Model forecasts used the mean of the two seeds’ continuous risks after correction for eightfold enrichment of source events. The Brier comparison intervals hold the forecasts and target comparator count fixed and vary the reduced-arm event probability over its exact binomial interval. Each disease contributes one independent target trial. The scoring and tolerance analyses assess trial-group averages. [Baseline and model formulas](forecast.py) · [Change in the observed risk difference across trials](transport.csv)

## Would forecasting only the years after the second infusion change the result?

We repeated the forecast using the observed 13/297 risk in the repeat-infusion arm during years 5–10. For the single-infusion arm, the primary ParticleGAN forecast 8.7% and the challenger 9.9%. Carrying over the observed comparator gave 4.38%, close to the 4.33% observed (13/300). This check uses the actual interval of different treatment and inherits the uncertainty from interval imaging availability. [Secondary trial analysis, Figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13017583/#dgaf569-F1)

This post hoc sensitivity uses the reported continued-arm probability directly and leaves the earlier-trial contrasts fixed. [Six forecast errors](alternative_scores.csv)

## Reproduction

Run from the repository root in the shared treatment environment with SciPy installed. The fit command checks the current published ParticleGAN wheel, its digest and the ALZ formulation. The remaining commands reproduce the held-out comparison, tolerance checks and follow-up sensitivity offline. [Training environment](../risk_readout/README.md) · [Shared formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/shorter_course"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/clinical_events/train_arms.py" enriched "$setting" "$seed" --data-dir "$study" --check-pypi || exit 1
  done
done
python3 -B "$study/forecast.py"
python3 -B "$study/score.py"
python3 -B "$study/followup.py"
python3 -B "$study/alternative.py"
```
