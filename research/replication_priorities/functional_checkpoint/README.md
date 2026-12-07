# Can early mobility identify who still needs assistance after hip-fracture surgery?

In the acute hip-fracture trial, **89 of 90 patients needed help with at least one basic mobility task at inclusion on postoperative days 1–3**. Fifteen of those 89 still needed help at the follow-up assessment (17%, exact 95% interval 10–26%). The one person independent at inclusion was also independent at follow-up. Giving priority to everyone needing assistance at inclusion would therefore flag nearly the entire ward. [Acute trial and assessment definitions](https://doi.org/10.1371/journal.pone.0179867) · [Target groups](target_groups.csv)

The source was a 70-person subacute rehabilitation trial. At six weeks the assessment measured independent walking on level ground (FAC ≥4). Of 51 people with both visits, 5/9 who needed walking assistance at six weeks and 1/42 independent walkers needed assistance four weeks later. The external trial assessed bed mobility, chair transfer and walking (CAS), earlier in recovery. For patients needing assistance the model carried over a 55% risk from the subacute setting. The target rate was 17%. With 30 review places the model would reach an expected 5.1 of 15 documented shortfalls, compared with 5.0 by lottery and 5.2 with the full acute CAS. [Source trial](https://doi.org/10.1186/s12877-016-0388-x) · [Source follow-up flow](source_flow.csv) · [Target workbook](https://doi.org/10.1371/journal.pone.0179867.s002)

After seeing that almost everyone needed help initially, we tested an established alternative. The prefracture New Mobility Score measures indoor walking, outdoor walking and shopping. **Seven of 20** people with scores ≤6 needed help at follow-up, versus **8/70** with scores above six. Ranking by the original score would reach an expected **8 of the 15** with 30 places. This exploratory result supports testing whether adding prefracture function to discharge planning improves outcomes. Seven patients needing help would still be missed on average. [Earlier cohort establishing the threshold](https://doi.org/10.3109/17453674.2010.487240) · [Groups](prefracture_groups.csv) · [Review calculation](prefracture_review.csv)

At the measured visit, 7/45 assigned extra strengthening and 8/45 assigned physiotherapy alone needed help. The target outcome is a recorded CAS at follow-up. The separate result for ever reaching independence during admission was 39/45 in each arm. A review priority predicts assistance needs under the rehabilitation offered. Any advantage of extra strengthening or follow-up for an individual risk group requires its own treatment comparison. [Arm counts](target_arms.csv) · [Randomized mobility and strength comparison](../postoperative_strength/README.md)

## How accurate were the frozen forecasts?

| Forecast | Risk with no early shortfall | Risk with early shortfall | Brier score | Expected documented shortfalls reached |
| --- | ---: | ---: | ---: | ---: |
| source prevalence | 11.8% | 11.8% | 0.1413 | 5.0 |
| carry forward | 0.0% | 100.0% | 0.8222 | 5.1 |
| source group rate | 3.5% | 55.0% | 0.2825 | 5.1 |
| ParticleGAN primary | 2.3% | 54.6% | 0.2796 | 5.1 |
| ParticleGAN challenger | 2.3% | 54.0% | 0.2752 | 5.1 |

Lower Brier scores indicate more accurate probabilities. We compared forecasts fitted in the source trial against individual outcomes in the separate target trial, pooling rehabilitation arms. The source prevalence also gives the uniform lottery when review places are limited. Missing-outcome bounds in the score table vary outcomes for everyone with a usable checkpoint. These bounds address missingness within the recorded cohort. The primary model failed the prespecified advancement rule. [Protocol](PROTOCOL.md) · [Frozen source forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/blob/d43191f2dcc683003932a45583fcf3653696c074/research/replication_priorities/functional_checkpoint/forecasts.csv) · [Scores and missingness bounds](scores.csv) · [Review yields](review.csv)

## Reproduction

Use the shared treatment environment with pandas, SciPy and openpyxl installed. Run from the repository root. The first command downloads the original source file if the path is empty. The target command can also download the published workbook when run without `--source`. All input data files have fixed SHA-256 checks. [ParticleGAN environment](../risk_readout/README.md) · [ALZ formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/functional_checkpoint"
python3 -B "$study/development.py" "/tmp/hip.xlsx"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" --data-dir "$study" --check-pypi || exit 1
  done
done
python3 -B "$study/forecast.py"
python3 -B "$study/target.py"
```

To reproduce the exploratory comparison, save the original target workbook and run `python3 -B research/replication_priorities/functional_checkpoint/prefracture.py /path/to/workbook.xlsx`. [Target workbook](https://doi.org/10.1371/journal.pone.0179867.s002)
