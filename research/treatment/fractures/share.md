# What changes if a fracture forecast is tested on a different drug?

**Audience** — Trial statisticians and researchers evaluating surrogate endpoints.

![Hip change performed best for vertebral fracture effects. Including refitting in resampling moved the upper interval limit just past zero.](trials.png)

## Draft for a methods discussion, unsent

We used [SABRE’s published summaries](https://doi.org/10.1002/jbmr.4433) to ask a prediction question. Would a 24-month total hip density difference help forecast fracture effects on a drug excluded from training?

Across 14 vertebral fracture comparisons covering 11 active drugs, the mean absolute error in log odds ratios was 0.152 using hip density and 0.311 using the other drugs’ mean. With two drugs held out from a common fit, hip density gave the correct order in about 82% of comparisons. The gain was less clear for hip fractures.

An uncertainty check changed how we would present the result. Resampling fixed vertebral forecasts suggested an advantage. Refitting the models with every resample widened the interval just enough to include a tie. Each drug has the same weight regardless of study precision. Some estimates come from the graph.

Could a group with individual data repeat the leave-drug-out comparison using harmonized follow-up, trial precision and a held-out mechanism? We would particularly value a comparison where the fractures being predicted all occurred after the density measurement.

[Design](PROTOCOL.md) · [Results and scripts](README.md) · [Bootstrap calculation](stability.py)

Do not use this analysis to estimate an individual’s fracture risk from a change in a scan.

## Separate note on the molecular comparison, unsent

We asked whether a predicted drug response in osteoclasts would improve on a trial-level density measurement. We held out whole drugs and froze forecasts before checking the numerical follow-up table. In nine drugs with structure data, adding the primary RNA score increased vertebral error from 0.173 to 0.193. The clinical table showed a mixture of effect measures and only selected significant results. We therefore returned to every eligible placebo study and reconstructed vertebral odds separately.

![Three original reports provided a common comparison. The estimated gain nearly disappeared without clodronate.](compare.png)

Only two new drugs and one repeat drug had comparable estimates. With those three the added score reduced error from 0.156 to 0.147. Removing a rounded estimate left a difference below 0.0001. We would value an unselected validation set with prespecified fracture definitions, scan timing and harms. We would also welcome clarification of the denominators behind the clodronate percentages or a combined participant count for tiludronate.

[Study-by-study sources](TRIALS.md) · [All results and frozen predictions](FOLLOWUP.md)
