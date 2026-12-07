# Can baseline mobility select who benefits from extra rehabilitation after hip fracture?

In an acute hip-fracture ward, **38/45** people assigned physiotherapy plus knee-extension strengthening and **37/45** assigned physiotherapy alone were independent on the recorded follow-up Cumulated Ambulation Score (CAS 6). That difference of 2.2 percentage points is too imprecise to establish who benefits from extra strengthening. The additional programme averaged five strength sessions. Its primary strength outcome and pain assessments address different benefits and burdens. [Acute randomized trial](https://doi.org/10.1371/journal.pone.0179867) · [Strength and mobility results](../postoperative_strength/README.md)

We tested whether an earlier trial could identify a subgroup worth offering the add-on. The source compared 23 people assigned conventional treadmill rehabilitation with 23 assigned usual physical therapy. Its endpoint was walking independently on level ground at week ten. The target assessed bed mobility, chair transfer and walking during the acute admission. The primary ParticleGAN predicted a 4.7-point advantage in the lower-mobility group and a disadvantage in the higher group. At a ten-point requirement it recommended **standard physiotherapy for all 90**, whereas source frequencies would offer strengthening to 79. That difference in policies produced an estimated +2.1 net successes per 100 for ParticleGAN versus source rates (95% interval −15.7 to +20.5). The trials differed in recovery stage, interventions and mobility scales. Ties meant 79 of 90 were at or below the target median of 3. [Source trial](https://doi.org/10.1186/s12877-016-0388-x) · [Clinical groups](group_effects.csv) · [Frozen probabilities](forecasts.csv)

## What happened when the frozen rules selected treatment?

| Offer rule | Offers | Added documented successes per 100 | Net difference per 100 (95% interval) |
| --- | ---: | ---: | ---: |
| standard for all | 0/90 | +0.0 | +0.0 (+0.0 to +0.0) |
| add-on for all | 90/90 | +2.2 | -7.8 (-23.5 to +7.9) |
| lower group only | 79/90 | +6.7 | -2.1 (-20.5 to +15.7) |
| source group rates | 79/90 | +6.7 | -2.1 (-20.5 to +15.7) |
| ParticleGAN primary | 0/90 | +0.0 | +0.0 (+0.0 to +0.0) |
| ParticleGAN challenger | 0/90 | +0.0 | +0.0 (+0.0 to +0.0) |

The table compares each proposed offer with standard rehabilitation for everyone. We subtract one success equivalent per ten offers as an illustrative burden. The estimate uses the original randomization and includes all target participants. We counted missing functional assessments as lacking documented success and also varied their possible clinical outcomes. The sensitivity table includes thresholds of 0, 5, 10 and 20 extra successes per 100 offers, uncertainty from sampling, and a separate check allowing missing outcomes and baseline groups to vary. Stratum-standardized estimates assess sensitivity to severity imbalance in the observed-marker population. The trials randomized programmes directly. Policy performance is an estimate from that randomization. [Original analysis plan](https://github.com/difflabai/osteoporosis-perturb-gan/blob/220bda290fae0dff1918bde1b65c5bf72e806118/research/replication_priorities/rehabilitation_offers/PROTOCOL.md) · [Frozen source predictions](https://github.com/difflabai/osteoporosis-perturb-gan/blob/03c6c80b814e9735d4a20b439ab199379d083581/research/replication_priorities/rehabilitation_offers/forecasts.csv) · [Policy values](policy_values.csv) · [Sparse-cell interval method](PROTOCOL.md)

## Did people with poorer baseline function actually benefit more?

In an exploratory interaction check, the add-on changed documented success by +1.3 percentage points in the lower group and +14.3 in the higher group. The lower-minus-higher difference was **−12.9 points** (approximate 95% interval −53.6 to +40.3). The corresponding source-trial interaction was +79.9 points. The 11 target patients above the local cutoff included four assigned strengthening. In the source trial, allowing every possible outcome for missing assessments moved the interaction between −7.6 and +101.0 points. Both directions of effect modification remain plausible in the external trial. These intervals combine independent severity-group risk-difference intervals and condition on the measured baseline classification. [Interaction and missing-outcome checks](interaction.csv) · [Interval method](https://www.sciencedirect.com/science/article/pii/S0167947308004623)

## What practical service did a separate randomized trial support?

The Trondheim trial tested a service with a measured mobility benefit. It randomized 397 adults aged at least 70 who lived at home and could walk 10 m before fracture. An interdisciplinary geriatric ward provided assessment, early mobilization and discharge planning around the same surgical treatment. At four months the Short Physical Performance Battery averaged 5.12 versus 4.38 under orthopaedic ward care, an adjusted **0.74-point advantage** (95% CI 0.18–1.30). At 12 months the Barthel daily-activity advantage was 1.13 points (0.31–1.96). Generalization to people living permanently in nursing homes requires separate evidence. [Randomized trial](https://pubmed.ncbi.nlm.nih.gov/25662415/) · [Clinical and resource-use tables](https://doi.org/10.1016/S0140-6736(14)62409-0)

The index stay cost **€2,331 more per person** (95% CI €1,483–€3,178), while total one-year cost averaged **€5,154 less** (difference CI −€13,311 to +€3,007, 2010 euros). By subtraction, subsequent care accounted for €7,485 in estimated offsets. A local programme with the same admission premium would need to realize **31%** of those offsets to break even on cost alone. At the trial's €62,500 per QALY and the rounded 0.07 QALY gain (0.01–0.13), the estimated net monetary benefit is €9,529 per person. The authors' joint bootstrap put the probability of cost-effectiveness at 99% at that threshold. A local budget still needs its own ward and downstream care costs. [Trial tables 3 and 5 and figure 3](https://doi.org/10.1016/S0140-6736(14)62409-0) · [Offset calculation](downstream_costs.csv)

The budget calculation uses the reported incremental QALYs multiplied by a stated value, less the incremental service costs. It uses the study currency and horizon. The monetary estimates apply to the service that measured costs. The ten-point offer threshold in the functional-outcome analysis is hypothetical. [Published costing inputs](service_inputs.csv) · [Cost scenarios](service_budget.csv)

## Reproduction

Use the shared ParticleGAN environment plus pandas, openpyxl and SciPy. The source command fetches the original file if the supplied path is absent. The target reader can download its workbook or accept a local file with `--source`. Both check file digests. Output comparisons run without replacing committed results. [Training environment](../risk_readout/README.md) · [ALZ formulation](../inputs/formulation.json)

```sh
root=research/replication_priorities
study="$root/rehabilitation_offers"
python3 -B "$study/development.py" "/tmp/hip.xlsx"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" --data-dir "$study" --check-pypi || exit 1
  done
done
python3 -B "$study/forecast.py"
python3 -B "$study/target.py"
python3 -B "$study/evaluate.py"
python3 -B "$study/interaction.py"
python3 -B "$study/budget.py"
```
