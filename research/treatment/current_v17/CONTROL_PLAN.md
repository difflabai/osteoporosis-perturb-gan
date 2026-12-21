# What if we teach ParticleGAN only about the two ways a bone signal can mislead us?

21 December 2026 · Retrospective test. We know [the earlier comparison](COMPONENT.md) and that [all 12 familiar compounds](PRIOR_USE.md) had the target reading. Just one of those 12 cleared both controls. These are the same public experiments. There is no fresh validation set.

## What we would do differently

Prioritize samples where an apparent change in the target survives a check for a similar change in a comparison reporter and another for impaired cell health. If those checks are predictable but the target is lost, this change has failed. None of the three readings measures bone strength.

* Use the same 1,476 compounds, four chemical family groups and five slots per held group. Also run a separate test with all 12 [prior-use matches](PRIOR_USE_PLAN.md) reserved together for five slots. Exclude every family related to a held compound. The 12 come from the larger screen. Never add their results to its total.
* Keep the original out-of-group predictions from the five [component models](COMPONENT_PLAN.md) and the separate prior-use fits. Use only the probability of passing each control, their product in each model and the product of the two averages across models. That gives 16 weights in the same order of models as before. Keep the same 64 starts by position. Convert scores to ranks against the training distribution.
* Optimize for a documented pass on **both controls**. No target follow-up reading enters the feature set or the objective. Keep the [four-round search](ITERATION_PLAN.md), including 24 examples, two seeds, 1,200 steps per fit, fixed examples, random, local and covariance searches. Use [ParticleGAN 0.19.1](RELEASE.md) with the published precision fix and the same ALZ settings. Family budgets are one quarter, half and all. Repeat all families with training labels shuffled together within each group as in the earlier fit.
* Compare with the strongest previous simple rule (the weakest of all three probabilities from the full forest), the original 0.19.1 ranking, the better starting rule chosen on training groups, an equal vote, the product of the two averaged controls, the weaker of those two, the mean target prediction alone and the first screen score. Break ties by ascending stable compound key. File ranks and choices before evaluating them.

## What counts

At five picks per group, count a success only for a documented pass on **all three** follow-ups. Count control passes, missed targets, unclear readings and distinct passing families. Also apply the same fixed orders after requiring the [revised first screen](RECHECK.md). Report any short lists. Show separate results for the 12 and retain missing readings as unresolved.

To advance, the new ranking must find more complete passes and at least as many passing families as both main comparisons, do better in at least three groups, retain a gain with the first screen required and beat its own starting rule and shuffled control. Resample whole families within groups together 10,000 times with seed 20261221, rerank at the same budget and report paired 95% ranges. Require gains above zero at both lower limits. Report the checks the model actually improves even if the overall comparison fails. Any lead still needs a fresh family set, a functional bone readout and a credible exposure and harm assessment.
