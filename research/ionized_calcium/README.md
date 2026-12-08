# Can routine calcium and albumin flag a low ionized calcium result?

**Albumin adjustment concealed low ionized calcium in all three cohorts.** At a routine calcium cutoff of 2.10 mmol/L, the simplified Payne adjustment missed 91 of 101 low results in the held-out survey phase. Unadjusted total calcium missed 81. Among the 177 survey participants with albumin below 35 g/L, 17 had low ionized calcium. The unadjusted rule flagged seven of those 17 and the adjusted rule flagged none. The correction did reduce false alerts. The treatment relevance is a safety check before denosumab, whose label requires correction of pre-existing hypocalcemia. These cohorts contain no verified pre-dose decisions, subsequent drug-induced hypocalcemia or fracture outcomes. [Cutoff comparisons](clinical_cutoffs.csv) · [Denosumab prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=49e5afe9-a0c7-40c4-af9f-f287a80c5c88)

| Held-out group, age 50 or older | People with low ionized calcium / paired people | Flagged by total calcium among those low | Flagged after albumin adjustment among those low | False alerts, total / adjusted |
|---|---:|---:|---:|---:|
| NHANES III phase 2 | 101 / 3,109 | 20 | 10 | 38 / 24 |
| MIMIC-IV hospital demo | 9 / 14 | 7 | 1 | 1 / 0 |
| eICU demo, 18 hospitals | 16 / 30 | 14 | 2 | 1 / 0 |

Low means ionized calcium <1.15 mmol/L. The simplified Payne calculation adds 0.02 times the difference between 40 g/L and measured albumin to total calcium in mmol/L. In MIMIC, adjustment moved six truly low people across the cutoff into the nonlow group. In eICU it moved 12. Restricting to matches within 15 minutes retained 9 and 28 people respectively. Unadjusted total calcium then flagged 3/4 and 14/16 low results, compared with 1/4 and 2/16 after adjustment. A separate Alberta study used simultaneous testing and found similar problems with albumin adjustment. [Results by timing and albumin](clinical_cutoffs.csv) · [Alberta study](https://doi.org/10.1001/jamanetworkopen.2024.55251)

## What the model added

Four ParticleGAN fits used 2,858 people from the earlier survey phase, including 91 with low normalized ionized calcium. All preprocessing used this phase. Every prediction used just the routine total calcium and albumin. We froze the model weights, forecasts, cutoffs and hospital forecast hashes before evaluating the reserved outcomes. The fixed budget allowed 777 direct tests among 3,109 survey participants. Linear regression reached 63.4 of the 101 low results, ParticleGAN reached 62.2, real neighbors reached 61.3, logistic regression reached 60.0 and total calcium reached 59.8. Fractional counts share the last slots across ties. ParticleGAN found 1.1 fewer cases than linear regression (paired participant bootstrap interval −6.7 to +4.0). It missed the prespecified improvement of three cases against every comparator. At a stricter ionized threshold of 1.12 mmol/L, ParticleGAN reached 23.4 of 35 low results and real neighbors reached 23.6. [Frozen design](PROTOCOL.md) · [Archived survey forecasts](forecasts.csv) · [Performance](performance.csv) · [Paired uncertainty](paired.csv)

A cutoff chosen for at least 90% sensitivity in development referred **2,804 of 3,109** survey participants for the ParticleGAN rule and found 97/101 low results. The corresponding total-calcium rule referred 2,706 and found 98/101. In MIMIC the model's average predicted risk was 19% and 9/14 were low (64%). In eICU it was also 19% and 16/30 were low (53%). At the quarter-budget, total calcium reached 3/9 and 7/16, versus 2.3/9 and 7/16 for ParticleGAN. Eleven of 14 MIMIC patients and 19 of 30 eICU patients had at least one predictor outside the middle 98% of development values. A survey-trained model cannot clear a hospital patient to receive a dose on this evidence. [Frozen cutoffs](thresholds.csv) · [Coverage and calibration](coverage.csv)

**A low survey result often changed on repeat measurement.** Among 249 reserved people with a second ionized measurement, 11 had a low first result. Only one of those 11 was still low on repeat, a median of 18 days later. None of the 238 initially at or above the threshold crossed below it on repeat. Changes in health, treatment, specimen handling and analytic variation cannot be separated here. Persistent hypocalcemia and the effect of a drug require different observations. [Second-exam results](repeatability.csv) · [Second-exam laboratory documentation](https://wwwn.cdc.gov/nchs/data/nhanes3/3a/LABSE-acc.pdf)

## Records and interpretation

The CDC routine chemistry panel supplied SCPSI and AMPSI. The separate electrode measurement on frozen serum supplied ICPSI, normalized to pH 7.4. The held phase had 3,524 older adults with the routine panel, of whom 3,109 had the reference measurement. Each observation is one person. Counts describe the analyzed records and are unweighted. The bootstrap resamples people within a cohort. It does not estimate national prevalence, hospital-level variation or model-training uncertainty. [CDC files, 1A and 3A](https://wwwn.cdc.gov/nchs/nhanes/nhanes3/datafiles.aspx) · [Laboratory method](https://wwwn.cdc.gov/nchs/data/nhanes3/manuals/labman.pdf#page=198)

The two clinical demos use hospital free-calcium assays. MIMIC uses an explicit mmol/L blood-gas result, with a local lower reference limit of 1.12 mmol/L. eICU records permit different specimen and pH conditions and report two unit fields. The analysis requires agreement of the interface and system units. It converts matching mg/dL using the calcium atomic weight, and excludes conflicting units. Among people with contemporaneous total calcium and albumin, 14/49 in MIMIC and 30/1,170 in eICU could be scored under the matching and unit rules. Both assays had to be within an hour in the same encounter. We kept one panel per person and excluded ambiguous visit order. These selected, small hospital samples have higher measured low-calcium rates than the community samples. Direct test timing and assay method limit comparisons between settings. [MIMIC-IV Clinical Database Demo v2.2](https://doi.org/10.13026/dp1f-ex47) · [eICU Demo v2.0.1](https://physionet.org/content/eicu-crd-demo/2.0.1/) · [eICU lab units](https://eicu.mit.edu/eicutables/lab/) · [Hospital forecast commitments](hospital_forecast_hashes.csv)

## Reproduce

Use the project's current ParticleGAN environment. The fit verifies the current PyPI wheel, installed Python sources and exact ALZ Unified v17 formulation. Each variant uses both reference seeds and 3,000 updates. Both variants produced matching forecasts at matched seeds in this three-dimensional task. Fresh draws from the restored models reached 61 of 101 survey cases in 777 slots. Original and fresh draws, independent refits, source hashes and every reported score can be checked with the commands below. Hospital forecasts stay in the supplied local cache. [Release](https://pypi.org/project/particlegan/0.16.2/) · [Shared formulation](../replication_priorities/inputs/formulation.json) · [Fresh inference](fresh_inference.csv)

```sh
cd research/ionized_calcium
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cache=/tmp/osteoporosis-ionized-calcium
python -B fit_calcium.py "$cache" --jobs 4
python -B forecast.py "$cache"
python -B evaluate.py "$cache"
python -B replay.py "$cache"
```
