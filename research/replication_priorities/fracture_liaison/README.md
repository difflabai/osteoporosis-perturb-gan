# Does a fracture liaison case manager get more people onto treatment?

In the Canadian C-STOP trial, **86/180** people offered case management started bisphosphonate treatment within six months of an upper-extremity fragility fracture, compared with **51/181** offered patient and physician outreach. That is 19.6 additional starts per 100 people offered case management (unadjusted Newcombe 95% CI 9.6 to 29.1). Both groups received an intervention. Direct programme cost was CAD 66 versus CAD 18 per participant, or **CAD 245 per additional treatment start** at the study’s prices. Holding prices fixed, sampling uncertainty in the start-rate difference gives a range of CAD 165–500. This measures the cost of initiating treatment and excludes downstream health-care costs. [C-STOP randomized trial](https://pubmed.ncbi.nlm.nih.gov/30040140/) · [Trial contrasts](observed.csv) · [Cost per additional start](cost_per_start.csv)

## Could the earlier pilot forecast the larger trial?

The pilot involved 46 people still untreated a year after a wrist fracture. Six months after randomization, 9/21 receiving case management and 3/25 receiving outreach were on a bisphosphonate. C-STOP enrolled community-dwelling adults aged 50 or older after an upper-extremity fracture. We used the published pilot counts alone to estimate the subsequent C-STOP arm rates. The comparison was retrospective. [Pilot trial](https://pubmed.ncbi.nlm.nih.gov/20358359/) · [Pilot counts](development.csv) · [C-STOP counts](validation.csv)

| Forecast from the pilot | Case manager | Outreach | Difference | Brier error in C-STOP |
|---|---:|---:|---:|---:|
| Same pilot rate for everyone | 26.1% | 26.1% | 0.0 pp | 0.2496 |
| Pilot rate for each arm | 42.9% | 12.0% | 30.9 pp | 0.2402 |
| ParticleGAN primary, fraction of positive draws | 44.9% | 12.2% | 32.7 pp | 0.2391 |
| C-STOP observed | 47.8% | 28.2% | 19.6 pp | |

The larger trial’s outreach group started treatment more often than the pilot forecast. ParticleGAN’s primary estimate overstated the added benefit of case management by 13.1 percentage points, compared with 11.3 for the pilot arm rates. The primary model had slightly lower average squared probability error. Its small advantage on that metric did not improve the estimate a service would use to budget additional starts. C-STOP also counted a participant’s informed decision to decline indicated medication as appropriate care. Medication uptake alone misses that outcome. [All settings and readouts](scores.csv) · [C-STOP outcome definitions](https://pubmed.ncbi.nlm.nih.gov/30040140/)

## Did a service reduce subsequent fractures?

NoFRACT studied a wider service in a stepped-wedge rollout in seven Norwegian hospitals. After hip fracture, the service period was associated with a lower adjusted hazard of a second hip fracture in women (0.80, 95% CI 0.69 to 0.92) and men (0.74, 0.60 to 0.92). Mortality after hip fracture was uncertain in both groups (0.98, 0.92 to 1.05 for women and 0.99, 0.92 to 1.07 for men). Calendar time, hospital and participant differences matter in this design. Individual service uptake could not be linked to registry outcomes. These results support evaluating an organized post-fracture service on repeat fractures. They cannot convert the Canadian trial’s additional starts into a specified number of fractures prevented. [NoFRACT, methods and table 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11882684/)

## Reproduction

Use the [pinned environment](../risk_readout/requirements.txt). Training carries forward the shared ALZ Unified v17 formulation and the existing eightfold event-enriched sampling with odds correction. Two settings and two seeds each run separately for the two pilot arms. Evaluation uses all 361 target participants weighted equally. [Formulation](../inputs/formulation.json) · [Direct programme costs](service_costs.csv)

```sh
root=research/replication_priorities
data="$root/fracture_liaison"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/clinical_events/train_arms.py" enriched "$setting" "$seed" --data-dir "$data" --check-pypi || exit 1
  done
done
python3 -B "$data/evaluate.py"
```
