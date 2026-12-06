# Can resting pain identify who will hurt during rehabilitation after hip fracture?

At the final strength-training session, **10 of 32 people reporting no pain at rest** had moderate or worse pain while exercising. The follow-up laboratory strength test detected a different burden from the actual training session.

## Pain depended on the task

Kronborg and colleagues randomized 90 postoperative hip-fracture patients to inpatient physiotherapy with or without additional progressive knee-extension exercise. Pain was recorded using the same five verbal categories, from zero (none) to four (intolerable). The primary trial endpoint was strength, assessed at about postoperative day ten or discharge. [Randomized trial, methods and supplementary workbook](https://doi.org/10.1371/journal.pone.0179867)

| Assessment | Moderate or worse pain among people with no resting pain | Moderate or worse pain among people with resting pain |
| --- | ---: | ---: |
| Follow-up fractured-limb strength test, extra training | 2/32 | 2/9 |
| Same test, usual physiotherapy | 4/34 | 4/6 |
| Final actual exercise session, extra training | 10/32 | 9/11 |

The final-session row uses the 43 active participants with paired session ratings. The test and session rows can contain the same participants, and they involve different tasks and assessment times. During the clinical strength test, 4/41 assessed active participants and 8/40 controls reported moderate or worse pain. Nine of the 90 randomized patients lacked follow-up test ratings. The mean number of training sessions in the published trial was 5.5. The workbook flags pain as a limitation in 17 people and leaves the field blank in others, so the blanks cannot be counted as verified absence. Asking about pain during the intended activity gives information unavailable from a resting score. [Linked test ratings](linked.csv) · [Final-session ratings](sessions.csv) · [Arm counts](arms.csv)

The parent trial estimated an 8.1-percentage-point advantage in fractured-leg strength relative to the other leg with extra training (95% CI −2.3 to 18.4). Recovery of independent mobility by postoperative day seven was documented in 33/45 in each arm. Training-related pain calls for review of tolerability. The trial leaves open whether modifying a painful exercise improves recovery. [Primary trial](https://pubmed.ncbi.nlm.nih.gov/28662153/) · [Mobility and discharge](../activity_outcomes/README.md)

## Which treatment addressed both pain and walking?

Morrison and colleagues randomized 161 patients with hip fracture to a regional nerve-block program or conventional analgesia. On postoperative day three, mean pain while transferring was 4.7 versus 5.9 on a ten-point scale, and mean two-minute walking distance was 171 versus 100 feet. At six weeks the mean locomotion score was 10.3 versus 9.1. Reported opioid side effects occurred in 3% versus 12.4%. The study excluded people presenting with delirium and tested an analgesia program at hospital admission. It supports a perioperative pain-management decision in eligible patients. It does not test administering a block to people selected by our pain model. [Morrison randomized trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5173407/)

## Could the comparator model predict symptoms under active treatment?

The reference set contained 40 usual-physiotherapy patients. Of 44 active participants with measured baseline test pain, 40 had an outcome. Carrying baseline pain forward gave the smallest absolute error. The low scores at baseline and higher frequency of pain during actual sessions limit the use of this forecast for training decisions.

| Method | Mean absolute error | Root mean square error | Mean signed error |
| --- | ---: | ---: | ---: |
| ParticleGAN primary | 0.691 | 0.846 | 0.062 |
| ParticleGAN challenger | 0.691 | 0.846 | 0.062 |
| Baseline symptom carried forward | 0.475 | 0.935 | -0.425 |
| Comparator mean | 0.650 | 0.806 | 0.000 |
| Baseline plus mean comparator change | 0.655 | 0.834 | 0.025 |
| Ridge regression | 0.777 | 0.997 | 0.020 |
| Observed-data kernel | 0.675 | 0.844 | 0.025 |

Errors are in the symptom scale’s original units, with positive bias meaning predicted symptoms were worse than measured. Each fit learned from comparator participants with observed follow-up. All forecasts used baseline measurements only. Both settings trained for 3,000 updates with seeds 22 and 251 on ParticleGAN 0.16.2 using the ALZ Unified v17 implementation. The two settings yielded the same predictions here. The trial was public during the analysis. The frozen prediction digests document the order of computation. These forecasts do not estimate a person’s benefit from treatment. [Frozen forecasts](https://github.com/difflabai/osteoporosis-perturb-gan/commit/9aab12fb8742d69aae77679b755d48ce6cb97dfa) · [Model evaluation](scores.csv) · [Protocol](PROTOCOL.md)

## Reproduce

Run from the repository root. The preparation script validates the source file and keeps participant records in a local cache. The forecast script uses the comparator-only training table and active-arm baseline table. Set single-threaded BLAS for exact numerical replay.

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B research/symptom_assessment/prepare.py
python -B research/symptom_assessment/train.py freeze
python -B research/symptom_assessment/score.py
python -B research/symptom_assessment/clinical.py
python -B research/verify_formulation.py --check-pypi
```

For a fresh fit, run `train.py fit primary 22` using the same path and repeat for each setting and seed in a separate checkout. The training receipt records training-set hashes, learning-curve measurements, package version, update count and forecast digest.
