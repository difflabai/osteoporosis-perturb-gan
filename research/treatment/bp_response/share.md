# A question about the public bisphosphonate blood matrices

**For the investigators, draft only**

Thank you for releasing the [per-person blood data](https://doi.org/10.1073/pnas.2316871121). We tried to transfer an independently trained osteoclast score to the response groups. Before interpreting the result, could you help confirm how the matrices were exported?

* The gene sets are identical within each of the three groups and differ across groups. Were features filtered after pooling within each group? Is there a group-independent feature list for the original counts?
* We reproduce the 25,193 detected genes and all three cell totals using strict cutoffs. We obtain a median of 877 detected columns per retained cell. What definition or processing step produced the 1,903 figure in the appendix?
* Were processing steps balanced across groups before the single sequencing run? Are there aggregate results with common preprocessing, including sensitivity to library depth and cell composition?

The score ranked 31 of 35 overlapping pairs in the reported direction. Median counts alone ranked 35 of 35. When we matched the quality distributions, the score averaged 55% across 50 resamples. Matching retained few cells and may remove real biological differences. We would appreciate clarification before drawing any conclusion about the cause.

We also want to distinguish the final T-score threshold from a change exceeding measurement variability. Were the outcome labels assessed separately against site-specific least significant change? Aggregate clarification would be enough. We do not need individual histories or a key to study codes.

[Methods and estimates](README.md) · [Figure](depth.png) · [Code](stress.py)

## For a methods discussion

> In a 12-person comparison after bisphosphonate treatment, our external RNA score ranked 31 of 35 overlapping pairs correctly. A sample measurement alone ranked all 35. With equal cell numbers, restricting the comparison to quality ranges shared by all donors lowered the score from 75% to 52%. We are sharing the test because checking sample quality changed our decision about pursuing this predictor. The causes remain unresolved.

Always pair the figure with the count of people, the timing of blood collection and the small fraction of cells retained. Separate this check of **our use of the data** from conclusions about the source study.
