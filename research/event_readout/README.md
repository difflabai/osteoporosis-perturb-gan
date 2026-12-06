# What fracture benefit can a patient on an aromatase inhibitor expect?

The fracture decision depends on the drug and comparator. **In ABCSG-18, denosumab 60 mg every six months reduced first clinical fractures versus placebo** in postmenopausal women with early hormone receptor-positive breast cancer receiving aromatase inhibitors. Three-year Kaplan–Meier risks were 5.0% and 9.6%, or about 46 fewer people with a fracture per 1,000. The trial-wide hazard ratio was 0.50 (95% CI 0.39 to 0.65). If the three-year estimates equal the true risks, between **46 and 96 per 1,000** would avoid a clinical fracture specifically because of denosumab. The group risks cannot identify these individuals. Denosumab carries a risk of severe hypocalcemia in advanced kidney disease. Stopping requires planning subsequent antiresorptive treatment because vertebral fracture risk increases after discontinuation. [ABCSG-18, Figure 2 and results](https://doi.org/10.1016/S0140-6736(15)60995-3) · [FDA prescribing information](https://www.accessdata.fda.gov/drugsatfda_docs/label/2026/125320s224lbl.pdf) · [Fixed-time risk bounds](reported_bounds.csv)

**Immediate versus trigger-based zoledronic acid is a different choice.** In Z-FAST the five-year fracture counts were 28/301 versus 33/301. The observed arm risks allow between 17 and 110 per 1,000 to have avoided a fracture under the immediate strategy, and 0 to 93 per 1,000 to have fractured only with immediate treatment. In N03CC, 24/274 versus 25/277 gave a prevention range of 3 to 90 per 1,000. After allowing for sampling variability, the conservative prevention envelopes extend from zero to 157 and 136 per 1,000, respectively. Immediate zoledronic acid preserved more bone density in both trials. The timing trials and ABCSG-18 do not compare denosumab directly with zoledronic acid. [Z-FAST](https://doi.org/10.1002/cncr.26313) · [N03CC](https://doi.org/10.1002/cncr.29327) · [Five-year counts and uncertainty](event_bounds.csv)

## Can the model recover the trial’s arm risks?

The model source endpoint was fracture through month 36 in Z-FAST, used to forecast additional fractures through its final report. We pooled two seeds, weighted arms equally and used only source outcomes to choose a single event cutoff. The calibrated cutoff minimizes the largest absolute arm-risk error on these draws. At that cutoff the two signed errors are equal and opposite. Raising the cutoff lowers both risks, and lowering it raises both. Either change preserves or worsens the larger error. [Source estimates](source_risks.csv) · [Frozen design and numerical sensitivity amendment](PROTOCOL.md)

| Source risk | Immediate | Delayed | Comparator minus active (points) |
|---|---:|---:|---:|
| Recorded | 5.65% | 6.31% | +0.66 |
| Cutoff at zero | 3.71% | 3.71% | +0.00 |
| Clipped linear probability | 4.91% | 4.41% | -0.50 |
| Calibrated cutoff | 7.18% | 4.78% | -2.40 |

With the primary model, changing the cutoff can produce source risk contrasts from -13.60 to +0.17 percentage points. Even the best common cutoff left a 1.53-point error in at least one arm. With the calibrated cutoff held fixed, eight fresh batches of simulated draws gave contrasts from -2.54 to -2.03 points. These batches measure numerical variability only. Pairing draws at the same latent noise value is one arbitrary assignment of counterfactuals and supplies no patient-level validation. [Threshold diagnostics](cutoffs.csv) · [Independent draws](resamples.csv)

## Does calibration improve prediction of subsequent events?

The primary calibrated model predicts more events with immediate treatment. The recorded fracture count was lower in that arm in both the source and final reports. The two Z-FAST reports used for this calculation have matching denominators. The registry’s alternative interim counts are documented in the parent analysis. On the primary evaluation, **the calibrated readout did not beat all three prespecified references**. Negative Brier differences favor calibration. The bounds give the two arms equal weight and treat predictions as fixed. This study revisits publicly known outcomes from the prior attempt. It provides a retrospective check of the readout. [All forecasts](forecasts.csv) · [All loss comparisons](paired.csv)

| Reference | Calibrated minus reference Brier loss | Paired 95% bounds |
|---|---:|---:|
| Original cutoff | -0.00020 | -0.00127 to +0.00048 |
| Empirical source rates | +0.00017 | -0.00044 to +0.00078 |
| Carry-forward | -0.00178 | -0.00463 to +0.00004 |

## Reproduce

This study replays the two variants and two seeds trained in the timing study, using ParticleGAN 0.16.2 and the identical ALZ `unified_v17` formulation. Each seed generates 4,096 draws per arm for the primary calculation. All outcome counts and curves come from randomized groups. The synthetic draws add no participants. From the repository root, run the integrated replay to regenerate the results. [Formulation](../patient_outcomes/formulation.json) · [Source training and trial data](../treatment_timing/README.md) · [Individual effect bounds from marginal distributions](https://doi.org/10.1016/j.jeconom.2019.04.012)

```sh
python -m pip install -r research/functional_response/requirements.txt
python -B research/replay_treatment.py
```
