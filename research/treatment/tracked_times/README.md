# What did an early reading miss in the Osteoporosis search?

**5 of 132 medicines showed a warning at two drug levels that the early test missed.** We used two concentrations within our earlier estimate of what could reach blood. The warning had to appear in the same sample and test at 32 and 40 hours after being absent at eight and 16 hours.

![Bortezomib, change in membrane damage signal in liver cells at five time points. The final two readings crossed the warning line.](../../../docs/later-check.svg)

**Bortezomib looked clear at 24 hours too. The warning appeared at both later times in liver cells. It repeated at a second concentration, where another test also changed.** These readings add a reason to set bortezomib aside. They do not measure bone strength. The chart shows one sample with one observation per time and concentration. Its quality check came from a related sample. These readings can be affected by the test itself. They cannot tell us that someone taking the drug would be harmed.

[See the 5 medicines with delayed warnings](https://difflabai.github.io/osteoporosis-perturb-gan/#clocknew) · [View all 132 comparisons](https://difflabai.github.io/osteoporosis-perturb-gan/#clockpair) · [Chart values](examples.csv)

## Did we close any gaps?

We recovered a time series at two levels for **168 medicines**. After the blood check, 132 still had two usable levels. **40 of those lacked enough results to decide in our original screen.** We can now check for a late problem with their cells. We still need the missing treatment evidence. Different samples disagreed on edaravone and niacin. The signal for docetaxel repeated at three levels under the updated blood estimate, all on one sample.

**Azacitidine still has conflicting growth evidence. This series raised no sustained warning for it. That cannot resolve the earlier disagreement or show it prevents fractures.**

None of five plans had a pair near the proposed levels. Widening the tolerance to a factor of two gave one reading near the higher colchicine level. It flagged at 32 and 40 hours but didn’t repeat at another nearby concentration.

## How much do we gain by waiting?

We tested predictions on 282 held medicines across all three searches. Combining the eight- and 16-hour readings lowered average squared error by 13–22% against using the 16-hour reading alone. Using the actual 24-hour measurement lowered it by 53–70%. Within our blood estimates the reductions were 6–8% and 46–61%. Neither final ParticleGAN model improved on the early readings.

[Medicine by medicine](medicines.csv) · [Remaining proposals](plans.csv) · [What repeated across samples?](RESULTS.md) · [Check the model comparison](MODELS.md) · [Data and methods](REPLAY.md) · [Return to the decision](../../../README.md)
