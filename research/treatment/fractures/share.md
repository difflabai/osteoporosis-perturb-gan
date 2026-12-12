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
