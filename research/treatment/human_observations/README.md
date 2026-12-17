# Did better blood data help us compare more medicines?

**Five of six later blood measurements let us check vismodegib. It fell short every time we could check.** One study followed three groups across two periods. Five readings of free drug in blood covered the same two lab tests. Both ways of scoring the gene change fell short. The sixth blood reading was too low to compare.

![Five of six later blood measurements let us check vismodegib. It fell short all five times.](../../../docs/exposure.svg)

[How we checked the measurements](SAMPLES.md) · [Check a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#exposure) · [Every result](summary.csv)

Tepotinib shows why this matters. Its earlier blood estimate covered two test levels. All three new group estimates were too low. We need lower tests to compare those groups.

## What did this let us compare?

**We recovered a result for one medicine under specific conditions.** Of 32 medicines with missing or uncertain blood data, 30 had two gene readings somewhere in the lab series. Only vismodegib gained matching free peaks in this review. No first-use estimate covered a pair. Five of six later estimates covered it. Both tests in that pair had readings from at least two plates.

The same groups were followed over time. We do not have independent replications for each peak. The [earlier range](../parent_levels/current.csv) and some of the new groups still allow too little drug for two readings. Vismodegib stays unresolved overall. [All six later checks and the single-use results](vismodegib.csv) · [Ranges](groups.csv)

## What if the blood level was higher?

For **157 of 161 previously assessable medicines**, both ways of scoring the disease pattern still missed at least one check at every larger blood estimate. We can reach that conclusion even when all we know is a minimum. It assumes that minimum is correct and uses the old rule for picking two lab levels. It says nothing about unmeasured levels, other cell types or preventing fractures.

The four exceptions were azacitidine, decitabine, duvelisib and lapatinib. Duvelisib would still need a growth check. The others would need stronger evidence for drug levels in people. Azacitidine was already sensitive to the study used.

If we could use *any* tested pair separated by at least a factor of two, **154** still fell short throughout. Using the [revised estimates](../active_parent/README.md) and the original pair rule gave **156 of 160**. A different study with a *lower* peak can still make a pair impossible to check. Crizotinib fit the lab tests in just three of six groups. All three fell short. The other three had too little free drug to check.

## Across the whole list

We searched all 593 distinct medicines in the three projects. We found 50 group summaries for 10 medicines in this project in the [blood comparison](SAMPLES.md). Of those summaries, 14 covered two lab readings for 5 medicines. Every comparison fell short. There were at least two lab plates at each level for 12 of those comparisons. A drug can have several groups, times and studies. These are repeated checks of the same data.

[Blood sources and exclusions](SAMPLES.md) · [Other assumptions](ranges.csv) · [All higher levels](limits.csv) · [How to verify](REPLAY.md) · [Original decisions](../parent_levels/current.csv)
