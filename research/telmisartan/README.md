# Does telmisartan prevent hip fractures?

Hip fracture was reported as a serious event in 26 of 10,013 telmisartan recipients and 27 of 10,047 placebo recipients in the PRoFESS safety tables. That is 0.09 fewer per 1,000 (95% interval 1.56 fewer to 1.38 more). Neither of the two other randomized comparisons favored telmisartan on its point estimate. These vascular and post-stroke populations had no osteoporosis requirement. The data give little reason to advance telmisartan as a fracture-prevention drug. [PRoFESS safety results](https://clinicaltrials.gov/study/NCT00153062?tab=results) · [Source trials](https://clinicaltrials.gov/study/NCT00153101?tab=results) · [Counts and intervals](clinical.csv)

| Trial | Comparator | Telmisartan | Comparator hip fractures | Difference per 1,000 (95% interval) |
| --- | --- | ---: | ---: | ---: |
| ONTARGET | Ramipril | 47/8,542 | 43/8,576 | +0.49 (−1.71 to +2.71) |
| TRANSCEND | Placebo | 21/2,954 | 18/2,972 | +1.05 (−3.22 to +5.40) |
| PRoFESS | Placebo | 26/10,013 | 27/10,047 | −0.09 (−1.56 to +1.38) |

The registry lists “Hip fracture” and “Femoral neck fracture” separately. A participant can appear under both. Counting either code in PRoFESS gives 26–47 possible unique treated participants and 27–49 controls, for an observed difference between −2.28 and +2.01 per 1,000. These are bounds from unknown overlap within each antiplatelet stratum. Sampling uncertainty is additional. No trauma or fragility adjudication is available in the safety tables. [Overlap calculation](hip_bounds.csv)

### Does the original ranking transfer to patients?

Telmisartan ranked 938th of 2,265 in the broad bone RNA screen and losartan ranked 1,607th. In a separate, nonrandomized hypertension cohort, mean urinary NTx fell from 108.1 to 46.8 with telmisartan and from 92.8 to 39.9 with losartan over 12 weeks. The authors found no significant between-treatment difference. Vitamin D and PTH changed during the study. A decline in both arms does not establish a telmisartan effect or protection against fracture. [RNA catalog](../../results/catalog_screen/ranking.csv) · [Bone-turnover study, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6647217/)

An alternative blood-pressure drug with direct comparative fracture evidence was chlorthalidone, ranked 1,357th. In a secondary ALLHAT analysis, 338 hip or pelvic fracture hospitalizations occurred during the trial. Chlorthalidone assignment had a lower adjusted hazard than amlodipine or lisinopril combined (HR 0.79, 95% CI 0.63–0.98). The estimate over trial and post-trial follow-up was 0.87 (0.74–1.03). This is a different drug comparison and a claims-based endpoint. When studying antihypertensive choice in older adults at fracture risk, include chlorthalidone as an active comparator and retain established osteoporosis treatment as background when indicated. [ALLHAT randomized assignments and fracture outcomes](https://pubmed.ncbi.nlm.nih.gov/27893045/)

### What the model predicted

The primary model forecast 2.63 serious hip-fracture reports per 1,000 telmisartan recipients in PRoFESS. The observed rate was 2.60. Across all 12 eligible fracture terms the mean absolute error was 0.306 per 1,000, versus 0.290 for equal risks and 0.295 for ridge. The primary model improved six terms and worsened six relative to equal risks. Using raw placebo rates gave errors of 0.300 for the model and 0.283 for equal risks per 1,000. The close hip estimate gives no reason to promote this method for predicting benefit in individual patients. [Frozen estimates and observations](scored.csv) · [All comparators](comparison.csv) · [Stratum sensitivity](sensitivity.csv)

### Forecast design and safety

The source data include 201 eligible serious-event terms across 20 training organ systems. The model learned how the telmisartan-versus-ramipril log odds ratio in ONTARGET related to the telmisartan-versus-placebo log odds ratio in TRANSCEND. It excluded this study’s target organ systems and four named harms during fitting. The two ALZ Unified v17 configurations gave the same ensemble forecasts on these inputs. ONTARGET compared two active drugs. TRANSCEND enrolled participants who could not tolerate ACE inhibitors. Differences between their event rates can reflect population as well as comparator. We froze every method’s odds-ratio estimates before scoring them against PRoFESS, a separate post-stroke trial with median follow-up of 2.4 years. These public results were available during design. To evaluate absolute risk, all methods received the same external placebo rate with a half-count correction. A contributing patient may have several event codes. Method rankings are descriptive across terms. [Protocol and comparators](PROTOCOL.md) · [Frozen forecasts](forecasts.csv) · [Source counts](source.csv) · [External counts by antiplatelet stratum](external.csv)

Serious hypotension in PRoFESS occurred in 45 of 10,013 telmisartan recipients and 17 of 10,047 placebo recipients, a difference of +2.80 per 1,000 (95% CI +1.28 to +4.44). Serious hyperkalaemia occurred in 13 and four, respectively, a difference of +0.90 per 1,000 (+0.07 to +1.85). The intervals are unadjusted for multiple endpoints and refer to the trial’s safety population. [Harms and disjoint randomized strata](clinical.csv) · [PRoFESS results](https://clinicaltrials.gov/study/NCT00153062?tab=results)

### Reproduce the analysis

From the repository root, install the reference environment and verify the release. The study replays the fitted weights locally and scores the public counts. To retrain, run `model.py prepare`, then `model.py fit VARIANT SEED` for each primary or challenger setting and seeds 22 and 251 before replaying. To refresh the count tables into a separate directory, run `python research/telmisartan/registry.py OUTPUT_DIRECTORY`. The export selects the randomized arms by exact title and retains separate denominators for every term.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt scipy==1.16.0
python research/verify_formulation.py --check-pypi
python research/telmisartan/model.py freeze
python research/telmisartan/score.py
python research/telmisartan/sensitivity.py
python research/telmisartan/fractures.py
```
