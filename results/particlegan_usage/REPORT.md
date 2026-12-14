# Using ParticleGAN on high- and low-BMD monocyte profiles

**Use the shared, bounded ParticleGAN for BMD-conditioned profile generation.** It met the rule frozen before the new fits. At 40,000 updates the raw network reduced mean donor energy from 6.514 to 4.176 on 16 development donors and from 9.569 to 8.194 on 26 external donors. Out-of-range probe ranks fell from 17.6% to zero. The paired improvement over the original was 2.338 on development (95% interval 1.751 to 2.816) and 1.375 externally (1.141 to 1.601). Each interval resamples people within BMD strata and conditions on the fitted models and their draws. Both cohorts had been examined in the preceding study. [Decision](decision.json) · [Paired differences](paired_differences.csv)

## Results by readout

Lower energy indicates closer agreement with the observed 32-probe distribution. Every column uses the same 64 training people, two fitting seeds and evaluation donors. Eight new fits completed 40,000 updates each. The original split ParticleGAN, energy MLP and VAE are the archived 40,000-update networks.

| Generator | Development, final | External, final | Development, late mixture | External, late mixture | Development, calibrated mixture | External, calibrated mixture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ParticleGAN, separate and linear (original) | 6.514 | 9.569 | 4.901 | 8.184 | 4.132 | 8.177 |
| ParticleGAN, separate and bounded | 4.677 | 8.501 | 4.235 | 8.023 | 4.098 | 8.183 |
| ParticleGAN, shared and linear | 4.286 | 8.275 | 4.083 | 8.066 | 4.055 | 8.109 |
| **ParticleGAN, shared and bounded** | **4.176** | **8.194** | **4.066** | **8.161** | **4.036** | **8.101** |
| Energy-trained MLP | 4.090 | 8.303 | 4.085 | 8.261 | 4.082 | 8.135 |
| VAE | 4.177 | 8.412 | 4.188 | 8.413 | 4.037 | 8.123 |

![Development learning curves and external scores before and after readout calibration](comparison.png)

**Which change helped?** Bounding the original decoder alone improved the raw external score by 1.068 (95% interval 0.831 to 1.295). Moving from separate bounded fits to the shared bounded model improved it by a further 0.307 (0.259 to 0.356). In the shared setup alone, bounding the decoder reduced external energy by 0.081 (0.020 to 0.144). With the correct label, the external score improved by only 0.044 relative to the opposite label (−0.056 to 0.149). Distribution fit improved more convincingly than the evidence for BMD-specific expression. [Factor comparisons](paired_differences.csv) · [Label-swap checks](condition_effect.csv)

**How did it compare with the other networks?** At the final checkpoint, the energy MLP led on development and the shared bounded ParticleGAN led on the external cohort. After identical late mixing and calibration, ParticleGAN scored 0.046 lower than the MLP on development and 0.034 lower externally. It retained that ordering under eight additional sets of model draws. The VAE was essentially tied on development. ParticleGAN's calibrated external lead over the VAE in the primary draw reversed in five of eight additional draws. With late mixing alone, the separate bounded model had the lowest external score (8.023) and a higher development score than the shared model (4.235 versus 4.066). External rankings across readouts remain descriptive. [All readouts](summary.csv) · [Monte Carlo sensitivity with donors and networks fixed](sample_sensitivity.csv)

The two raw shared bounded fits scored 8.346 and 8.043 externally. Their calibrated mixtures scored 8.098 and 8.104. Calibration uses the BMD group to match training moments, so its group specificity includes information supplied by that postprocessing. The raw covariance error on external donors fell from 5.904 to 1.169 relative to the external within-stratum covariance norm. A relative error of this size leaves substantial uncertainty about joint expression. [Donor-level scores](energy_by_person.csv) · [Per-stratum diagnostics](diagnostics.csv)

## What the original experiment ran

Each of the four original fits performed 40,000 native EMPF critic-regularizer evaluations and 40,000 observed optimizer steps. Its generator transformed a learned table of 32 latent particles deterministically. Separate models represented high and low BMD. In 512 draws, each model produced exactly 32 distinct 32-probe profiles, and a linear output allowed ranks outside the measurement range. In the least stable fit, 33.98% of coordinates in the complete particle table fell outside [0,1]. At this input dimension, switching the penalty's domain from automatic detection to explicit continuous mode reproduced the first 16 updates exactly. [Archived-network audit](legacy_audit.csv) · [Verification code](../../scripts/verify_particlegan_usage.py)

Enumerating all 32 equally weighted particles gave development and external energy scores of 6.562 and 9.621, close to the earlier Monte Carlo estimates of 6.514 and 9.569. Projecting the original table into the legal range after training reduced its exact scores to 5.702 and 8.835. The original problem persisted after removing evaluation sampling noise.

## Changes tested

We crossed separate versus shared training with linear versus bounded outputs. The shared model has a table of 512 eight-dimensional particles. Its generator, critic and native penalty receive aligned high/low BMD labels. Every critic step sees 16 real profiles from each stratum. The bounded decoder maps its output through a sigmoid within the training normalization, so gradients see the rank constraint throughout training. The bounded and linear versions in each training setup start with identical trainable parameters and random streams. The shared versus separate comparison also changes particle capacity, batch size and how the regularizer uses labels. Its effects cannot be attributed to conditioning alone. [Registered design](../../protocols/particlegan_usage.md) · [Training implementation](../../scripts/particlegan_host.py)

The reference was the Alzheimer's project's native EMPF microglia configuration and conditional update, pinned to revision `274c88b`. That application models gene counts in bags of cells per donor. Each osteoporosis donor contributes one bulk-array profile, so the observation model here produces continuous ranks. Donor-bag count sampling and stage mixing were omitted to preserve the bulk measurement and high/low conditional endpoint. The EMPF release was 0.10.0 for every ParticleGAN arm. The native non-saturating loss is stateless. The critic, both optimizers, particle prior and prior regularizer share the EMPF record. [ALZ configuration](https://github.com/difflabai/alz-perturb-gan/blob/274c88b46cb6fe022ff7517eb17e942191f8a412/configs/microglia_default.json) · [ALZ native EMPF adapter](https://github.com/difflabai/alz-perturb-gan/blob/274c88b46cb6fe022ff7517eb17e942191f8a412/analysis/empf_comparison_20261117/adapter.py)

The final readout uses 512 draws from the network at update 40,000. The late mixture uses 171, 171 and 170 draws from updates 20,000, 30,000 and 40,000, respectively. Calibration matches per-probe mean and sample SD to the 32 training people in the same BMD stratum, then clips to the physical range. It uses 3,072 separate model draws. All six generators follow the same readout procedure. Energy scores use standardized probe coordinates, average the two fit seeds per person and give each person equal weight. Rank violations use a tolerance of one millionth of a percentile-rank unit on the [0,1] scale to allow for float32 conversion. [Readout implementation](../../scripts/particlegan_readout.py) · [Training-only calibration coefficients](calibration.json)

## Interpretation and reproduction

The correction applies to synthetic monocyte profile generation. This benchmark measures expression in people selected for high or low BMD. The CellGemma drug screen used observed osteoclast profiles. A drug nomination still requires independent drug-response evidence. [Project decisions](../../STATUS.md)

The [reproduction commands](../../STUDY_GUIDE.md#particlegan-for-bounded-monocyte-expression-ranks) replay scoring, sample either BMD group and verify exact continuation from update 300 through update 1,000. All final generator, critic and particle parameters were checked for learning relative to initialization. Each shared run produced 512 distinct outputs per condition when enumerating the table, and 319 distinct profiles per condition in the fixed random draw of 512. [Particle support](particle_support.csv) · [Development checkpoint results](development_curves.csv)
