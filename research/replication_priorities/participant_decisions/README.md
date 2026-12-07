# Does gait speed add to age and bone density when prioritising fracture review?

In 2,538 held-out EPIDOS participants, 98 women had a recorded hip fracture. Among women in the low femoral-neck bone-density category, fracture occurred in **64/897 (7.1%)** walking under 0.85 m/s and **28/983 (2.8%)** walking faster or at the cutoff. In the higher bone-density category the counts were 4/319 and 2/339. Combining gait and bone density identified a higher-risk group, although age was also informative. [EPIDOS cohort and public workbook](https://doi.org/10.1371/journal.pone.0120125) · [Observed risks and intervals](observed.csv)

| Priority rule learned in 5,009 other women | Expected future cases among 507 reviews | Share of the 98 fractures captured | Brier error |
|---|---:|---:|---:|
| Equal priority | 19.6 | 20.0% | 0.03712 |
| Femoral-neck bone density | 24.8 | 25.3% | 0.03682 |
| Bone density and gait, observed rates | 36.2 | 36.9% | 0.03650 |
| Bone density and gait, ParticleGAN | 36.2 | 36.9% | 0.03698 |
| Bone density and age band, observed rates | 38.9 | 39.7% | 0.03640 |

The 20% review capacity is illustrative. Equal scores share places uniformly, which gives fractional expected counts and avoids dependence on file order. The model and the observed bone-density/gait frequencies prioritised the same highest-risk group. ParticleGAN forecast 2.41% hip fractures overall in the held-out women, versus 3.77% from matched source counts and 3.86% observed. [Review calculations](referrals.csv) · [Probability scores](scores.csv)

An exploratory comparison added gait to the age-and-density rule after seeing the primary results. It identified **43.2 versus 38.9** expected cases. The paired difference was **4.3 more cases per 507 reviews** (participant-bootstrap 95% interval −2.5 to +10.7). The Brier difference was −0.00025 (−0.00058 to +0.00009). The extension uses four observations at the age-and-density rate to stabilise each estimate. Intervals resample the held-out people with fixed fits, retaining the same capacity and recomputing the boundary for tied risks. Whether gait adds enough over existing age and bone-density information to change referrals remains uncertain. [Exploratory comparison](incremental_gait.csv)

EPIDOS enrolled independently ambulatory French women aged 75 or over. The publication followed them for a mean 3.8 years and released a binary fracture indicator for 7,547 women with complete covariates. Individual follow-up and competing-death times are unavailable in this extract. The holdout comes from the same cohort. These results measure which subsequent fractures would fall within a review list. In the separate SCOOP randomized trial, offering FRAX-based screening to women aged 70–85 reduced hip fracture incidence (HR 0.72, 95% CI 0.59 to 0.89). The primary outcome of all osteoporosis-related fractures was uncertain (0.94, 0.85 to 1.03). SCOOP tested its own assessment and treatment pathway. [EPIDOS methods and table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4378915/) · [SCOOP randomized trial](https://pubmed.ncbi.nlm.nih.gov/29254858/)

## What changed in an independent Swedish cohort?

In a Swedish study enrolling 351 women aged 69–79, the published reclassification table contains 347 women and 38 subsequent hip fractures. Adding measured gait speed to FRAX moved 14 future cases up and one down across the study’s 15% risk threshold. It also moved 42 women without a subsequent hip fracture up and ten down. The high-risk group grew from **26 women with 5 cases** to **71 women with 18 cases**. Finding 13 additional future cases required a net 45 additional reviews. The table cells give a positive predictive value of 18/71 (25.4%) after adding gait. The paper’s footnote prints 18.5% for that same fraction. [Lundin et al., table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5206249/) · [Source counts](swedish_gait.csv) · [Reconstructed referrals](swedish_review.csv)

If only the original 26 women can be reviewed, a lottery among the 71 newly classified as high risk would capture **6.6 cases on average**, compared with five under FRAX alone. The exact yield from ranking the 71 by continuous risk cannot be recovered from their published categories. Depending on their ordering, anywhere from zero to 18 cases could be in the first 26. The Swedish investigators used a timed fast 30-metre walk with a turn and fitted the gait extension in their own cohort. This is independent evidence about gait as a marker. It leaves the French EPIDOS cutoff, trained probabilities and equal-capacity review rule externally untested.

A second Swedish cohort, SUPERB, analysed 2,321 older women with complete physical tests. A one-standard-deviation lower walking speed predicted hip fracture even after adjustment for clinical risk factors, femoral-neck density and the other functional tests (hazard ratio 1.37, 95% CI 1.06 to 1.77). A useful next test would freeze age, density and gait rules and compare fractures captured at equal review capacity in another cohort with individual scores. These referral comparisons do not measure fractures prevented by treatment. [SUPERB, table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11294044/)

## Reproduction

The cohort script retrieves the published supplement, verifies its SHA-256 digest and rebuilds aggregate cells. Pass `--source PATH` to verify a local copy. The original workbook reader was verified with `xlrd==2.0.1`, and the exploratory bootstrap uses NumPy. The scoring script reproduces the metrics from the saved development fits. Use the [pinned environment](../risk_readout/requirements.txt) for training. Both ALZ Unified v17 settings, seeds 22 and 251, 3,000 updates, and all four readouts are retained. Each development event is sampled eightfold, with generated odds corrected before combining seeds. [Design](PROTOCOL.md) · [Formulation](../inputs/formulation.json) · [Development counts](development.csv)

From the repository root, run the first checks for the cohort and results. The loop refits all four members and checks ParticleGAN against the latest PyPI wheel.

```sh
root=research/replication_priorities
python3 -B "$root/participant_decisions/cohort.py"
python3 -B "$root/participant_decisions/evaluate.py"
python3 -B "$root/participant_decisions/swedish_review.py"
python3 -B "$root/participant_decisions/referral.py"
python3 -B "$root/participant_decisions/age_and_gait.py"
for setting in primary challenger; do
  for seed in 22 251; do
    python3 -B "$root/participant_decisions/train_profiles.py" "$setting" "$seed" --check-pypi || exit 1
  done
done
```
