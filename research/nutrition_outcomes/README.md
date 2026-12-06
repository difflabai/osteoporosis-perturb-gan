# Can nutrition prevent hip fractures in residential care?

The clearest practical result came from a food-service trial. In residential facilities where residents were vitamin-D replete and calcium and protein intake was low, adding milk, yoghurt and cheese reduced all fractures (121 versus 203, hazard ratio 0.67, 95% CI 0.48–0.93). The post hoc hip-fracture analysis found 42 versus 93 fractures (HR 0.54, 95% CI 0.35–0.83). Accounting for competing mortality gave a similar hip-fracture estimate (0.56, 0.39–0.82). This supports changing menus for comparable residents. The trial cannot isolate the effect of an individual nutrient. [Residential-care food trial](https://www.bmj.com/content/375/bmj.n2364)

Facilities were randomized. Of 60 assigned, 27 intervention and 29 control sites contributed data on 7,195 residents, including replacement admissions. Mean follow-up was 12.6 months. Reported mean intakes were 1,142 versus 700 mg/day of calcium and 1.1 versus 0.9 g/kg/day of protein. No intervention-related gastrointestinal adverse events were reported. The published cluster-aware analyses provide the uncertainty estimates. [Trial methods and results](https://pmc.ncbi.nlm.nih.gov/articles/PMC8527562/)

## Calcium and vitamin D tablets or powder

Decalyos I tested 1,200 mg/day elemental calcium plus 800 IU/day vitamin D3 in ambulatory older women in institutional housing with low calcium intake. The three-year follow-up counted 137 versus 178 women with hip fractures among 1,634 versus 1,636 originally assigned. Its 18-month Table 3 reports numbers of fractures and midpoint risk sets. Subtracting these from numbers of women would mix units. [Original trial, Table 3](https://doi.org/10.1056/NEJM199212033272305) · [Three-year follow-up](https://www.bmj.com/content/308/6936/1081)

In the independent Decalyos II trial, 27/393 women receiving the two active preparations combined and 21/190 receiving placebo had a hip fracture by two years. This is 4.2 fewer women per 100, with a 95% interval from 9.8 fewer to 0.6 more. The paper's time-to-event comparison also allowed no effect. The article’s abstract interchanges two group sizes. The body, Table 1, and the hip-fracture results give 199 and 194 treated women and 190 controls in the analysis. Of 610 randomized, 583 took treatment and had an on-treatment assessment, and 422 completed two years. Three treated patients developed hypercalcemia in the context of myeloma or hyperparathyroidism. The evidence is specific to these ambulatory, institutionalized older women. [Decalyos II](https://doi.org/10.1007/s001980200023) · [Original results, page 261](https://gwern.net/doc/vitamin-d/2002-chapuy.pdf#page=5)

## What the model predicted

Training on the three-year Decalyos I participant counts, ParticleGAN forecast a two-year recorded hip-fracture risk of 6.2% in both groups. Observed risks in Decalyos II were 6.9% and 11.1%. Direct extrapolation predicted a treatment advantage of 1.7 percentage points, and carrying forward the source risks predicted 2.5 points. The primary model produced no treatment difference and missed the prespecified score criterion. The independent menu trial above used a different intervention and was never entered into the individual-level scoring model. [Model and baseline results](metrics.csv) · [Observed effects](effects.csv)

## Reproduction

The primary and challenger models use the ALZ Unified v17 recipe in ParticleGAN 0.16.2, 3,000 updates each and seeds 22 and 251. Changing the treatment arm changed the continuous generator scores in every fit. With the same random inputs for both arms, none of the 4,096 paired draws per fit changed its binary event classification. [Matched-draw check](arm_diagnostics.csv) For a same-cohort forecast the already recorded events can still produce different cumulative probabilities. The clinical comparisons use published counts. These retrospective forecasts use the source counts and duration alone. [Design](PROTOCOL.md) · [Formulation](../patient_outcomes/formulation.json) · [Fit receipts and learning curves](fits/) · [Per-seed probabilities](seed_risks.csv)

Run from the repository root using the treatment research environment.

```sh
python -B research/verify_formulation.py --check-pypi
python -B research/nutrition_outcomes/analyze.py freeze
python -B research/nutrition_outcomes/analyze.py score
python -B research/nutrition_outcomes/diagnostics.py
python -B research/replay_treatment.py
```
