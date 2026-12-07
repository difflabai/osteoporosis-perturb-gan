# Does extra leg-strength training help hip-fracture patients regain basic mobility?

Of 90 people randomized after hip-fracture surgery, 39/45 in each arm reached independent basic mobility during their hospital stay. The difference was 0.0 percentage points (95% CI −14.7 to +14.7). All participants received inpatient physiotherapy. The intervention added progressive knee-extension training of the fractured leg, three sets of ten repetitions per session, for an average of five sessions. Fracture type provided insufficient evidence for giving this add-on priority when places are scarce. [Trial](https://doi.org/10.1371/journal.pone.0179867) · [Participant workbook](https://doi.org/10.1371/journal.pone.0179867.s002) · [Arm counts and intervals](outcomes.csv)

Every participant with a femoral-neck fracture achieved independence before discharge (18/18 and 20/20). For trochanteric fractures the counts were 21/27 with extra training and 19/25 with comparison physiotherapy. Independence here means reaching the maximum Cumulated Ambulation Score during admission, covering bed mobility, chair transfer and walking. The data do not establish whether the person was independent at home. In a post hoc check prompted by the ceiling at discharge, 23/45 versus 24/45 had reached independence by postoperative day 5 and 33/45 in both arms by day 7. The table includes every day through the last recorded event. The models used only the original discharge endpoint. [Workbook definitions](https://doi.org/10.1371/journal.pone.0179867.s002) · [Daily cumulative counts](mobility_timing.csv)

The trial’s primary measure was knee-extension force in the fractured leg relative to the other leg. Its imputed intention-to-treat estimate favoured the add-on by 8.1 percentage points (95% CI −2.3 to +18.4). Paired force measurements were available for 41/45 and 39/45. The workbook permits reporting those observed changes by fracture type separately from the imputed estimate. The authors reported no adverse events attributed to the protocol and described hip pain during training. The question still open is whether training can improve sustained mobility after discharge at a tolerable burden. These acute data cannot establish a longer-term benefit or an effect on future fractures. [Paired force changes](secondary.csv) · [Trial outcomes and tolerability](https://doi.org/10.1371/journal.pone.0179867)

## Would targeting the extra places improve outcomes?

We assumed capacity for half the eligible participants. A uniform lottery gives everyone the same chance. Each learned rule estimated the difference in response between the randomized arms within each baseline group using half the participants. We then applied it to the other half and reversed the roles. Gains below are percentage points of documented response relative to the lottery, with conditional 95% intervals. A tied model implements the lottery exactly. [Frozen protocol](PROTOCOL.md) · [Evaluation counts](cells.csv) · [Offer probabilities, policy values and Brier scores](policies.csv)

| Rule | Train on fold 0, test on fold 1 | Train on fold 1, test on fold 0 |
| --- | ---: | ---: |
| Prespecified clinical rule | +3.9 (−18.6 to +24.6) | −2.7 (−21.4 to +18.7) |
| Training-arm frequencies | −3.9 (−24.6 to +18.6) | −2.7 (−21.4 to +18.7) |
| Primary ParticleGAN, positive draws | 0.0 (lottery) | 0.0 (lottery) |
| Primary ParticleGAN, continuous score | +3.9 (−18.6 to +24.6) | −2.7 (−21.4 to +18.7) |
| Challenger, positive draws | 0.0 (lottery) | 0.0 (lottery) |
| Challenger, continuous score | −3.9 (−24.6 to +18.6) | +2.7 (−18.7 to +21.4) |

Group 0 is femoral-neck fracture and group 1 is trochanteric fracture. The primary model tied the groups in both directions. The simple frequency rule selected a different fracture type each time and lost ground against a lottery in both evaluations. No targeting rule met the requirement for positive lower limits in both directions. Each interval conditions on that fold’s trained rule and observed mix of patients. The two directions come from the same trial. A population-level treatment effect and a reliable way to choose individual recipients require different evidence.

## Reproduction

Run from the repository root with Python and openpyxl (tested with 3.1.5). The extractor verifies the published workbook’s SHA-256 digest. Use `--source PATH` for a downloaded copy. The results can be checked using the saved probabilities. To refit, use the pinned training dependencies. The trainer verifies the ALZ formulation digest and checks the installed ParticleGAN code against the latest PyPI wheel with `--check-pypi`. Both ALZ Unified v17 variants use 3,000 updates, seeds 22 and 251, and the same eightfold event enrichment followed by a correction to population odds. The development file for each fit contains only its training fold. [Training dependencies](../risk_readout/requirements.txt) · [ALZ formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/postoperative_strength"
python3 -B "$study/cohort.py"
python3 -B "$study/evaluate.py"
for fold in 0 1; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" \
        --data-dir "$study/fold$fold" --check-pypi || exit 1
    done
  done
done
```
