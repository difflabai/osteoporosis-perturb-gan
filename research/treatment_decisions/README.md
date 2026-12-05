# Fracture prevention and cardiovascular harms in osteoporosis

In ARCH, 4,093 postmenopausal women with osteoporosis and prior fracture were assigned to romosozumab or alendronate. During the first 12 months, the romosozumab group had approximately **15 fewer women with a clinical fracture and 9 more women with a major cardiovascular event per 1,000**. The fracture and cardiovascular comparisons use the randomized and treated populations respectively. The fracture model had only one romosozumab development study and did not generate a supported class prediction. The direct comparison supplies both outcomes. [ARCH trial](https://doi.org/10.1056/NEJMoa1708322) · [Month-12 fracture results](https://clinicaltrials.gov/study/NCT01631214?tab=results) · [Cardiovascular events and boxed warning](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=471baba2-7154-4488-9891-0db2f46791e7)

| First-year outcome | Romosozumab | Alendronate | Difference per 1,000 (95% CI) |
| --- | ---: | ---: | ---: |
| Women with a clinical fracture | 79/2,046 | 110/2,047 | −15.1 (−28.1 to −2.2) |
| Women with adjudicated cardiovascular death, nonfatal heart attack or nonfatal stroke | 41/2,040 | 22/2,014 | +9.2 (+1.5 to +17.1) |

Each interval describes a separate, unadjusted risk difference. The outcomes differ in severity and may occur in the same person. The US label advises against initiating romosozumab in people who had a heart attack or stroke within the previous year. Both groups were subsequently offered alendronate. First-year event rates address the initial drug choice. [Arm counts and analysis populations](arms.csv) · [Initiation studies and competing treatments](../patient_outcomes/README.md) · [US prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=471baba2-7154-4488-9891-0db2f46791e7)

For secondary prevention following hip fracture, HORIZON found that IV zoledronic acid reduced estimated 24-month clinical fracture risk from 13.9% to 8.6%. For reassessment after about five years of alendronate, FLEX found clinically recognized vertebral fractures in 2.4% continuing and 5.3% stopping. The studies address different populations and treatment histories. When assessment capacity was limited to 245 referrals in a cohort of 1,208 women, age alone identified 34 of 81 observed fractures, compared with 26 using ParticleGAN. Referral yield measures case finding. Prevention requires subsequent effective care. [Hip-fracture evidence and model transfer](../trial_replication/README.md) · [Withdrawal and transition studies](../treatment_withdrawal/README.md) · [Participant-level referral comparison](../participant_outcomes/README.md)

For new candidates, a 100 nM osteoclast-assay cutoff would have discarded zoledronic acid despite its randomized fracture benefit. The leading screened product was a Tc-99m diagnostic tracer. Human studies of therapeutic Tc-99 concern a different product. Retain a known fracture-preventing reference when qualifying a coupled resorption and formation assay. [Functional assay and baseline](../functional_transfer/README.md) · [Catalog identities and fracture comparison](../candidate_translation/README.md)

## Fracture prevention by baseline risk

A model trained on MORE predicted essentially no raloxifene benefit in a separate three-year trial. Untreated fracture risk differed substantially, especially among women with an existing vertebral fracture. [Subgroup forecasts and independent trial outcomes](../subgroup_transfer/README.md)

## How the comparisons can be checked

Each risk difference is the active-arm event proportion minus the comparator-arm proportion, scaled to 1,000 people. The intervals use Newcombe’s independent-arm score method. They are marginal, unadjusted estimates. The source trials also report covariate-adjusted or time-to-event results. One row counts people with the stated outcome during the trial horizon. [Inputs and primary sources](arms.csv) · [Calculated differences](effects.csv) · [Calculation](effects.py)

All six study attempts use ParticleGAN 0.16.2 and the ALZ Unified v17 formulation. From the repository root, the following commands install the pinned research dependencies and replay the models, simple baselines and clinical comparisons.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
python -B research/replay_treatment.py
```

The replay uses a temporary copy, regenerates the archived result tables and checks them byte for byte. On first use it downloads the public participant dataset and verifies its SHA-256. Set `PARTICIPANT_SOURCE_CACHE` to reuse a local copy. Checkpoints and model draws are technical replicates. [ALZ formulation](../patient_outcomes/formulation.json) · [Research report and next experiment](../../RESEARCH.md)
