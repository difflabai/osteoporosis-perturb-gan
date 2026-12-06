# How much does zoledronic acid reduce vertebral fractures in men?

In men with osteoporosis, 9 of 553 assigned zoledronic acid and 28 of 574 assigned placebo had a new radiographic vertebral fracture over two years. That is 3.3 fewer men per 100 (95% CI 1.2–5.5). For clinically apparent fractures the estimated reduction was 0.8 per 100 (95% CI −0.6 to 2.3).

Postmenopausal women in HORIZON-PFT had a two-year radiographic vertebral fracture risk of 2.2% on zoledronic acid and 7.7% on placebo. In men with primary or hypogonadism-associated osteoporosis, the corresponding risks were 1.6% and 4.9% after two annual 5 mg infusions or placebo, with calcium and vitamin D in both arms. Directly subtracting the women's 5.5 percentage point benefit from the men's placebo rate produces an impossible negative risk. Applying the women's risk ratio to the observed male placebo rate gives a treated risk of 1.4%, close to the observed 1.6%. That calculation uses the later placebo outcome and serves as an explanation of the absolute risk change. The men's trial estimates the clinical effect directly. [HORIZON-PFT, Table 5](https://www.dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=5a9b3737-9ce6-4a89-b76e-6aab79eba9cf&type=display) · [Randomized trial in men](https://doi.org/10.1056/NEJMoa1204061) · [Absolute and relative calculations](transport.csv)

The fracture analysis included men with an evaluable follow-up radiograph. There were 588 and 611 men randomized. Of the 553 and 574 with evaluable images, 30 and 40 had images at month 12 only. Clinically apparent fractures occurred in 6 versus 11 participants. Myocardial infarctions occurred in 9 versus 2, a safety imbalance based on few events. The clearest benefit for men in this trial is fewer radiographic vertebral fractures. Estimates for symptomatic fractures remain imprecise. [Trial report](https://doi.org/10.1056/NEJMoa1204061) · [Table S6](https://www.natap.org/2012/HIV/nejmoa1204061_appendix.pdf#page=13)

Across the other trials, D-Health's fall-rate ratio was 1.13 (95% CI 0.89–1.43), providing little support for high-dose vitamin D to prevent falls. Lighter sedation during hip-fracture repair had an uncertain effect on delirium in STRIDE. HIP ATTACK found about three fewer delirium cases per 100 with accelerated surgery, while its primary mortality and major-complication outcomes remained uncertain. [D-Health](https://doi.org/10.1002/jcsm.12759) · [STRIDE](https://jamanetwork.com/journals/jamasurgery/fullarticle/2695519) · [HIP ATTACK](https://doi.org/10.1016/S0140-6736(20)30058-1)

## Transfer to four independent clinical comparisons

| Treatment | Independent trial and outcome | Unit of benefit | Earlier result | Calibrated forecast | Observed (95% CI) |
|---|---|---|---:|---:|---:|
| vitamin D | [D-Health diaries](https://doi.org/10.1002/jcsm.12759), recurrent falls | −log(IRR) | -0.14 | -0.14 | -0.12 (-0.36 to 0.12) |
| light sedation | [STRIDE](https://jamanetwork.com/journals/jamasurgery/fullarticle/2695519), postoperative delirium | per 100 | 21.1 | 21.1 | 5.0 (-8.2 to 18.0) |
| accelerated hip surgery | [HIP ATTACK](https://doi.org/10.1016/S0140-6736(20)30058-1), delirium within seven days | per 100 | 16.7 | 16.7 | 2.9 (0.73 to 5.1) |
| zoledronic acid | [Boonen et al., men](https://doi.org/10.1056/NEJMoa1204061), new radiographic vertebral fracture | per 100 | 5.5 | 5.5 | 3.3 (1.2 to 5.5) |

Positive numbers favor treatment. The vitamin D row uses the negative natural logarithm of the published hazard or rate ratio. Other rows retain their clinical units. Binary intervals use Newcombe's method for independent proportions, with the published interval retained when supplied. The model was given only the earlier effect and its precision. [Earlier inputs](index.json) · [Randomized comparison inputs](later.json) · [Forecasts and errors](errors.csv)

## Did model calibration improve prediction?

Zoledronate and its HORIZON trial were excluded from local calibration. The remaining three drug programs selected zero model weight and full shrinkage to zero for the simple control. The fixed half-effect forecast achieved the lowest errors on these four programs. Independent programs are needed to test that observation.

| Method | Mean absolute error | Root mean squared error |
|---|---:|---:|
| Carry earlier effect forward | 1.884 | 2.323 |
| Zero effect | 2.162 | 3.078 |
| Half the earlier effect | 0.730 | 0.745 |
| Kernel on observed data | 2.302 | 2.651 |
| Linear regression | 1.868 | 2.002 |
| ParticleGAN, all forecasts | 2.430 | 2.678 |
| ParticleGAN challenger | 2.430 | 2.678 |
| ParticleGAN within training range | 1.831 | 2.278 |
| Calibrated shrinkage toward zero | 2.162 | 3.078 |
| Calibrated ParticleGAN mixture | 1.884 | 2.323 |

Errors are in units of the earlier study's standard error, with one vote per program. Both fitted rules use one weight and the same local calibration drugs. The model mixture defaults to the early study outside the development range. The two frozen ParticleGAN variants produced the same forecasts on this panel. The case series is small and was selected retrospectively. Its scores cannot establish accuracy at a new clinic or predict who will benefit. [Weights after omitting each calibration drug](weights.csv) · [Leave-one-program-out errors](scores.csv) · [Sampling uncertainty in paired errors](paired.csv) · [Decision](decision.json)

## Reproduction

The ALZ Unified v17 runs use ParticleGAN 0.16.2, two variants, two seeds per variant and eight drug programs from the other two diseases. The calibration and forecast step reads no later outcomes for the four evaluation programs. Git records that point before numerical scoring. The trial results themselves were public during case selection. [Protocol](PROTOCOL.md) · [Frozen estimates](https://github.com/difflabai/osteoporosis-perturb-gan/blob/be0f098f86f64104b15d1743170d61e2a4b7577f/research/program_transfer/forecasts.csv) · [ALZ formulation](../patient_outcomes/formulation.json)

```sh
python -m pip install -r research/participant_outcomes/requirements.txt
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B research/program_transfer/project.py
python -B research/program_transfer/evaluate.py
python -B research/program_transfer/clinical.py
python -B research/verify_formulation.py --check-pypi
```
