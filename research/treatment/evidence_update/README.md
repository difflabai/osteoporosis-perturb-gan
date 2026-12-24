# Can low-cost medicines prevent another fracture?

**About four to five fewer people per 100 had a new clinical fracture** in two high-risk groups. One trial tested oral alendronate after a spine fracture. The other tested infused zoledronic acid after hip fracture repair. Each compared treatment with placebo.

![Alendronate reduced clinical fracture risk by 4.61 percentage points over three years in FIT. The reduction with zoledronic acid was 4.45 points over a median 1.9 years in HORIZON.](../../../docs/clinical-fractures.svg)

The groups and follow-up periods differed. The results cannot tell us which drug works better. Our review found no new indication.

## How we counted fractures

We looked for randomized trials that recorded a new fracture when someone sought medical care. We counted each person once and compared each medicine with the placebo group in its own trial.

* **After a spine fracture**, 139 of 1,022 women taking alendronate and 183 of 1,005 taking placebo had a new fracture in three years. That is 13.60% versus 18.21%, a difference of **4.61 fewer women per 100**.
* **After hip surgery**, 92 of 1,065 people on zoledronic acid and 139 of 1,062 on placebo had a new fracture. That is 8.64% versus 13.09%, a difference of **4.45 fewer people per 100**. Follow-up varied, with a median of 1.9 years.

These are two separate comparisons. The small difference between 4.61 and 4.45 cannot tell us which treatment would work better for the same person. [See the counts and calculation](#check-the-evidence)

## Which fractures counted?

The [earlier study](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/current_v17/MATCHED_EVIDENCE.md) focused on new spine fractures seen on scans. A change on a scheduled X-ray may cause no symptoms. This follow-up counted **people with a clinically recognized fracture**. Each person counted once even if they had more than one. Preserving mobility and everyday independence would require direct measurement.

## Oral alendronate after a spine fracture

The [Fracture Intervention Trial](https://pubmed.ncbi.nlm.nih.gov/8950879/) enrolled postmenopausal women with low bone mass and a vertebral fracture at entry. Over three years, the difference was **4.61 fewer women per 100**, with a 95% interval of 1.42 to 7.79 fewer. Clinical fractures were the main secondary outcome.

These counts come from daily treatment. The [US product label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4323d3aa-cbb0-41e2-aba7-7a94a0516993) compares once-weekly and daily dosing using bone density. A direct fracture comparison of those two schedules would answer a separate question.

## Zoledronic acid after hip repair

The [HORIZON Recurrent Fracture Trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC2324066/) enrolled women and men after repair of a low-trauma hip fracture. Both groups received calcium and vitamin D. Participants received their first study infusion within 90 days of surgery. The primary outcome was a new clinical fracture.

The difference over the observed follow-up was **4.45 fewer people per 100**, with a 95% interval of 1.81 to 7.11 fewer.

The report also gives estimated risks at two years of 8.6% vs 13.9%. That calculation accounts for follow-up time. Our chart divides observed counts by the numbers assigned to each group, giving 8.64% vs 13.09%. The estimate for another hip fracture alone remains uncertain, with 23 vs 33 cases.

## What could change the choice?

For people eligible for both approaches, the important comparison is whether they can start and complete treatment safely. Food and calcium can reduce absorption of oral alendronate. Swallowing and esophageal problems can limit its use. Infusions require access to a clinic and can cause fever or muscle pain. Both routes require attention to kidney function. [Clinical limitations and safety checks](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/BONE.md).

The [December US pharmacy data](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/ACCESS.md) put the ingredient acquisition cost at about $0.12 for a 10 mg alendronate tablet and $40.33 for a 100 mL bottle of zoledronic acid at the studied concentration. These are different units and time periods. They exclude patient charges, clinic time and travel. Lower acquisition cost alone cannot predict how many people will complete treatment.

**Next, compare people eligible for either treatment over the same period.** Count who can start, complete treatment safely, stay mobile and avoid another fracture. A treatment would move ahead if more people could complete it with fewer fractures and tolerable harms. A lower price alone would leave the choice open.

The new [JEPA and ParticleGAN experiment](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/seaad_jepa/BENCHMARK.md) used Alzheimer’s brain data only. The fracture findings here come from patients in randomized trials.

## Check the evidence

The [local counts](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/evidence_update/events.csv) are the two clinical fracture rows from our [dated extraction](https://github.com/difflabai/alz-perturb-gan/blob/4c6c5d73841fa60042008abd2c7ca0ca95435f61/research/treatment/available_medicines/tables/supplement.csv). The [calculation](https://github.com/difflabai/osteoporosis-perturb-gan/blob/main/research/treatment/evidence_update/chart.py) subtracts placebo risk from treatment risk and reproduces unadjusted 95% Newcombe intervals. The trials remain separate.

[Osteoporosis review](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/BONE.md) · [Vitamin K and other lower-cost leads](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/extension/FRACTURES.md) · [Adverse events](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/available_medicines/extension/tolerability/README.md) · [Three-disease research summary](https://github.com/difflabai/alz-perturb-gan/blob/main/research/treatment/seaad_jepa/HANDOFF.md)
