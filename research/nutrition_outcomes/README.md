# Can nutrition prevent hip fractures in residential care?

The clearest practical result came from a food-service trial. In residential facilities where residents were vitamin-D replete and calcium and protein intake was low, adding milk, yoghurt and cheese reduced all fractures (121 versus 203, hazard ratio 0.67, 95% CI 0.48–0.93). The post hoc hip-fracture analysis found 42 versus 93 fractures (HR 0.54, 95% CI 0.35–0.83). Accounting for competing mortality gave a similar hip-fracture estimate (0.56, 0.39–0.82). This supports changing menus for comparable residents. The trial cannot isolate the effect of an individual nutrient. [Residential-care food trial](https://www.bmj.com/content/375/bmj.n2364)

Facilities were randomized. Of 60 assigned, 27 intervention and 29 control sites contributed data on 7,195 residents, including replacement admissions. Mean follow-up was 12.6 months. Reported mean intakes were 1,142 versus 700 mg/day of calcium and 1.1 versus 0.9 g/kg/day of protein. No intervention-related gastrointestinal adverse events were reported. The published cluster-aware analyses provide the uncertainty estimates. [Trial methods and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC8527562/)

## Calcium and vitamin D tablets or powder

Decalyos I tested 1,200 mg/day elemental calcium plus 800 IU/day vitamin D3 in ambulatory older women in institutional housing with low calcium intake. The three-year follow-up counted 137 versus 178 women with hip fractures among 1,634 versus 1,636 originally assigned. Its 18-month Table 3 reports numbers of fractures and midpoint risk sets. Subtracting these from numbers of women would mix units. [Original trial, Table 3](https://doi.org/10.1056/NEJM199212033272305) · [Three-year follow-up](https://www.bmj.com/content/308/6936/1081)

In the independent Decalyos II trial, 27/393 women receiving the two active preparations combined and 21/190 receiving placebo had a hip fracture by two years. This is 4.2 fewer women per 100, with a 95% interval from 9.8 fewer to 0.6 more. The paper's time-to-event comparison also allowed no effect. The article’s abstract interchanges two group sizes. The body, Table 1, and the hip-fracture results give 199 and 194 treated women and 190 controls in the analysis. Of 610 randomized, 583 took treatment and had an on-treatment assessment, and 422 completed two years. Three treated patients developed hypercalcemia in the context of myeloma or hyperparathyroidism. The evidence is specific to these ambulatory, institutionalized older women. [Decalyos II](https://doi.org/10.1007/s001980200023) · [Original results, page 261](https://gwern.net/doc/vitamin-d/2002-chapuy.pdf#page=5)

## What the model predicted

Training on the three-year Decalyos I participant counts, ParticleGAN forecast a two-year recorded hip-fracture risk of 6.2% in both groups. Observed risks in Decalyos II were 6.9% and 11.1%. Direct extrapolation predicted a treatment advantage of 1.7 percentage points, and carrying forward the source risks predicted 2.5 points. The primary model produced no treatment difference and missed the prespecified score criterion. The independent menu trial above used a different intervention and was never entered into the individual-level scoring model. [Model and baseline results](metrics.csv) · [Observed effects](effects.csv)

## What changes outside residential care?

The Women’s Health Initiative randomized 36,282 postmenopausal women aged 50–79 to 1,000 mg/day of elemental calcium plus 400 IU/day of vitamin D3 or placebo. Over a mean seven years, 175 versus 199 hip fractures were recorded, or 1.4 fewer per 1,000 women assigned supplements. The trial's hip-fracture hazard ratio was 0.88 (95% CI 0.72–1.08). Clinically diagnosed urinary stones were reported by 449 versus 381 women, or 3.7 more per 1,000 assigned supplements (HR 1.17, 95% CI 1.02–1.34). Each absolute frequency uses the original arm size. The hazard ratios incorporate follow-up. The two outcomes have different consequences and may overlap within a participant. [Fracture trial](https://doi.org/10.1056/NEJMoa055218) · [Stone outcomes](https://pmc.ncbi.nlm.nih.gov/articles/PMC3127502/) · [Absolute frequencies](setting_effects.csv)

The facility menu trial supports correcting low calcium and protein intake in comparable residents. WHI gives little support for extending a routine pill-based fracture-prevention strategy to community-dwelling women irrespective of intake, and it documents a stone excess. WHI used a different calcium source and lower vitamin D dose than Decalyos. Cross-trial differences cannot identify which feature explains the outcomes. [Residential-care food trial](https://www.bmj.com/content/375/bmj.n2364) · [WHI](https://doi.org/10.1056/NEJMoa055218)

## Does fitting the two arms separately help?

Separate models trained on Decalyos I predicted 1.7 fewer hip fractures per 100 women in Decalyos II. The shared model predicted equal risk. The observed difference was 4.2 fewer per 100. Direct extrapolation also predicted 1.7 fewer, and carrying forward the original arm risks predicted 2.5 fewer. The separate model had worse Brier loss than each baseline and missed the retention criterion despite improving the treatment contrast relative to the shared fit. [Forecasts](arm_forecasts.csv) · [Comparisons](arm_comparisons.csv)

This follow-up used the original source counts and eight fresh arm-specific fits. Each arm received 3,000 updates per variant and seed, doubling the total updates for a two-arm comparison. The subgroup and later trial outcomes were already public and the original forecast had already been scored when this comparison was designed. [Follow-up protocol](PROTOCOL.md) · [Model decision](arm_decision.json)

## Reproduction

The primary and challenger models use the ALZ Unified v17 recipe in ParticleGAN 0.16.2, 3,000 updates each and seeds 22 and 251. Changing the treatment arm changed the continuous generator scores in every fit. With the same random inputs for both arms, none of the 4,096 paired draws per fit changed its binary event classification. [Matched-draw check](arm_diagnostics.csv) For a same-cohort forecast the already recorded events can still produce different cumulative probabilities. The clinical comparisons use published counts. These retrospective forecasts use the source counts and duration alone. [Design](PROTOCOL.md) · [Formulation](../patient_outcomes/formulation.json) · [Fit receipts and learning curves](fits/) · [Per-seed probabilities](seed_risks.csv)

Run from the repository root using the treatment research environment.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/nutrition_outcomes/analyze.py freeze
python -B research/nutrition_outcomes/analyze.py score
python -B research/nutrition_outcomes/diagnostics.py
python -B research/nutrition_outcomes/arm_models.py freeze
python -B research/nutrition_outcomes/arm_comparison.py
python -B research/nutrition_outcomes/setting_effects.py
python -B research/replay_treatment.py
```

To refit one arm from its original study counts, run `python -B research/nutrition_outcomes/arm_models.py fit active primary 22` in a fresh checkout. Use `comparator` for the control arm, `challenger` for the second variant, and `251` for the second seed.
