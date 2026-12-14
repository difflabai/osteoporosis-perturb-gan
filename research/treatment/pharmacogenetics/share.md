# For a bone pharmacogenetics group

**Would a six-variant score help identify women whose lumbar bone density declines during bisphosphonate treatment?** A country-to-country test gave us a reason to seek replication and a clear warning about applying the predicted probabilities to a new clinic.

![AUC for six variants alone was 0.777 in Belarus and 0.803 in Lithuania. The predicted loss fractions missed by −15.6 and +14.4 percentage points.](countries.png)

## Draft for an investigator with independent follow-up data

We reanalyzed the 201 women in [Marozik et al.](https://doi.org/10.1371/journal.pone.0221511), fitting in one country and testing in the other. A six-variant comparator ranked women with spine density loss above those with gains in about four of five pairs. These were selected extremes. The expected loss fraction missed by about 15 percentage points in each direction. The primary model, which added clinical features, missed its ranking target in Belarus. We could not establish an advantage over FDPS alone after varying both training and test samples.

Would your group be able to test the two frozen sets of coefficients in a consecutive cohort that includes small changes? We would first check lumbar change at a common follow-up within each drug, with persistence and scan precision recorded. Fractures, adverse effects and an alternative treatment group would be needed to address the separate question of whether changing treatment improves outcomes.

[Full comparison](README.md) · [Coefficient table](coefficients.csv) · [Original public data](https://doi.org/10.5281/zenodo.3354118)

## Suggested use

Pair the figure with the limitations above. Keep the [two source questions](clarification.md) separate. This is a retrospective result about BMD measurements during a mixture of treatments. There is no evidence here that a genetic test would improve an individual treatment decision.

Figure and analysis by DiffLab using Marozik et al., [data release 2.0](https://zenodo.org/records/3354118), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We fitted new models and calculated the intervals.
