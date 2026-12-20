# Can a second lab tell us which drugs to pursue?

**The bone panel helped tell drugs apart in blood.** In a test on 128 drugs, ParticleGAN’s search matched the right drug over a rival 55.8% of the time. A simpler rule got 57%. The two labs disagreed on which drugs moved the blood pattern away from low bone density.

The useful finding is that **real blood measurements carry information across labs**. Guessing the right name is only the first step. We also asked whether the labs agreed on which drugs moved gene activity away from the pattern associated with low bone density. One lab’s higher scores tended to be lower in the other lab. We have **no new treatment lead** from this test.

![On 128 drugs the search scored 55.8% and the best simpler rule 57%. On 14 drugs, using blood measurements from another study scored 70.3%. A guess scores 50%.](../../../docs/spin.svg)

## What did the search learn?

We trained on **86 drugs** measured in an earlier blood study, keeping every family related to the new study out. For each drug we compared 16 ways to predict its effect. We asked [ParticleGAN 0.19.0](https://github.com/HyperGAN/ParticleGAN/releases/tag/v0.19.0) for better combinations of those predictions. After fixing our choices, we opened the second lab’s measurements. For each sample, could we pick the right drug over one rival? We averaged across all possible rivals. Half right means guessing.

| Method | Training comparison | Second lab, same 128 drugs |
| --- | ---: | ---: |
| ParticleGAN search | 65.96% | 55.76% |
| Best starting choice | 65.91% | 55.57% |
| Generated choices only | 65.96% | 55.76% |
| Small random changes | 66.12% | 56.55% |
| Simple fitted weights | 66.30% | 55.86% |
| ParticleGAN blood profile with CellGemma, directly measured genes | 47.71% | 51.08% |
| Same pair with more genes | 53.45% | 52.78% |

Both fits improved the score on the first study by a small amount. The combined weights put 9.9% on the two ParticleGAN blood predictions. Even on the training comparison, the simpler fitted weights did better. Adjusting each gene by its usual variation in LINCS on the smaller panel worked best on new drugs.

* **Accuracy on new drugs** was 55.76% (95% interval 50.2% to 61.2%). Against all 127 alternatives at once the right drug came first 5 times out of 128. Guessing would give about one such match. The two accuracy questions have different baselines.
* **Compared with the strongest simpler rule**, the difference was −1.24 percentage points (paired 95% interval −6.27 to −0.33). The best rule here is the highest observed comparator on this set. It would need fresh data before use.
* **In the same batch**, 125 drugs had eligible rivals. We got 55.3% right over one rival. Shuffling drug labels within nine batches gave P = 0.026. This met our rule for recognizing a drug, but the search added no advantage.
* With **more cells required**, the score was 55.6% on 119 drugs. Using resting cells gave 56.1% on 65. Each uses a different subset. All checks are in the [score table](spin/scores.csv).

## A test with real measurements at both ends

For 14 of those 128 drugs we could replace the predictions with measurements from three donors in the first lab. On those same 14 drugs the model search scored **58.2%**. The actual blood measurements scored **70.3%** (family interval 52.7% to 89.7%). 3 of 14 came first against all the other drugs. This subset is small and selected for coverage.

We checked this apparent strength **after seeing the result**. Removing any three drugs left at least 60.0% correct against a rival. Only 12 drugs had rivals from the same batch, in groups of nine and three. Comparing those separately gave 80.2%. Of 2,177,280 possible within-batch labelings, 2,305 scored as well or better. That narrows the explanation. It cannot make up for missing dose and donor information. See the [checks](spin/overlap_checks.csv) and [exact count](spin/overlap.json).

## Does the order we care about carry over?

We went back to the two blood studies. For this question we could add two drugs without the required LINCS data. We ordered all **16** by how strongly their RNA changes opposed the difference between groups in [GSE56815](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE56815). Positive correlation means the labs tend to put the same drugs first. Zero means little agreement. We repeated the calculation within batches on the 12 eligible drugs.

| Reference in the first lab | Rank correlation | Within batch | One-sided shuffle P |
| --- | ---: | ---: | ---: |
| Each donor’s own control, main test | −0.109 | −0.500 | 0.9417 |
| Control average for the plate | −0.415 | −0.300 | 0.8233 |
| ParticleGAN disease pattern, own control | −0.176 | −0.525 | 0.9517 |

Only ruxolitinib pointed the desired way for all three people with both controls. It pointed the other way in both checks in the second lab. No drug cleared even the sign check in both labs.

These are [sign checks](spin/direction_drugs.csv) using all shared genes. Each split of the second lab’s controls reuses the same drug wells. Only [the original screen](BLOOD_DRUGS.md) requires a change above noise and adequate cell share. A bone result would still need relevant exposure, preserved cell function and a link to fracture risk. See the [exposure estimates](blood/second/exposure.csv).

We also checked each of the 16 individual forecasting methods across the **128** drugs, with each prediction and observation on the same genes. **None passed.** The strongest within-batch P with the primary disease pattern was 0.0052. We required 0.05 divided by 16 (0.003125), positive agreement after dropping any family and matching direction with each half of the controls. [All results](spin/direction.csv) · [Decision checks](spin/direction_checks.csv) · [Predictions](spin/direction_forecasts.csv.gz).

<details>
<summary>Study design, sources and replay</summary>

**One external dataset across all three projects.** Each project tests a different gene panel on the same drugs and wells. These are not independent replications. The clinical value of the underlying blood pattern is itself [uncertain](BLOOD.md). A drug could be easy to recognize because of stress or other changes that would be undesirable.

* Our [identity plan](SPIN_PLAN.md) was [committed](https://github.com/difflabai/osteoporosis-perturb-gan/commit/500caa510c0341c15303ce664fe72769c73a19af) before looking at external RNA. We fixed the [weights](https://github.com/difflabai/osteoporosis-perturb-gan/commit/a2c0134e0aaa65c8a8c8445252218d1a51d54379), [numerical rules](SPIN_SCORING.md) and [predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/b0f2760e63dfd49ad35a73667ed3fa64f09cc7e9) before scoring. We planned the exploratory [direction follow-up](https://github.com/difflabai/osteoporosis-perturb-gan/commit/9f9eccce157e24445d250fb409904d3d1ba541fa) after the recognition result and before scoring disease direction. Prior studies are public. Model pretraining overlap is possible.
* During review we replaced a pattern for matching salt names with a list of suffixes. This changed the source fingerprints. We checked the 503 names, selected compounds, prompts and forecasts against the original lock. No predictions or scores changed.
* Source data from Jiang, Chen and Thomson, [drug profiling raw counts, CaltechDATA](https://data.caltech.edu/records/2cjss-wgh69), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We summed counts in myeloid cells and calculated comparisons by drug. [Study](https://pubmed.ncbi.nlm.nih.gov/42127893/) · [GEO](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE327727). Across ten batches we used the authors’ labels for 912 wells, including 130 controls. Of [503 names](spin/names.csv), 174 agreed on one structure in two catalogs, 166 had an eligible stimulated measurement, and 128 across 101 linked families had matching LINCS data. This is a name match. The raw counts don’t certify structures, individual concentrations or donor identities.
* [131 wells and 26,394 cells](spin/samples.csv) contributed to the primary result. We pooled controls by batch and stimulation, then weighted drug wells equally. We aligned 7,493 [genes](spin/panel.csv), including 776 measured directly in LINCS. The extended panel also contains inferred LINCS values. [OP3](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE279945) used 1 µM for 24 hours. We selected [2,928 LINCS profiles](spin/levels.csv.gz) at 0.8–1.25 µM and 24 hours. The second blood study also used 24 hours. Its concentration could differ. We can’t infer how many independent people it represents.
* For the [training selection](spin/weights.csv) we fit transforms on other compound families. With 28, 56 and 86 drugs the best retained search scores were 61.19%, 63.30% and 65.96%. Those scores selected the weights. Only the external scores test their transfer. We sent the top 24 of 256 starting combinations to two [Unified v21](LABELS.md) fits per size, 1,200 steps each. [Both seeds](spin/search.csv) and [raw proposals](spin/search) are retained. We also evaluated random and local proposals and nonnegative least squares. No weights changed after opening the external data.
* We ran 516 [CellGemma prompts](spin/forecast.json), including matched blanks, using [separate passes](BLOOD_INFERENCE.md). We give tied drug pairs half credit. Intervals use 5,000 resamples of drug families with predictions and alternatives fixed, choosing the strongest rival anew on each resample. Identity tests used 999 shuffles plus the observed assignment. Direction used 9,999. See [pairwise wins](spin/by_drug.csv.gz), [top credit](spin/top.csv.gz), [paired differences](spin/gains.csv) and the [identity decision](spin/decision.json).
* Start with the [blood drug setup](BLOOD_DRUGS.md), using its external cache as `BLOOD_CACHE`. Set `TARGETS` to Open Targets 26.09. Place `drug_profiling_raw_counts.h5ad` from CaltechDATA in a private directory `XTRA` outside the repository. Run the commands below from here. Add `--extract` on the first run of both `spin_extract.py` and `spin_observe.py`. For a fresh GPU replay use `--refit --check` with training and replace `--inspect` with `--check` in inference on matching hardware.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -Bu -m unittest test_spin
python -Bu spin_screen.py "$XTRA" --check
python -Bu spin_extract.py "$XTRA" --check
python -Bu spin_train.py "$BLOOD_CACHE" --check
python -Bu spin_infer.py "$GEMMA" --inspect
python -Bu spin_predict.py "$BLOOD_CACHE" "$XTRA" --check
python -Bu spin_observe.py "$XTRA" --check
python -Bu spin_score.py "$BLOOD_CACHE" "$XTRA" --check
python -Bu spin_stress.py "$BLOOD_CACHE" "$XTRA" --check
python -Bu spin_direction.py "$BLOOD_CACHE" "$XTRA" --check
python -B spin_chart.py --check
```

</details>
