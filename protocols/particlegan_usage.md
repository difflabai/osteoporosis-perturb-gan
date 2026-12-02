# ParticleGAN application audit

Defined after the long-run results and inspection of the frozen trainers, before fitting the following changes. Compare on the same training data, development donors, external cohort and energy metric. Both evaluation cohorts have already been inspected. The estimand is the distribution of 32 probe percentile ranks in bulk monocytes given low or high BMD.

## Training comparisons

Cross two application choices. The archived split model fits each BMD group separately with a deterministic 32-row, four-dimensional prior and batches of 16. For the shared model use one generator and critic conditioned explicitly on BMD, 512 learned eight-dimensional particles, and balanced batches of 32 with 16 real donors per condition sampled with replacement. Use 40,000 updates, seeds 11 and 29 and native EMPF 0.10.0 throughout. Each group receives the same number of real observations per critic update as in its separate fit. Sharing, capacity and the conditional EMPF penalty together form one comparison. Their individual contributions would need further tests.

Within each setup, compare a linear output with a bounded sigmoid output transformed back to the same standardized coordinates. Center the sigmoid at the training mean of each probe with unit derivative in standardized coordinates at zero. The two heads have identical trainable parameter counts, initialization and stochastic training streams within each setup. The unbounded split arm already exists at the frozen reference commit.

For the shared arm follow the conditional update in the ALZ microglia application. Pass row-aligned BMD indicators to the generator, critic and penalty. Bind one native EMPF record to the optimizers, loss, prior regularizer and critic. Use the paired data/label batches with the released non-saturating loss, one continuous-domain penalty per update, an explicit generator/prior optimizer step and no added energy loss. The biomedical measurement here is a continuous rank. An RNA count observation model would be inappropriate.

## Readout and decision

Report the 40,000-update network outputs directly. Also evaluate a three-state mixture (20,000, 30,000 and 40,000), followed by optional training-only per-probe mean and SD calibration and projection to valid [0,1] percentile ranks. Use independent fixed random streams for calibration and scoring. Apply the identical postprocessing comparison to the archived VAE and energy MLP. The three available common snapshots and continuous rank calibration adapt the ALZ late-state and bias/dispersion readout to this measurement. Reusing model draws does not increase the number of people.

Primary contrasts are raw bounded versus raw unbounded within each setup, and raw shared bounded versus original split unbounded. For each report per-person paired energy differences and stratified bootstrap intervals with the two seeds averaged per person. Quantify invalid ranks, covariance error, unique generated profiles and correct-versus-swapped BMD scores. Use the shared bounded implementation as the preferred ParticleGAN application if it removes invalid ranks and beats the original on both cohorts. Compare it with the energy MLP under identical readout rules before claiming a neural benchmark win. Keep raw network performance separate from gains due to postprocessing.
