# Can baseline walking ability guide treadmill rehabilitation after hip fracture?

**None of the learned rules showed a reliable improvement over both uniform treatment choices in both halves of the trial.** Forty-six participants were randomized to conventional treadmill rehabilitation or usual physical therapy after a fall-related hip fracture. Conventional treadmill practice replaced 15 of 30 scheduled inpatient therapy sessions. Both arms received rehabilitation. The original trial also had a separate adaptability treadmill arm. [Randomized trial](https://doi.org/10.1186/s12877-016-0388-x) · [Public participant records](https://doi.org/10.6084/m9.figshare.c.3653957_D2.v1)

The primary outcome was independent walking on level ground after six weeks (Functional Ambulation Category ≥4). Across the trial, 17/23 assigned conventional treadmill rehabilitation and 14/23 assigned usual physical therapy had a documented response. Follow-up for this endpoint was missing for 6 and 2 participants, respectively. A missing outcome contributes zero to documented response. [Randomized counts and missingness](evaluation_counts.csv)

## What happened when the model chose treatment

We learned how to choose between the two arms using half of the randomized participants, then estimated outcomes for that rule in the other half. We repeated the analysis in the opposite direction. In test A, the development median for baseline Functional Ambulation Category was 2. In test B it was 2. Each rule used the same baseline split to select an action for everyone at or below the cut and an action for everyone above it. In the table, “all” means offer the active intervention to both groups and “none” means offer the comparator to both groups.

| Rule | Active offer in test A | Documented response in A (n=22) | Active offer in test B | Documented response in B (n=24) |
| --- | --- | ---: | --- | ---: |
| Uniform comparator | none | 48.1% | none | 66.7% |
| Uniform intervention | all | 70.2% | all | 73.8% |
| Training response rates by group | lower only | 83.8% | lower only | 77.2% |
| Unified v17 primary | none | 48.1% | lower only | 77.2% |
| Unified v17 challenger | none | 48.1% | lower only | 77.2% |

Response estimates use the randomized outcome of the selected arm in each baseline group, weighted by that group’s share of the test population. A participant contributes an observed outcome for their assigned arm only. Each half serves once as a test population. These are internal estimates from one trial. [Frozen action probabilities](frozen_rules.csv) · [All rules, treatment shares and comparisons](policy_values.csv)

| Primary model gain in documented responders per 100 | Test A (simultaneous 95% limits) | Test B (simultaneous 95% limits) |
| --- | ---: | ---: |
| Compared with uniform intervention | −22.2 (−91.9 to +65.9) | +3.5 (−20.1 to +20.8) |
| Compared with uniform comparator | +0.0 (+0.0 to +0.0) | +10.6 (−50.3 to +62.6) |

Identical choices have exactly zero difference. The smallest baseline-by-arm test cell contained 2 participants. The limits allow for sampling uncertainty in all eight arm-by-baseline cells across the two tests. The downloadable contrasts also allow all possible response outcomes for missing follow-up. [Counts](evaluation_counts.csv) · [Confidence limits and missing-outcome ranges](policy_values.csv)

Requiring a predicted advantage greater than five percentage points gave primary-model active offers of 0.0% in A and 79.2% in B. Across all four possible action patterns, choosing the best one after seeing outcomes would add 13.6 and 3.5 documented responders per 100 over the better uniform policy in A and B. Those retrospective maxima describe these samples. [Rule comparison and decision criterion](decision.json)

Both development halves picked the same baseline FAC split at 2. Among participants at or below 2, 15/19 assigned conventional treadmill and 8/16 assigned usual therapy had documented independent walking at six weeks. Among those above 2, the counts were 2/4 and 6/7. Both treadmill participants with an observed follow-up in the upper group walked independently. The other two lacked follow-up. Allowing their outcomes to vary puts the treadmill-minus-usual difference in this upper group between −35.7 and +14.3 points. Differential follow-up can therefore reverse which intervention appears preferable for these participants. [Arm counts by baseline and randomized half](evaluation_counts.csv)

## Additional patient outcome

The additional outcome was independent walking four weeks after rehabilitation ended. Positive differences favor the first option. The primary model’s estimated gain over uniform intervention was −13.9 percentage points in test A and +0.0 in test B among available observations standardized to each test population. Comparing uniform intervention with uniform comparator on the same outcome gave +13.9 and +22.6 percentage points.

12 of 46 participants lacked this additional outcome. Allowing every missing outcome to range over its permitted scale puts the primary-model differences from uniform intervention at −43.9 to +27.5 percentage points in A and +0.0 to +10.4 in B. These ranges quantify missingness in the sample. [Additional outcome counts](secondary_counts.csv) · [All additional outcome comparisons](secondary_values.csv)

## What an independent trial could establish

The published inpatient trial stopped early and reported no serious training-related adverse events. Its ten-week assessment distinguishes immediate recovery from retained independence. Walking independently on level ground also leaves open whether a person can walk far enough in the community. In the separate 210-person CAP trial, 22/96 assessed training participants and 18/101 assessed active controls could walk at least 300 m in six minutes after 16 weeks. Six training participants and four controls had a reported fall. In EVA-Hip, a later home-based balance and gait program improved gait speed by 0.07 m/s at twelve months (95% CI 0.02 to 0.12). These trials support evaluating durability, distance and falls alongside the inpatient treadmill decision. [Inpatient trial](https://doi.org/10.1186/s12877-016-0388-x) · [CAP trial](https://pubmed.ncbi.nlm.nih.gov/31503309/) · [EVA-Hip](https://pubmed.ncbi.nlm.nih.gov/31738792/)

For a new, equally randomized trial of the two fixed interventions, a comparator documented-response rate of 60.9% and a hypothetical 10-point absolute gain require 380 participants per arm for at least 80% power on our grid. A 15-point gain requires 170 per arm. These are illustrative scenarios for the overall treatment effect using a two-sided 5% Fisher exact test. They assume the stated rates, including follow-up losses. Testing the incremental value of offering treatment by baseline score would require a separate design and an independent population. [Planning assumptions and exact power](decision.json)

## Reproduction

In a Python 3.11 environment, run the following commands from the repository root. The published fits used CPU execution with PyTorch 2.14.1+cu130.

```bash
python -m pip install -r research/functional_response/requirements.txt
python -B research/replay_treatment.py
```

The integrated replay reconstructs development counts from the checksummed public records, verifies the eight saved fits, and regenerates every treatment choice and comparison. To retrain one fit, run `python -B research/treatment_policy/learn.py fit 0 primary 22`. The two halves, primary and challenger settings, and seeds 22 and 251 all use ParticleGAN 0.16.2 with the shared ALZ Unified v17 formulation and 3,000 updates. [Protocol](PROTOCOL.md) · [Shared formulation](../patient_outcomes/formulation.json) · [Saved models](fits/)
