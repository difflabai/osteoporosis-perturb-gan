# Does concern about healing justify delaying zoledronic acid after hip-fracture repair?

The HORIZON Recurrent Fracture Trial randomized 2,127 people after hip-fracture repair to annual 5 mg zoledronic acid or placebo, beginning within 90 days. The estimated 24-month risk of another clinical fracture was 8.6% versus 13.9%. Delayed union of the repaired hip affected 34/1,065 and 29/1,062 participants. Suspected cases were referred for blinded adjudication. Timing within the 90-day window was observational, and the small subgroup treated within two weeks leaves uncertainty about the protection against new fractures from immediate dosing. [Parent randomized trial](https://doi.org/10.1056/NEJMoa074941) · [Healing adjudication](https://pubmed.ncbi.nlm.nih.gov/21153021/) · [Timing analysis](https://pubmed.ncbi.nlm.nih.gov/19257818/)

A separate trial randomized 136 people with intertrochanteric fragility fractures to **4 mg on postoperative day three or before discharge** versus infusion after healing. Delayed union affected 4/68 versus 2/68, a difference of **2.94 more per 100** (95% CI 5.06 fewer to 11.50 more). Mean time to union was 12.2 versus 13.0 weeks. Radiographs and Harris Hip Scores were assessed at one, three and six months. The external trial specifies a radiographic union score of at least 18 for complete union. The delayed-union table lacks a directly comparable symptom-triggered adjudication rule. A separate intertrochanteric study reported mean times to union of 13.7 weeks with infusion within one week, 13.7 weeks at six weeks and 14.2 weeks in controls. [Early versus deferred trial, methods and tables 3–4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9937685/) · [Additional timing study](https://pubmed.ncbi.nlm.nih.gov/34178598/)

**Functional recovery remains uncertain.** In the day-three trial, table 4 lists six-month Harris Hip Scores of 81.8 versus 80.3 and a P value of 0.004, while the results text says the six-month comparison was nonsignificant. Table 3 records one versus two nonunions, while the discussion describes one per group requiring revision. These may involve different outcomes or analyses. Retain the tabulated values and the reporting discrepancy. The larger trial supports secondary fracture prevention during recovery. The smaller timing trial offers limited reassurance about average time to union and has too few delayed unions to establish the safety or functional superiority of a particular postoperative day. [Early versus deferred trial](https://doi.org/10.7759/cureus.33948)

## External risk prediction

| Method | Source-only active risk | Active risk using the external comparator | Forecast error per 100 (95% interval) |
|---|---:|---:|---:|
| Equal risk in both arms | — | 2.94% | -2.94 (-15.47 to +10.10) |
| Source trial counts | 3.19% | 3.44% | -2.45 (-15.43 to +11.84) |
| ParticleGAN primary | 3.03% | 3.23% | -2.65 (-15.45 to +11.11) |

At the observed 2.94% delayed-union risk with deferred treatment, the model forecast 3.23% with early treatment. Using the HORIZON arm counts gave 3.44%. The observed 5.88% is based on four people. The interval around the randomized treatment difference admits both fewer delays and a clinically important excess. A model trained on the broad postoperative window contributes little to the choice of infusion day.

The first forecast uses only the development trial. The second transports its odds ratio to the observed comparator risk in the external trial. The latter risk would have to be supplied independently for a new population. Error is forecast minus observed active-arm risk. Its conservative interval propagates 97.5% exact binomial intervals for the two external arm risks while holding the source prediction fixed. A separate calculation propagates source-arm sampling uncertainty while holding the supplied comparator risk fixed. These intervals quantify sampling error under their stated assumptions. Differences in clinical setting and ascertainment can add further error. [Source-effect uncertainty](source_effect.csv) · [Sensitivity to the source estimate](source_uncertainty.csv) · [Source-only scores](direct.csv) · [All anchored forecasts and scores](anchored.csv)

## Reproduction

The comparison was specified before fitting and used published evaluation trials. Both transport settings use ParticleGAN 0.16.2 with the original ALZ Unified v17 formulation. Each arm has an independent fit on source counts with eightfold sampling of events. The readout undoes the sampling odds before averaging across seeds. The first command checks the saved results offline. With the pinned training dependencies installed, the loop reproduces each member and verifies that the installed package matches the current PyPI release. [Protocol](PROTOCOL.md) · [Source counts](development.csv) · [Evaluation counts](observations.csv) · [ALZ settings](../inputs/formulation.json) · [Requirements](../risk_readout/requirements.txt)

```sh
root=research/replication_priorities
python3 -B "$root/regimen_decisions/evaluate.py"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/clinical_events/train_arms.py" enriched "$setting" "$seed" --data-dir "$root/regimen_decisions" --check-pypi || exit 1
  done
done
```
