# Does fracture location change the chance of early pain relief after vertebroplasty?

VAPOUR randomized 120 patients with recent osteoporotic vertebral fractures and severe back pain (at least 7/10) to vertebroplasty or a sham procedure. At day 14, **24/55 versus 12/57** assessed patients reported pain below 4/10. The publication estimated 23 additional responders per 100 treated (95% CI 6 to 39). The trial recorded two serious procedure-related events in the vertebroplasty group, respiratory arrest after sedation and an arm fracture during transfer. Two control participants experienced serious fracture-related events. [VAPOUR randomized trial, table 2 and figure 3](https://doi.org/10.1016/S0140-6736(16)31341-1)

| Fracture location | Vertebroplasty | Sham | Additional responders per 100 assessed |
|---|---:|---:|---:|
| T11–L2 only | 20/33 | 4/31 | +47.7 |
| Outside T11–L2 only | 3/20 | 7/23 | −15.4 |
| Fractures in both regions | 1/2 | 1/3 | +16.7 |

The first two rows reproduce the prespecified location comparison. The five mixed-region participants were excluded from that comparison. Their counts follow by subtraction from the overall trial. The difference between the first two treatment effects was **63.1 percentage points** (approximate unadjusted 95% interval 28.4 to 91.2). The trial’s interaction test gave P=0.0012. Precision is limited, especially outside T11–L2. The separate test for fracture duration of three weeks or less versus longer gave P=0.12. A positive result within the early subgroup alone does not establish a timing rule. [Reconstructed counts](observed.csv) · [Interaction estimate](interaction.csv) · [Timing subgroup follow-up](https://pubmed.ncbi.nlm.nih.gov/32170438/)

## What happens when the model crosses spinal regions?

Each forecast used one region’s randomized counts and was scored on the people in the other region. The table gives vertebroplasty minus sham in percentage points. The primary ParticleGAN estimate averages positive draws across two seeds with ordinary sampling. A common-risk model forecasts no treatment difference.

| Development group or endpoint | Evaluation difference | Source rates | Common-risk baseline | ParticleGAN |
|---|---:|---:|---:|---:|
| T11–L2 → other levels | -15.4 | +47.7 | +0.0 | +47.7 |
| Other levels → T11–L2 | +47.7 | -15.4 | +0.0 | -16.0 |

Both source-specific forecasts carried the sign of the source region into a region where the observed difference ran in the opposite direction. A no-difference forecast had smaller treatment-difference error in each direction. Assuming the two observed subgroup effects hold, changing the proportion at T11–L2 from 25% to 75% changes the projected overall difference from +0.3 to +31.9 points. This illustrates how case mix affects projections within the trial. It cannot validate a rule for offering a procedure. [All settings trained on T11–L2](thoracolumbar/scores.csv) · [All settings trained on other levels](other_levels/scores.csv) · [Case-mix scenarios](case_mix.csv)

An independent sham-controlled trial, VERTOS IV, found a one-month mean pain-score advantage of 0.41 on a 0–10 scale (95% CI −0.33 to 1.15). Its corrected response endpoint was a reduction of three points from baseline. It did not supply a matched test of VAPOUR’s location-specific 14-day endpoint. Across two earlier sham trials, a participant-level analysis also found an uncertain one-month pain difference among 57 people with recent pain (0.1 points, 95% CI −1.4 to 1.6) and 99 with severe pain (0.3, −0.8 to 1.5). An independent test of the location finding would need to record level before treatment and assess early pain, function and procedural harms. [Participant-level analysis](https://www.bmj.com/content/343/bmj.d3952) · [VERTOS IV](https://pmc.ncbi.nlm.nih.gov/articles/PMC5941218/) · [Endpoint correction](https://doi.org/10.1136/bmj.k2937)

## Reproduction

From the repository root, verify the clinical calculations and stored forecasts offline. To repeat the training loop, install the pinned dependencies. Both source arms use ParticleGAN 0.16.2, ALZ Unified v17, 3,000 updates, two seeds and ordinary or eightfold event-enriched sampling. The target outcomes were public during design and excluded from the fits. [Shared formulation](../inputs/formulation.json) · [Dependencies](../risk_readout/requirements.txt)

```sh
root=research/replication_priorities
data="$root/vertebral_pain"
python3 -B "$data/region.py"
for cohort in thoracolumbar other_levels; do
  python3 -B "$root/clinical_events/evaluate.py" --data-dir "$data/$cohort" || exit 1
  for sampling in ordinary enriched; do
    for setting in primary challenger; do
      for seed in 22 251; do
        python3 -B "$root/clinical_events/train_arms.py" "$sampling" "$setting" "$seed" --data-dir "$data/$cohort" --check-pypi || exit 1
      done
    done
  done
done
```
