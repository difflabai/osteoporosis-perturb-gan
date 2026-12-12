# Does a trial’s hip density result predict fewer fractures on a different drug?

**Use the measured hip density difference as the comparator for experimental forecasts.** It was particularly informative for vertebral fractures. It was less reliable for hip fractures. Its apparent edge depends on which drugs are represented. In the [two-country genotype comparison](../pharmacogenetics/README.md) we have a different measurement, change at the spine in selected treated people. Neither that change nor a scan in one individual gives the randomized comparison required here.

[Plan](PROTOCOL.md) at `a3fe8de` · [Methods note for a trial group](share.md) · [Frozen clinical forecasts](clinical_forecast.csv) · [Matched chemical forecasts](chemistry_forecast.csv) · [RNA and fracture forecasts](FOLLOWUP.md)

**This revisits [PR 21](https://github.com/difflabai/osteoporosis-perturb-gan/pull/21).** That analysis already tested hip density forecasts against vertebral fractures in FRAME, ARCH and ACTIVE. [PR 71](https://github.com/difflabai/osteoporosis-perturb-gan/pull/71) also reports the initial ACTIVE counts of 4/690 versus 30/711. We reuse the trials to compare additional endpoints, refit over whole drugs and test whether osteoclast responses improve the forecasts. The original trial results are public. Freezing predictions here limits choices during this reanalysis. It cannot create independent replication.

![Holding out one drug at a time, the hip change predictor had smaller average errors than a training mean. Accounting for refitting widened all four intervals to include a tie.](trials.png)

## Keep the intervention out of training

We reanalyzed public summaries from 16 placebo-controlled trials in [Eastell, Vittinghoff, Lui and colleagues, the FNIH–ASBMR SABRE project](https://doi.org/10.1002/jbmr.4433). The predictor is the active minus control difference in percentage change in total hip bone mineral density at 24 months. The outcome is a trial’s log odds ratio for vertebral fractures and log hazard ratio for the other outcomes. The outcomes span the trial follow-up. This is an association using a measurement taken during treatment, potentially after some events have already occurred. The analysis does not forecast from the day a treatment starts.

We know the original study and its conclusions. We asked a different question from the authors’ surrogate threshold analysis. If all trials of a drug disappear from training, how well can we forecast the magnitude of its fracture result? We kept each drug’s formulations, doses and trial populations together. Each drug gets one unit of weight distributed equally among its trials. We do not have individual records or adequate information to reconstruct the original precision weights.

| Endpoint | Comparisons / drugs | Training mean | Drug class | Hip change | Hip change plus class | Order correct, both drugs held out |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Vertebral | 14 / 11 | 0.311 | 0.270 | **0.152** | 0.158 | 81.8% |
| All | 15 / 11 | 0.182 | 0.162 | 0.108 | **0.107** | 73.1% |
| Hip | 15 / 11 | 0.380 | 0.410 | **0.284** | 0.305 | 71.2% |
| Nonvertebral | 15 / 11 | 0.126 | 0.115 | **0.090** | 0.098 | 70.0% |

Values before the last column are mean absolute errors on the natural log scale. A smaller error means a closer forecast, not fewer fractures. The training mean is geometric on the ratio scale. The last column uses only the hip-change line. We also tested a no-effect forecast and a class estimate shrunk by two drugs toward the overall mean. The [complete results](clinical_evaluation.csv) include RMSE, bias, learning curves, omissions and largest errors.

### How reliable is that difference?

* **Size and class.** Vertebral error fell from 0.169 at half the training drugs to 0.163 at three quarters to 0.152 with all ten training drugs. Holding out the entire class gave 0.166. Averaging to one row per molecule gave 0.143. Hip fracture estimates remained less precise. Each learning-curve subset uses a fixed permutation per held drug.
* **Drug ordering.** Different training sets can make pooled concordance misleading. For example, removing a very successful drug makes the remaining training mean look less successful. In [an added check](common_training.csv) we removed both drugs from the same fit before comparing them. The mean ties by construction. The class rule scored 62.1% on vertebral fractures versus 81.8% for hip density. We average the eligible comparisons inside each pair of drugs. Pairs overlap and do not increase the number of independent treatments.
* **Uncertainty.** The primary [paired intervals](clinical_paired.csv) resampled fixed forecasts 10,000 times. For vertebral fractures the error difference versus the mean was −0.158 (95% interval −0.266 to −0.048). For a follow-up we repeated the fitting itself. In [10,000 refits](refit.csv) the upper limit was −0.00020. We therefore [enumerated the drug bootstrap](enumerated.csv) to remove Monte Carlo noise. Of 352,716 possible compositions we kept 352,155 with at least three distinct drugs, over 99.9999% of the probability mass. We weighted by the number of ordered draws giving each composition. All copies of a test drug stayed out of training. The vertebral interval was **−0.32034 to +0.00013**. All four refitted intervals include a tie. The proportion of bootstrap mass favoring the hip change model was 97.49% for vertebral and 87.39% for hip. This is sampling sensitivity, not the probability of a real effect. The source studies also have measurement error these intervals do not include.
* **Chemistry.** In the [same nine organic small molecules](chemistry_evaluation.csv), the hip change predictor’s vertebral error was 0.173. The structure-based kernel scored 0.212 alone and 0.177 when added to hip change. No gain here warrants choosing a drug by similarity.

### Source checks

Table 1 prints only a subset of estimates. Using only these numbers would leave two hip fracture comparisons. We used Figure 1 markers where the table was blank. The article identifies each trial by number and treatment class by marker color. On the embedded 2,088 × 1,416 JPEG we calibrated each panel on its ticks, located the strongest peak of the class color near the trial’s hip change and checked panel membership visually. The primary calculation prefers the table. Among the 28 overlapping estimates, the largest absolute discrepancy was 0.0103 on the ratio scale. Shifting all imaged vertebral outcomes by two pixels in either direction gave errors of 0.151 to 0.154. Restricting to 12 printed vertebral estimates gave 0.128 vs 0.311 for the mean. No missing number is coded as zero. [Coordinates, errors and coverage](markers.csv)

### Why this is insufficient for a treatment decision

Safety, dose and the type of bone change matter. In [LOFT](https://pubmed.ncbi.nlm.nih.gov/31676222/), odanacatib reduced fractures and increased stroke risk. In [a trial of high-dose fluoride](https://pubmed.ncbi.nlm.nih.gov/2407957/), greater density did not translate into the expected benefit. The [ibandronate study](https://doi.org/10.1016/j.bone.2004.01.008) illustrates the importance of regimen. A log ratio forecast cannot weigh these harms against benefits or establish adequate delivery in bone.

### What changed after the follow-up?

On the nine-drug set, adding a predicted response in osteoclasts increased primary vertebral error from 0.173 to 0.193. [Three follow-up estimates](FOLLOWUP.md) gave a much smaller advantage, sensitive to one study. Using all seven placebo studies with recoverable vertebral odds, the broader clinical model gave errors of 0.392 for density, 0.373 for the mean and 0.343 for class. The density inputs include different scan sites and times. The [source check](TRIALS.md) explains why the selected numbers in the summary table answer a different question.

## Replay

Use the [treatment environment](../requirements.txt) plus Poppler. Source files remain outside this repository. The source hashes and image geometry are checked. No follow-up fracture values enter these commands.

```sh
export CLIN="$(mktemp -d)" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for f in PMC9291617.1.xml PMC12578277.1.xml PMC9291617.1.pdf; do
  curl -fLsS "https://pmc-oa-opendata.s3.amazonaws.com/${f%.*}/$f" -o "$CLIN/$f"
done
pdfimages -j "$CLIN/PMC9291617.1.pdf" "$CLIN/bmd"
python -B trials.py "$CLIN"
python -B forecast.py "$CLIN" clinical
python -B forecast.py "$CLIN" chemistry
python -B stability.py "$CLIN"
python -B graph.py
python -B -m unittest test_fractures
```

Add `--write` to an individual script to regenerate its outputs. Computations use the numeric data reported by the original authors. The code and new chart are our own.
