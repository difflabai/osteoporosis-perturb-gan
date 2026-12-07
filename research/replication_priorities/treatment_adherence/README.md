# Does fracture case management improve medication adherence?

After an upper-extremity fragility fracture, C-STOP case management increased the number of people who started an oral bisphosphonate. One year after fracture, 66 of 83 assessed starters in the case-management group and 38 of 48 in the outreach group took more than 80% of prescribed doses. The groups differed by just 0.4 percentage points (95% CI −13.1 to 15.6). Treatment initiation happened after randomization, so the two starter groups can differ even when outreach was randomized. [Randomized trial of treatment starts](../fracture_liaison/README.md) · [C-STOP adherence follow-up](https://pubmed.ncbi.nlm.nih.gov/30232538/)

| Time after fracture | Adherent among assessed starters, case management vs outreach | Documented adherers per 100 originally randomized, case management vs outreach |
|---|---:|---:|
| 12 months | 66/83 (79.5%) vs 38/48 (79.2%) | 36.7 vs 21.0 |
| 24 months | 43/81 (53.1%) vs 32/48 (66.7%) | 23.9 vs 17.7 |

The extra number with documented adherence per 100 offers was 15.7 at one year (95% CI 6.3 to 24.7) and 6.2 at two years (−2.2 to 14.5). These counts concern the initial oral drug at each follow-up. Whether individual patients used another treatment or took treatment continuously between assessments is unknown. [Denominators and intervals](comparisons.csv)

## Could C-STOP predict adherence with additional coaching?

The later C-STOP+ cohort enrolled 84 people, of whom 30 received a prescription and 22 started within three months. Of those 22, **17 met the study’s adherence threshold (77.3%, Wilson 95% CI 56.6% to 89.9%) and 21 were still taking the drug** at one year. The study used an approximately 80% dose threshold. Its methods include exactly 80% and its abstract describes more than 80%. This single-arm cohort gives an independent set of participants from the same clinical setting. It cannot estimate the added benefit of coaching. [C-STOP+ methods and figure 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10940104/)

The C-STOP case-manager frequency predicted 79.5% adherence among C-STOP+ starters. The ordinary primary ParticleGAN forecast was 80.4%. Its Brier error was 0.1766 versus 0.1761 for the direct frequency. Event-enriched sampling pushed the primary forecast to 100%. The small follow-up cohort provides little basis for choosing a model or targeting individuals. [Coaching outcomes](coaching.csv) · [All forecast scores](coaching_scores.csv)

A separate Sydney trial randomized 102 people **after** they started treatment. Specialist versus primary-care follow-up produced 24-month medication possession ratios of 0.78 versus 0.79 and persistence of 64% versus 61%. The adjusted compliance odds ratio was 1.06 (95% CI 0.46 to 2.47). Together these results support case management to get people started. The incremental benefit of ongoing specialist follow-up remains uncertain. [Randomized follow-up study](https://pubmed.ncbi.nlm.nih.gov/24445732/)

## Reproduction

From the repository root, run the following to verify the stored results and refit each trial arm with source counts alone. The training loop uses ParticleGAN 0.16.2 and the shared ALZ Unified v17 formulation, with 3,000 updates per fit. The evaluation outcomes were public during study design. [Configuration](../inputs/formulation.json) · [Training dependencies](../risk_readout/requirements.txt)

```sh
root=research/replication_priorities
data="$root/treatment_adherence"
python3 -B "$data/evaluate.py"
for sampling in ordinary enriched; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B "$root/clinical_events/train_arms.py" "$sampling" "$setting" "$seed" --data-dir "$data" --check-pypi || exit 1
    done
  done
done
```
