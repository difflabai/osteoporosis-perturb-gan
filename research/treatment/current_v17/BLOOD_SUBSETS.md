# Can the score survive a change in the training sample?

20 December 2026. We noticed these differences in the training metadata while fitting the [blood models](BLOOD_PLAN.md). We have seen training-only summaries and coverage. No outside performance, new drug forecasts or scores in treated wells from this comparison have been checked yet. This is an extra sensitivity test. Keep the primary models and drug lists unchanged.

Only 20 low-density and 20 high-density samples met the original training rule. Use the premenopausal stratum of the same archive as a separate training study. Also train on all 80 women with the same endpoint. Report both outside strata separately. A result specific to one stratum or a change after pooling could reflect biology, sample selection, measurement or noise. These arrays have no usable age or individual matching field.

Use the same genes, sample-wise ranks, training-only preprocessing, hyperparameters, three stratified folds and both seeds. Only use the full size within each new subset. Report all attempts, the direct and compressed versions and the full measured difference. Use the [same outside outcomes](BLOOD_PLAN.md). These runs cannot promote a candidate, select a method or change the decision rule. Matching uses training metadata alone. Fit the principal components and decoder using only the training partition each time.
