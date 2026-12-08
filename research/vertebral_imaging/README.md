# Which patients would limited spine imaging reach?

In 474 older women with no reported osteoporosis or prior hip, wrist or spine fracture, specialist readings documented moderate or severe vertebral deformities in 22. Age alone reached 12 of them in the first 118 imaging slots. ParticleGAN reached 10. Ten women with confirmed findings had femoral-neck density above the earlier cutoff and estimated fracture risks below both numerical thresholds. The imaging finding can prompt a fracture-prevention review even when these measurements give little reason to refer. The model has yet to earn a role in choosing who gets the appointment. [Frozen design](PROTOCOL.md) · [CDC imaging readings and quality control](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DXXVFA_H.htm) · [Clinical guidance](https://doi.org/10.1007/s00198-021-05900-y)

## Predicting the specialist readings

We reserved all 609 women from the earlier NHANES 2013–14 scan analysis. Of those, 474 had all predictors. A separate 511 women with resolved spine readings provided development data, including 21 with a grade 2 or 3 deformity. Models used age, measured femoral-neck density and recalled height at 25 minus measured current height. We trained separate ParticleGANs for the two outcome classes and froze each woman's scores before evaluating her images. Age, height loss, neck density, FRAX, logistic regression and the measured development profiles were also scored. FRAX used self-reported fracture history available before lateral imaging. [Development and scoring protocol](PROTOCOL.md) · [Frozen forecasts](priorities.csv) · [CDC FRAX definitions](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DXXFRX_H.htm)

| Priority for 118 appointments | Confirmed cases reached out of 22 |
| --- | ---: |
| Oldest first | 12 |
| Lowest femoral-neck density, highest hip FRAX, or measured-profile density model | 11 each |
| ParticleGAN | 10 |
| Greatest historical height loss, highest major FRAX, or logistic regression | 9 each |
| Random order, expected | 5.5 |

The model reached two fewer cases than age (paired 95% interval, six fewer to three more). It reached three of four severe cases. Of 474 readings, 53 were unresolved. A negative reading required all 13 levels to be readable. In the model's deferred group, 12 had confirmed findings and another 34 had unresolved readings. The prespecified requirement for three extra cases over every comparator was missed. These unweighted counts describe the participants assessed. [Yields and missing-result bounds](yield.csv) · [Paired comparisons](paired.csv)

![Confirmed vertebral findings reached as lateral imaging slots increase among 474 women](imaging_workload.png)

A wider budget looked promising after the primary test. Reaching 18 of 22 confirmed cases took 212 slots with ParticleGAN, 226 with measured profiles, 246 with hip FRAX and 326 with age. The paired interval for slots saved against measured profiles ran from 15 additional appointments to 20 saved. We then froze the unchanged model’s individual predictions for 582 older men from the same survey before checking their readings. Reaching 20 of their 25 confirmed cases took **293 slots with ParticleGAN, 288 with measured profiles and 291 with hip FRAX**. Seventy-five men's readings were unresolved. At 145 slots, both ParticleGAN and measured profiles reached 14 cases, including all four severe cases. The men's comparison failed its prespecified advantage criterion. [Women's workload](workload_uncertainty.csv) · [Transfer design](MEN.md) · [Men's frozen scores](men_priorities.csv) · [Men's results](men_yield.csv)

## What a spine finding adds

Among 351 women above the earlier neck cutoff (0.577 g/cm²) and below both pre-imaging US FRAX thresholds (3% hip and 20% major), 10 had confirmed findings, two severe. Forty-one readings were unresolved. In 87 imaging slots in that subgroup, ParticleGAN reached four confirmed findings and hip FRAX reached five. A secondary check found all ten above the total-hip density cutoff. Three also had a valid four-level lumbar result above the spine cutoff, one had low spine density and six lacked a valid four-level result. Five of those six had two or three evaluable lumbar levels for individual review. Trauma history and clinical adjudication matter, and fractured levels can affect density. Threshold results agreed under both tested reference sets. [Case audit](case_audit.csv) · [Other DXA sites](other_sites.csv) · [CDC lumbar definitions](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DXXSPN_H.htm) · [Hologic reference cutoffs, table 1](https://s3.amazonaws.com/ctr-gsk-7381/114165/aa15d39b-2b76-4d7a-a63c-4681-b58a-b32fe034d047/gsk-114165-protocol-redact-v1.pdf#page=26) · [Alternative population reference](https://academic.oup.com/jcem/article/106/7/e2613/6178347)

Of the 22 women with confirmed findings, one listed alendronate in the 30-day prescription inventory. None of the ten above the neck cutoff and below both FRAX thresholds listed a searched bone therapy. The survey can miss infrequent injections and previous courses. It does not establish adherence, contraindications or who should begin treatment. [Named-drug counts and groups](named_prescriptions.csv) · [CDC medication inventory](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/RXQ_RX_H.htm)

A clinician-confirmed vertebral fracture after age 50 can warrant secondary prevention regardless of density. In the randomized Fracture Intervention Trial, postmenopausal women with low bone density and an existing vertebral fracture experienced fewer clinical fractures over three years on alendronate (139/1,022, 13.6%) than placebo (183/1,005, 18.2%). Reported adverse experiences, including upper gastrointestinal events, had no significant between-group difference. In the subgroup with an existing vertebral fracture and femoral-neck T-scores from −1.6 to −2.5, the relative risk of a clinical vertebral fracture was 0.34 (95% CI 0.12–0.84). The survey measures existing deformities and cannot estimate fractures prevented by either imaging order. [BHOF guidance](https://doi.org/10.1007/s00198-021-05900-y) · [Randomized FIT results](https://pubmed.ncbi.nlm.nih.gov/8950879/) · [FIT subgroup](https://pubmed.ncbi.nlm.nih.gov/15757015/)

## Reproduce

Run from this directory using the project Python environment. The scripts verify source hashes and compare results with the archive. Eight fits use ParticleGAN 0.16.2 and the shared ALZ Unified v17 formulation. The settings produced identical weights at matched class and seed. Fresh draws exchanged three of the first 118 places. [Formulation](../replication_priorities/inputs/formulation.json) · [Fresh inference](fresh_inference.csv)

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache=/tmp/vertebral-imaging-v17
python -B fit_models.py "$cache" --jobs 4
python -B priorities.py "$cache"
python -B evaluate.py "$cache"
python -B capacity.py "$cache"
python -B replay.py "$cache"
python -B priorities.py "$cache" --men
python -B men.py "$cache"
python -B other_sites.py "$cache"
python -B medications.py "$cache"
```
