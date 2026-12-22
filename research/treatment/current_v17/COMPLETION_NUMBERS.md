# Who left the study? The numbers behind the report

[What changed for the drugs](COMPLETION.md) · [How to reproduce this](COMPLETION_METHODS.md) · [All trial decisions](completion/review_queue.csv)

Of 25 fixed comparisons, 18 had usable registry counts. Published reports added 2. That left 5 without a comparable answer. A blank entry never counts as zero.

Reason for missing counts | Trials
--- | ---
No separate adverse-event reason | 5

## Where the earlier flags missed a difference

Our earlier flags came from deaths, serious events or a recorded concern. Here we count trials with extra exits attributed to adverse events in the first group. The second set of rows requires even the low end of the 95% interval to reach the cutoff. These are prompts to look closer, including when the difference is uncertain.

Measure per 100 | Cutoff | Reached it | Flagged earlier | Missed
--- | --- | --- | --- | ---
Estimate | 1 | 6 | 3 | 3
Estimate | 2 | 2 | 1 | 1
Estimate | 5 | 1 | 1 | 0
Lower limit | 1 | 1 | 0 | 1
Lower limit | 2 | 0 | 0 | 0
Lower limit | 5 | 0 | 0 | 0

Trial | First drug | Extra exits per 100 (95% interval) | Missing earlier counts
--- | --- | --- | ---
[NCT01343004](https://clinicaltrials.gov/study/NCT01343004?tab=results) | abaloparatide | +4.35 (+1.64 to +7.09) | deaths

These are the comparisons newly flagged at two. A missing earlier count means that part of our rule could not fire. A dash in the last column means both numeric inputs were present. Check the [exact groups and periods](completion/outcomes.csv), [coverage with both inputs](completion/screen.csv), [registry-only comparison](completion/coverage.csv) and [additional sources](completion/published.csv).

## What happened to the original picks?

Each slot keeps the original drug and comparator. We counted it only if the earlier benefit rule passed and the upper limit for extra exits was below the cutoff. A failed benefit test or a lower limit at least as high as the cutoff is a miss. Other cases are unresolved. These checks do not account for all harms.

Selection | Slots | Earlier signals | Both at 1 | Both at 2 | Both at 5 | Unresolved at 2
--- | --- | --- | --- | --- | --- | ---
Formation · measured | 2 | 2 | 0 | 0 | 1 | 2
Breakdown · measured | 2 | 0 | 0 | 0 | 0 | 0
Formation · compressed | 2 | 2 | 0 | 0 | 1 | 2
Breakdown · compressed | 2 | 0 | 0 | 0 | 0 | 0
Formation · ParticleGAN | 2 | 2 | 0 | 0 | 1 | 2
Breakdown · ParticleGAN | 2 | 0 | 0 | 0 | 0 | 0

See [every pick and trial](completion/picks.csv) and [how often two lists choose the same drug in the same trial](completion/overlap.csv).

## Can serious events tell us how many people will leave?

Each method estimates the difference between groups in people leaving per 100. Error is the mean absolute distance from the recorded difference, averaged first within each drug group. Smaller is better. Missed and false calls count trials at two extra exits per 100. A positive error gap favors the comparison method. The ranges resample drug groups with predictions fixed.

The full test held out 7 groups covering 7 trials. 0 trials reached two extra exits per 100. ParticleGAN did not meet the rule for further testing.

Method | Error | Missed | False calls | ParticleGAN error minus this error (95% interval)
--- | --- | --- | --- | ---
ParticleGAN | 1.664 | 0 | 0 | —
Guess zero | 1.513 | 0 | 0 | +0.151 (−0.169 to +0.580)
Nearby measured trials | 1.711 | 0 | 0 | −0.046 (−0.109 to +0.006)
Line through zero | 1.979 | 0 | 0 | −0.315 (−0.780 to +0.007)
Copy serious events | 2.624 | 0 | 0 | −0.960 (−2.414 to +0.166)
Line through generated data | 1.936 | 0 | 0 | −0.272 (−0.752 to +0.091)
ParticleGAN without added noise | 1.580 | 0 | 0 | +0.085 (−0.065 to +0.281)
Break training pairs | 1.552 | 0 | 0 | +0.112 (−0.171 to +0.525)
ParticleGAN seed 22 | 1.662 | 0 | 0 | +0.002 (−0.005 to +0.009)
ParticleGAN seed 251 | 1.666 | 0 | 0 | −0.002 (−0.009 to +0.005)
ParticleGAN at 750 steps | 1.674 | 0 | 0 | −0.009 (−0.028 to +0.004)
ParticleGAN at 1,500 steps | 1.678 | 0 | 0 | −0.014 (−0.024 to −0.004)

Test | Trials | Groups | ParticleGAN error | Lowest comparison error | Comparison
--- | --- | --- | --- | --- | ---
Half of training groups | 7 | 7 | 2.444 | 1.513 | Guess zero
All training groups | 7 | 7 | 1.664 | 1.513 | Guess zero
Closer match in periods | 3 | 3 | 2.648 | 2.621 | Guess zero
Other periods | 4 | 4 | 0.926 | 0.682 | Guess zero
Inside training range | 6 | 6 | 1.615 | 1.511 | Guess zero
Outside training range | 1 | 1 | 1.962 | 1.522 | Guess zero

The last four rows, where present, are subsets of the full test using the same predictions. Fewer than five drug groups gives too little information to judge performance. No observed large differences means we could not test the ability to catch them. See [the inputs](completion/pairs.csv), [estimates for each trial](completion/graded.csv), [all errors](completion/errors.csv) and [the effect of omitting each group from scoring](completion/omission.csv).

## Does matching group size help?

We also scored the same saved estimates where the serious-event and starting counts match in both groups. Equal numbers can still refer to different people or observation periods. This is an exploratory check made after inspecting the results.

Comparison | Trials | Groups | ParticleGAN error | Lowest comparison error | Comparison method | ParticleGAN misses
--- | --- | --- | --- | --- | --- | ---
All | 7 | 7 | 1.664 | 1.513 | Guess zero | None to test
Same group sizes | 4 | 4 | 0.926 | 0.682 | Guess zero | None to test
Different sizes | 3 | 3 | 2.648 | 2.621 | Guess zero | None to test

[Group sizes and results for every method](completion/group_sizes.csv) · [Source counts](completion/outcomes.csv)

## Additional reports checked separately

These cases were already known when we tested the saved models. Their measured totals count in the trial review above. They never enter training or the main model score. All columns after the drug show differences per 100.

Trial | Drug | Serious events | Observed exits | ParticleGAN | Line | Nearby trials
--- | --- | --- | --- | --- | --- | ---
[NCT01343004](https://clinicaltrials.gov/study/NCT01343004?tab=results) | abaloparatide | −1.24 | +4.35 | −1.25 | −0.48 | −1.37
[NCT01575834](https://clinicaltrials.gov/study/NCT01575834?tab=results) | romosozumab | +0.83 | 0 | +0.47 | +0.03 | +0.55

See the [additional test plan](COMPLETION_ADDITIONS.md), [published counts and time periods](completion/published.csv) and [estimates by split](completion/extra_predictions.csv).
