# Did extra knee-strength training restore independence with tolerable movement pain?

**32/45** people assigned extra knee-extension training after hip-fracture surgery and **34/45** assigned standard inpatient physiotherapy alone both regained independent basic mobility during admission and reported no or light pain during a completed follow-up Timed Up and Go test. The documented difference was −4.4 percentage points (95% CI −22.2 to +13.6). In each arm 39 people regained basic mobility. The counts support a distinction between regaining a movement and performing a timed walking task comfortably. They leave the effect of the extra inpatient sessions on this joint goal uncertain. [Inpatient randomized trial](https://doi.org/10.1371/journal.pone.0179867) · [Original participant data](https://doi.org/10.1371/journal.pone.0179867.s002) · [Joint counts](patterns.csv)

Among the 39 independently mobile people in each arm, four on added training and three on usual physiotherapy reported at least moderate pain during the follow-up test. Three and two had unknown task pain or test completion. Allowing all five indeterminate primary outcomes to take either value gives a sample difference from −8.9 to +2.2 points. Pain was measured during the follow-up test. The independence outcome reflects whether the person regained basic transfers and walking during admission. The two assessments occurred in the same person within that period. [Assessments and definitions](https://doi.org/10.1371/journal.pone.0179867) · [Arm results](endpoints.csv)

Pairing independence with a gain of at least 10 percentage points in the fractured-to-contralateral knee-extension force ratio gave **19/45 versus 11/45**, a +17.8-point difference (95% CI −1.7 to +35.5). That gain threshold is exploratory at the individual level. The investigators discussed 10 points when planning a between-group comparison. The force-ratio result is a reason to measure strength, pain and mobility together in a larger study. [Effect estimates](differences.csv) · [Original study design](https://doi.org/10.1371/journal.pone.0179867)

### After inpatient rehabilitation

A separate trial randomized 232 functionally limited older adults after standard hip-fracture rehabilitation. Compared with a nutrition attention control, six months of home-based functional exercise improved the Short Physical Performance Battery by 0.8 points (95% CI 0.4–1.2) and daily activity on the AM-PAC by 3.5 points (0.9–6.0). Both findings persisted in the trial’s analysis allowing for missing follow-up. This supports a modest functional benefit in that later setting. In the 210-person CAP trial, a different home programme yielded community walking of at least 300 m in six minutes at 16 weeks in 22.9% versus 17.8% under an active control, an inconclusive difference. The goal being tested matters when assessing a rehabilitation programme after discharge. [Home functional-exercise trial](https://pubmed.ncbi.nlm.nih.gov/24549550/) · [CAP trial](https://pubmed.ncbi.nlm.nih.gov/31503309/)

## Can the model forecast who will meet both goals?

We held out whole participants. Each forecast had only the treatment assignment and fracture type (femoral neck or trochanteric). One ParticleGAN learned the documented joint outcome directly. Another approach multiplied the two component forecasts, which assumes conditional independence. The baselines used Jeffreys-smoothed trial counts. Each half trained the forecast for the other half. Every randomized participant entered this check. Brier scores below average individual squared probability error, with lower values indicating greater accuracy.

| Forecast | Tested in half 0 | Tested in half 1 | All held-out participants |
| --- | ---: | ---: | ---: |
| Training half, arm rate | 0.1952 | 0.1984 | 0.1967 |
| Training half, arm and baseline group | 0.1788 | 0.2027 | 0.1905 |
| Product of observed component rates | 0.1842 | 0.2259 | 0.2046 |
| ParticleGAN fit to joint response | 0.2152 | 0.2727 | 0.2433 |
| Product of ParticleGAN component forecasts | 0.2324 | 0.2727 | 0.2521 |

Neither ParticleGAN approach beat all three frequency baselines in both halves. These checks test prediction within one small trial. Matching an observed response probability does not identify who would benefit more from one treatment than the other. [Held-out probabilities](predictions.csv) · [Predicted and observed arm differences](accuracy.csv) · [Study protocol](https://github.com/difflabai/alz-perturb-gan/blob/03a7974c40edef92d3f7311b069afec845c42502/research/replication_priorities/paired_rehabilitation/PROTOCOL.md)

## Reproduction

The extractor checks the original workbook digest and the first component’s earlier whole-person split. The clinical denominator includes all randomized participants except for the explicitly labeled baseline subgroup. A known failure on either component rules out a joint response even when the other assessment is missing. Sample ranges address missing statuses, and the reported 95% intervals address sampling uncertainty in the difference in documented response. [Workbook extractor](cohort.py) · [Cross-tabulations](patterns.csv)

Run from the repository root in the pinned treatment environment with openpyxl. The first two commands check the study. Pass `--source PATH` to the extractor for an offline copy. The loop checks all three targets from training data with the same ALZ Unified v17 formulation and ParticleGAN 0.16.2. The first component reuses the identical fitted folds from the original single-outcome study. [Training environment](../risk_readout/README.md) · [ALZ formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/paired_rehabilitation"
first="$root/postoperative_strength"
python3 -B "$study/cohort.py"
python3 -B "$study/evaluate.py" --first-study "$first"
for fold in 0 1; do
  for data in "$first/fold$fold" "$study/fold$fold/second" "$study/fold$fold/both"; do
    for seed in 22 251; do
      python3 -B "$root/participant_decisions/train_profiles.py" primary "$seed" --data-dir "$data" --check-pypi || exit 1
    done
  done
done
```
