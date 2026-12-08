# Preventing low calcium after parathyroid surgery in people with skeletal disease

**Preoperative parathyroid hormone (PTH) helped identify patients for extra calcium monitoring.** In Basrah, 23 of 77 patients developed hungry bone syndrome after surgery for primary hyperparathyroidism. Of 75 with measured PTH, a previously published cutoff of >45 pmol/L flagged 42 people and caught 20 of 23 cases. A cutoff of ≥121.05 flagged 18 and caught ten. Among 39 patients reserved for inference, ranking by PTH alone caught 10 of 11 cases in 19 review slots. ParticleGAN caught seven. Three patients developed the syndrome despite PTH at or below 45 and none of those three had recorded prior fractures. Routine postoperative calcium surveillance remains important below either threshold. [Patient records](https://doi.org/10.6084/m9.figshare.32098111.v1) · [Clinical monitoring consensus](https://doi.org/10.1530/EJE-21-1044)

**The clearest treatment lead concerns symptomatic hypocalcemia.** In an 80-patient randomized trial, 11/40 participants given a preoperative course of calcitriol developed symptoms versus 28/40 controls. A different randomized trial found hungry bone syndrome after curative surgery in 6/22 with preoperative zoledronic acid and 6/23 with placebo. The first study evaluated short-term symptoms and did not establish prevention of prolonged hungry bone syndrome. Neither trial tested selection by a Basrah risk score. [Calcitriol trial, Table 1](https://link.springer.com/article/10.1007/s40618-022-01963-8/tables/1) · [Zoledronic acid trial](https://doi.org/10.1016/j.eprac.2026.07.020)

![The two published PTH cutoffs identify different numbers of complications in Basrah. The randomized trials measured symptomatic hypocalcemia, hungry bone syndrome and paresthesias.](decisions.png)

## How many people would receive extra monitoring?

Hungry bone syndrome can occur as bone rapidly takes up minerals after removal of the source of excess PTH. The European consensus advises frequent calcium measurements during the early postoperative days in high-risk patients. The Basrah cohort comprised 77 people aged 17–75 years (median 52) treated for parathyroid adenoma at one center between 2012 and 2025. The public workbook supplies the syndrome label but omits postoperative calcium, PTH, time of onset, treatment and length of stay. It also omits preoperative alkaline phosphatase, which the authors identify as a predictor. These data support testing prioritization against the recorded endpoint. They cannot establish the safety of discharge, the benefit of extra tests or an individual supplementation plan. [Original study](https://doi.org/10.1016/j.aed.2026.09.026) · [Postoperative monitoring](https://doi.org/10.1530/EJE-21-1044)

| Preoperative flag in people with measured PTH | People flagged | Cases found / missed | Sensitivity (95% CI) | Specificity | Cases among flagged |
|---|---:|---:|---:|---:|---:|
| PTH >45 pmol/L | 42/75 | 20 / 3 | 87% (68–95%) | 58% | 20/42 (48%) |
| PTH ≥121.05 pmol/L | 18/75 | 10 / 13 | 43% (26–63%) | 85% | 10/18 (56%) |
| PTH ≥121.05 or recorded osteitis fibrosa | 29/75 | 14 / 9 | 61% (41–78%) | 71% | 14/29 (48%) |

The Lithuanian report described over 90% risk above 45 pmol/L. The South African cohort reported 74% sensitivity and 100% specificity for its higher cutoff, using prolonged hypocalcemia with normal or elevated PTH to define the outcome. Both rules picked up excess risk in Basrah, with lower predictive value for the first and lower sensitivity and specificity for the second. The two people missing PTH had no recorded syndrome. Flagging them for measurement added two reviews at each cutoff. [Lithuanian cutoff](https://pmc.ncbi.nlm.nih.gov/articles/PMC6008000/) · [South African cohort](https://doi.org/10.1186/s12902-025-02140-7) · [Counts and intervals](thresholds.csv)

The syndrome occurred in 11/20 people with a fracture history and 12/57 without it. It occurred in 18/56 with recorded osteoporosis and 5/21 without it. At the higher PTH cutoff, adding osteitis fibrosa identified four extra cases with 11 extra reviews. An exploratory check examined the three cases missed at the lower cutoff. Flagging prior fracture would add four reviews and catch zero of the three. Flagging any recorded fracture, osteoporosis or osteitis fibrosa would add 20 reviews and catch one. [Skeletal findings](skeletal_history.csv) · [Threshold overlap](pth_and_osteitis.csv) · [Missed-case check](missed_cases.csv)

## Did ParticleGAN improve prioritization?

We committed the decision rule before fitting and froze probabilities for 39 held patients before opening their outcomes. The 38 development patients included 12 cases. We fitted the verified ParticleGAN 0.16.2 wheel using the ALZ Unified v17 formulation, both settings and both seeds, separately among cases and noncases. We used age, log PTH, calcium, phosphate and three skeletal history flags. Imputation, scaling and feature bounds used only development patients. Observed and generated patients received equal total weight within each class in the logistic model. No held patient shared the complete modeling profile of a development patient. The held comparison is internal to one center. The two published cutoffs are external to that center. [Protocol](PROTOCOL.md) · [Frozen predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/709ab91f3b904b7b20e28ce194182557e4bfe067) · [Formulation](../replication_priorities/inputs/formulation.json)

| Admission information | Cases found in 19 slots | Mean predicted risk | Brier error, lower is better | AUROC |
|---|---:|---:|---:|---:|
| Development incidence, sharing ties | 5.36 | 31.6% | 0.204 | 0.500 |
| PTH alone | 10 | 34.7% | 0.182 | 0.724 |
| Real-only logistic regression, all features | 7 | 32.8% | 0.217 | 0.672 |
| ParticleGAN-augmented logistic regression | 7 | 32.7% | 0.217 | 0.685 |

Observed risk was 11/39 (28.2%). The augmented model's Brier difference versus real-only logistic regression was +0.00005 (paired 95% interval −0.00321 to +0.00342). It found three fewer cases than PTH alone (interval −5 to +1). All three checkpoints and fresh draws found seven. The two formulation settings returned identical probabilities here. The model missed both advancement criteria. [All patient forecasts](forecasts.csv) · [Scores and sensitivity](scores.csv) · [Paired comparisons](paired.csv)

## What would justify a preventive treatment?

| Randomized comparison | Outcome | Absolute difference per 100 (95% CI) |
|---|---|---:|
| Calcitriol vs control, 11/40 vs 28/40 | Symptoms of low calcium after surgery | −42.5 (−59.0 to −20.7) |
| Zoledronic acid vs placebo, 6/22 vs 6/23 | Hungry bone syndrome after curative surgery | +1.2 (−23.6 to +26.1) |
| Zoledronic acid vs placebo, 10/24 vs 3/24 | Postoperative tingling or numbness | +29.2 (+3.9 to +50.3) |
| Zoledronic acid vs placebo, 21/24 vs 12/24 | Any adverse event | +37.5 (+11.3 to +57.8) |

The 80-patient trial studied calcitriol for one week before surgery. At 48 hours mean calcium was 8.57 versus 8.33 mg/dL, a difference of 0.24 (95% CI 0.09 to 0.39). The average stay was shorter by 0.51 days (0.27 to 0.75). This makes calcitriol a candidate for independent testing in patients at risk of prolonged hypocalcemia. A trial that measures symptoms, intravenous calcium, duration of hypocalcemia and hypercalcemia could determine who benefits with acceptable harms. Eleven treated patients still experienced symptoms. [Trial and regimen](https://doi.org/10.1007/s40618-022-01963-8) · [Calcium and hospital stay calculations](calcitriol.csv)

The zoledronic acid trial randomized 24 people per arm with primary hyperparathyroidism and corrected calcium ≥11 mg/dL. Patients received one infusion of 5 mg or placebo within two weeks of surgery. The hungry bone syndrome comparison covers 45 people after curative surgery. Hypothetically assigning every possible binary outcome to the remaining three gives all-randomized risk differences between −4.2 and +8.3 per 100, before sampling uncertainty. These are bookkeeping bounds on an outcome defined after curative surgery. The trial reported more consistent suppression of bone resorption with zoledronic acid and no clear added lumbar or femoral-neck density gain. The evidence does not establish a role for routine infusion solely to prevent hungry bone syndrome. [Trial](https://doi.org/10.1016/j.eprac.2026.07.020) · [Absolute trial effects](treatment.csv) · [Bounds](randomized_bounds.csv)

Fracture prevention is a separate question. In the Scandinavian mild primary hyperparathyroidism trial, surgery improved bone density relative to observation. Of 191 randomized, 128 had assessable 10-year fracture status in the reported analysis. New fractures occurred in 18/64 assigned surgery and 21/64 assigned observation, a difference of −4.7 per 100 (95% CI −20.2 to +11.1). This long-term result in mild disease has a different population and outcome from the perioperative trials. [Ten-year randomized cohort](https://doi.org/10.1002/jbmr.4763)

## Reproduce

The workbook downloads from its public versioned deposit. The code verifies its SHA-256, the ALZ formulation hash and the current PyPI wheel. Run from the repository root. The default commands compare each generated output with its committed version.

```sh
python -m pip install -r research/parathyroid_recovery/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
study=research/parathyroid_recovery
cache=/tmp/basrah-hbs
python -B "$study/fit.py" "$cache" --jobs 8
python -B "$study/predict.py" "$cache"
python -B "$study/evaluate.py" "$cache"
python -B "$study/missed.py" "$cache"
python -B "$study/treatment.py"
python -B "$study/plot.py" "$cache/decisions.png"
cmp "$cache/decisions.png" "$study/decisions.png"
```
