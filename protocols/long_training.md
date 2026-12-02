# Extended training and neural comparisons

Frozen before fitting the long runs. The earlier 300-update BMD experiment supplies a starting point for a duration study. The clinical aim is to identify a useful model for treatment research. The endpoints available here are RNA profile fidelity and BMD-group discrimination.

## Generative models

Use three trained neural generators. (1) ParticleGAN 0.10.0 with the same native EMPF recipe and architecture as the pilot, using a new 40,000-update schedule from initialization. (2) A variational autoencoder with a four-dimensional Gaussian latent, a 32-unit tanh encoder and decoder, and learned diagonal observation variance fitted by the Gaussian ELBO. (3) An implicit generator with the same 4–32–32 tanh MLP as the ParticleGAN generator, trained directly on the energy score with two independent noise draws per real training profile. The last two models use Adam with learning rate 0.001. None of the networks use early stopping. The update budget matches across families, while the work performed per update differs.

Use the pilot's identical training and held-out people, 32 selected probes, per-probe center and scale, high/low BMD groups, batch size 16 and seeds 11 and 29. Keep each training stratum at 32 people. For each family fit four models from scratch, with saved checkpoints at 300, 1000, 5000, 10000, 20000, 30000 and 40000 updates. Evaluate fixed 512-sample draws on the 16 development holdout subjects and on training subjects at each checkpoint. Use independent fixed evaluation RNG so scoring does not consume the training stream.

The primary comparison is paired per-person energy score at 40,000 updates with lower scores better. Report differences from the 300-update checkpoint on the same schedule, late change from 20,000 to 40,000, each seed and BMD group, the fraction of generated rank coordinates outside [0,1], and mean and variance error. The previously inspected development holdout cannot establish external performance. Score the fixed final fits on the 26 GSE7158 participants, ranking that array over the exact GPL96 discovery probe universe before applying the frozen 32-probe transform. Use the person's observed BMD group to choose the generator. Examine group-blind and wrong-group interpretations with caution. Report any reversal between cohorts. Treat seeds as repeated fits, not people. Bootstrap paired person differences within BMD stratum (5,000 draws) after averaging seeds. The intervals describe test-subject variation conditional on these fits.

## Supervised duration checks

For the four-day osteoclast trajectory in GSE246769, extend the original 12-hidden-unit tanh network from 100 to 20,000 full-batch updates in each held-out-donor fold. Compare against a trained single-layer neural network with the same four day inputs, gene panel and loss. Evaluate at 100, 1000, 5000, 10000 and 20000. Use the original seeds and average errors within donor before aggregating.

For BMD classification, compare two fitted feed-forward neural classifiers on identical training-only selected and scaled features. Retain the original eight-unit tanh network with its convergence-based L-BFGS solver and extend the iteration ceiling from 1,000 to 10,000. Record actual iteration counts, termination and training objective. Compare with a two-hidden-layer tanh network (16, 8), identical solver and penalty. Score the three-seed ensemble in the same five donor folds and on the same 26-person external cohort. Keep external scores out of tuning.

The drug screen used frozen CellGemma inference. These cohorts have no drug-treated RNA or resorption labels for supervised estimation of drug response. A duration result on these networks cannot establish drug efficacy.
