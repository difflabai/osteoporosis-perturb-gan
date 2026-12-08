# Who benefits from a nerve block before sitting up for hip-fracture anesthesia?

**A preoperative pericapsular nerve group (PENG) block reduced severe positioning pain in a randomized hip-fracture study. Age and resting pain did not identify a better way to ration the blocks.** We froze offers for 30 held patients before reading their outcomes. With 15 blocks available, ParticleGAN’s estimated success rate was 63.5%, versus 67.9% for random allocation and 75.8% for prioritizing higher baseline pain. The comparisons were imprecise. An independent randomized trial in older adults also found less positioning pain with PENG than with intravenous fentanyl. Neither study identified who should receive a scarce block first. [Frozen choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/d6994e42cc5f1a49d8187c5fa1fc545059dbdd29) · [First trial](https://doi.org/10.1080/11101849.2020.1828017) · [Older trial](https://pubmed.ncbi.nlm.nih.gov/37715173/)

![Both sources show fewer severe pain grades under PENG. The control counts differ across sources. At fifteen available blocks all three adjusted intervals for the advantage of ParticleGAN include zero.](positioning_pain.png)

## Relief and procedural outcomes in the first trial

Sixty patients in Egypt were randomized to a preoperative block or usual positioning after fluid preload. The PENG arm had a 30-minute interval between the block and spinal anesthesia. The clinical comparison includes that difference in preparation time. In the participant file, **28/30 with PENG and 19/30 with usual positioning** could sit with no or mild pain, a difference of 30.0 percentage points (95% interval 9.2 to 48.5). In the reserved half alone, the counts were 14/15 and 7/15. The data contain no measurements of subsequent walking, repeat fracture or daily independence. [Patient-level study deposit](https://doi.org/10.17632/dmd8t9kss4.1) · [Counts by split](grade_counts.csv) · [Contrasts](pain_contrasts.csv)

| Grade during positioning | PENG, both sources | Control, patient file | Control, Figure 3 |
| --- | ---: | ---: | ---: |
| 1 · painless, minimal help | 24 | 1 | 5 |
| 2 · mild pain | 4 | 18 | 9 |
| 3 · severe pain, tolerates positioning with help | 2 | 10 | 11 |
| 4 · cannot tolerate positioning, needs additional analgesia | 0 | 1 | 5 |

**The journal’s Figure 3 and the authors’ deposited figure both give 14/30 control successes.** That makes the arm difference 46.7 points (95% interval 24.1 to 63.8). The raw data and the figure support the same treatment direction, but they imply different magnitudes and different counts needing rescue. The original records would be needed to reconcile the grades for individual control patients. [Journal Figure 3](https://www.tandfonline.com/doi/pdf/10.1080/11101849.2020.1828017?needAccess=true#page=4) · [Source counts](source_grades.csv) · [Both effect estimates](source_contrasts.csv)

The file reproduces the published sitting-angle and clinician-satisfaction totals. Twenty-five PENG recipients had both good sitting flexion and no more than mild pain, versus one control. Good or excellent clinician ratings occurred in 27/30 and 12/30 respectively. The file’s binary satisfaction flag coincides exactly with those clinician ratings in all 60 records, so it cannot substantiate a separate claim about patient satisfaction. Mean time to cerebrospinal fluid flow was 33.5 versus 38.0 seconds, and the number of spinal placement attempts averaged 1.1 versus 1.2. These figures cover the placement itself. The authors recorded no perioperative complications in either small group. [Joint measurements](overlap.csv) · [Measurement summaries](measurements.csv) · [Trial Table 2](https://doi.org/10.1080/11101849.2020.1828017)

## Did inference improve allocation?

Separate models for usual positioning and PENG learned from 15 patients per arm. The input features were pretreatment age and resting pain. Only the assigned arm supplied an observed pain grade. The 53 recorded ages span 19–65, with seven missing ages imputed from the relevant development arm. Seven known held ages were outside the control training range and nine outside the PENG training range. Bone density, fall mechanism and osteoporosis diagnosis were unavailable. The degree of fragility in this first cohort remains uncertain. [Study design](PROTOCOL.md) · [Development support](support.csv)

| Rule for 15 blocks among 30 held patients | Adjusted estimated probability of no or mild pain | Unadjusted estimate |
| --- | ---: | ---: |
| ParticleGAN, final checkpoint | 63.5% | 70.9% |
| Random allocation | 67.9% | 70.0% |
| Higher baseline pain first | 75.8% | 68.4% |
| Logistic treatment-benefit regression | 67.6% | 75.0% |

The primary adjusted ParticleGAN-minus-random difference was **−4.4 percentage points** (interval adjusted for three comparisons −15.3 to +5.1). Its differences versus baseline pain and logistic regression were −12.3 and −4.1 points. None met the advancement rule. Without a capacity limit, the model allocated 16.5 expected blocks with ties shared. Its estimated success rate of 66.3% fell below 95.9% for offering PENG to everyone in the held sample. These are estimates from randomized assignments and fixed development-only regression adjustment. No individual was observed under both choices. [Policy values](policy_values.csv) · [Uncertainty](comparisons.csv)

The model assigned equal estimated benefit to 25 of 30 at the cutoff. Four had priority, one was last, and the other 11 slots were shared among those 25. Assigned-arm Brier error was 0.303, versus 0.211 for the two development-arm frequencies and 0.249 for logistic regression. The 750- and 1,500-update errors were each 0.300. Restored generators reproduced the original final draws. Fresh noise left all 30 half-capacity offers unchanged. [Probability errors](errors.csv) · [Predictions](forecasts.csv) · [Offers](offers.csv)

**Sensitivity to the disputed labels.** The fewest changes needed to bring the control file into agreement with all four Figure 3 counts move nine grade-2 patients, four to grade 1, one to grade 3 and four to grade 4. Holding model offers, regression adjustments and PENG records fixed, every possible such reconciliation leaves ParticleGAN below random allocation (−6.4 to −1.1 points). If the 14 figure successes can belong to any control participants, the difference spans −6.8 to +5.0 points. These are bounds on the adjusted point estimate for the frozen decisions. They do not quantify sampling uncertainty or estimate a model refitted to corrected labels. [Sensitivity calculations](sensitivity.csv)

## What transferred to older adults?

In a separate Turkish trial, 84 hip-fracture patients were randomized equally to PENG or IV fentanyl. Forty and 41 respectively were analyzed, with mean age about 73 in both groups. Median positioning pain on a 0–10 scale was **3 with PENG versus 5 with fentanyl**. The published quartiles imply that at least 20/40 in the PENG arm and at most 10/41 in the fentanyl arm rated this pain at 3 or less, allowing five standard quartile conventions and half a point of rounding. Even giving both missing PENG patients an unfavorable outcome and the missing fentanyl patient a favorable outcome, the difference in this randomized sample remains at least **9/42, or 21.4 percentage points**. This arithmetic bound describes the randomized sample and leaves population uncertainty unquantified. The trial used a different comparator and pain scale from the Egyptian study. [Original trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC10503118/) · [Quartile and missing-outcome bounds](external_pain_bounds.csv)

The older trial also reported lower median 24-hour morphine consumption (3 versus 7 mg) and better mean Quality of Recovery-15 scores (111.02 versus 99.51, difference 11.51 points, approximate 95% interval 7.28 to 15.74). Pain scores at 24 hours were similar. The authors reported no complications from the blocks or spinal anesthesia. A separate 60-person randomized comparison against a **femoral nerve block** favored PENG for passive-movement pain at 30 minutes (2.9 versus 3.4), but favored the femoral block at 12 hours (4.9 versus 6.8 with PENG). PENG recipients in that comparison needed earlier and more rescue analgesia. Choice of comparator and duration of relief matter when planning coverage through the first postoperative day. [Older-trial measurements](older_trial.csv) · [Recovery score difference](recovery_contrast.csv) · [Randomized femoral-block comparison](https://pubmed.ncbi.nlm.nih.gov/42427231/)

## Reproduce

Install the [requirements](requirements.txt). From this directory run the following commands. The reader checks the authors’ source hashes and selects the clinical columns required for analysis. The archive contains study-generated identifiers for the split. Each arm’s training and the forecast replay use current ParticleGAN 0.16.2 with the same Unified v17 specification as ALZ.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache_dir=/tmp/osteo-hip-positioning
python -B fit.py "$cache_dir" --jobs 4
python -B forecast.py "$cache_dir"
python -B score.py "$cache_dir"
python -B discrepancy.py "$cache_dir"
python -B independent.py "$cache_dir"
python -B figure.py
```

A clean source download and refit reproduced all eight model archives array for array. The two reference settings matched for the same treatment arm and seed. The deposited Figure 3 used for comparison has SHA-256 `3efefc1cf512bf021b851bc00faa0f6ad8d00f9676e6eaa770e9791a3daaee9a`. A separate integer optimization verified every reported extremum for the older trial’s quartiles. [Formulation](../replication_priorities/inputs/formulation.json) · [Saved weights](weights)
