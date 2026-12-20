# Which bone signals would we check again?

**The first reading found 16 hits in 20. ParticleGAN found 15, including 13 with growth warnings.** Pralatrexate was the only signal that held up at a concentration within our blood exposure limit. Growth dropped sharply in a separate test.

![Bone repeat RNA hits in 20 choices. First reading 16, ParticleGAN 15 and fresh mixtures 14.](../../../docs/retest-picks.svg)

## What does this change for treatment?

**Pralatrexate is a reason to check growth first.** It scored 0.136 and 0.142 on separate plates at 3.33 µM. At 2.5 µM the median growth measure in another panel was 21% of control. [Two further screens](more_levels/external.csv) at 1 µM also gave low results. We saw repeat signals at lower levels in the [broader concentration check](PLATES.md). They did not resolve the growth concern.

A useful follow-up would show reduced resorption while preserving formation and cell health at a plausible active concentration in independent human donors. Neither the gene response nor a lower cell count establishes stronger bones or fewer fractures.

[Other concentrations for the consistent signals](retest/other_amounts.csv) · [Every compound, including missing results](retest/observed.csv.gz) · [The separate two-concentration decision](PLATES.md)

## Where do the candidates drop out?

We gave each compound one chance at a repeat measurement. We used the highest repeated concentration at or below the estimated free blood peak when available, otherwise the highest repeated concentration up to 10 µM. 86 were above the limit and 454 lacked a usable estimate. This larger set includes research compounds. Extra plates do not add patients or establish that a compound is available as a medicine.

| What we required | All concentrations chosen | Within the blood limit |
| --- | ---: | ---: |
| One compound, at least two plates | 733 | 193 |
| Follow-up RNA signal | 25 | 1 |
| First plate passed too | 13 | 1 |
| Every individual plate passed as well | 12 | 1 |
| Plus the blood limit and a clear growth check | 0 | 0 |

**An extra way to check low growth.** We found [cell counts from images](retest/count_check.csv.gz) for 525 compounds at a concentration within a factor of two. For 365 the older growth reading was missing. Of those, 47 raised a warning. Restricting those gaps to concentrations within 1% left **225 comparisons with 36 warnings**. We required at least two plates, a median count below 80% of the solvent control and a majority below 80%. The images are of A549 cells at 48 hours. Low numbers can mean slower growth or loss of cells. An unremarkable count cannot establish safety. We kept this [additional check](RETEST_COUNTS.md) separate and left all predictions fixed.

## How well did we choose twenty retests?

We asked which first measurements in THP1 cells against the [change during maturation of bone-resorbing cells](LABELS.md) would predict a signal on other plates at 24 hours. We looked for a change in gene activity opposite the reference pattern. A hit requires the score of the average follow-up profile to exceed [about 0.12471](repeated/cutoffs.csv). The first reading need not pass for us to request a repeat. This is a retrospective test on previously studied data.

| How we chose | Later hits in 20 |
| --- | ---: |
| Random choices, expected | 0.68 |
| First reading alone | 16 |
| Generated profile alone | 15 |
| First reading with solvent removed | 16 |
| Best starting mixture | 14 |
| Fresh random mixtures | 14 |
| Local changes to starting mixtures | 15 |
| ParticleGAN, count hits first | 15 |
| ParticleGAN, optimize overall ordering | 15 |
| ParticleGAN, optimize precision across the list | 15 |
| ParticleGAN without the ten full RNA inputs | 15 |
| ParticleGAN without the generated score | 14 |
| Always use the ParticleGAN proposal | 15 |

With five picks per group, ParticleGAN found 5, 3, 4 and 3 hits. 13 passed twice and 12 held on every plate. Of the 15 later hits, 13 carried a growth warning. Ten of those also showed low cell numbers on images. The two training seeds found 15 and 15 hits separately. A proposal displaced the starting choice in 4 of eight full-data fits. All 56 runs across training sizes and variants reached 1,200 steps.

**Data check.** Using a quarter, half and all training families gave 11, 13 and 15 hits. Given a hit and a miss in different families in the same group, the model put the hit first 91.5%, 96.8% and 96.8% of the time. There is enough information to rank plate responses well. The simpler first reading still bought one more hit. The larger problem is that a strong gene response often came with low growth.

**How much could the answer move?** The full model ordered 96.8% of such pairs correctly. The 95% ranges were 91.2–99.6% by family and 92.7–99.5% by series. Its margin over the first reading ranged from −0.02 to +2.08 percentage points by family and +0.02 to +1.61 by series. The gain in hits ranged from −3 to +2 by family. Mean within-group rank correlation with the numerical result was 0.39. We resampled 2,000 times for each type of group and chose five again with predictions fixed. This leaves out variability in training. The [predefined test for a win](RETEST_PLAN.md) required two extra hits, gains for both seeds and a positive lower bound for ordering by both resamplings against each benchmark. [It did not pass](retest/decision.json).

[All methods and ranges](retest/summary.csv) · [Each group](retest/held_groups.csv) · [Every pick](retest/selected.csv.gz) · [Weights](retest/weights.csv) · [Model runs](retest/training.csv)

## How we separated data from implementation

1. **Hold out new experiments and drug families.** We kept 1,668 compound and plate measurements across 27 experimental series and 534 chemical families. We excluded [65 compounds](retest/excluded.csv) lacking a verified structure. For each of four test groups we excluded all its series and all its chemical families from training. We repeated those exclusions during training. A plate in the same series can share conditions with the first, so this tests repeatability within the study. Plate order follows a fixed hash. Follow-up here refers to a separate plate, regardless of time.
2. **Use all 978 measured genes.** Ten predictors use the full first profile. The remaining six use the direct, compressed, generated and solvent-adjusted readings, chemistry, and a fit using concentration and first score. The shared donor profiles are fixed. Each method ranks a known list. We use the other queries' scores to calculate percentiles without revealing their outcomes. No method sees a held family's later measurements in fitting.
3. **Make the search compete.** We ran ParticleGAN 0.19.0 Unified v21. We ranked 64 mixtures of the 16 inputs in training, learned from the best 24 and tried 24 new proposals per seed. Each must beat the starting winner on training data to replace it. We averaged the retained weights for seeds 22 and 251. Fresh and local mixtures got the same budget.
4. **Check the code with a known answer.** In a [shared artificial test](retest/synthetic.csv), an exact rule found 20 hits, the learned choice found 13 and averaging the 24 examples found 15. Shuffling training labels alone left four hits and the input scores still carry the planted pattern in the test set. With the test labels independently [shuffled 1,024 times](retest/synthetic_null.csv), the learned choice averaged 1.99 hits and 50.1% correct ordering. This checks the scoring code. All three projects reuse this one artificial example.

[Study locked](https://github.com/difflabai/osteoporosis-perturb-gan/commit/80c6c4ecd06b4ee1f5830f1ad8d700af274432e0) · [Input record](https://github.com/difflabai/osteoporosis-perturb-gan/commit/090edb1d2287f39b4cc40d3271966047f86a9e5c) · [Picks before evaluation](https://github.com/difflabai/osteoporosis-perturb-gan/commit/dc40c0ee634227f510deb2e94f74b2b783b67bc4) · [Results](https://github.com/difflabai/osteoporosis-perturb-gan/commit/a809258d75abddd4292018e29b6c80b80b8d6f6f) · [Additional count plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/975fbb6e1dd86f5bcbd1bb4672963c0a9bdbcf4a)

## Reproduce the comparison

Use the [project environment](../README.md). Set LUNG, BONE and NEURON to the three checkouts. Run from this directory. For the full replay set LINCS to the [LINCS dictionary folder](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/lincs/REPLAY.md), IM to the [image archive](../image_counts/REPLAY.md), LISTED and WIDE to the [original](../individual_wells/REPLAY.md) and [additional](../wider_plates/REPLAY.md) well caches and XR to a private working directory. The first block runs from tracked inputs.

```bash
export PYTHONPATH="..:../trial_effects:$LUNG/research/treatment:$LUNG/research/treatment/trial_effects"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B retest_control.py --check
python -B retest_null.py --check
python -B retest_chart.py --check
python -B -m unittest test_retest

python -B retest_roster.py "$LINCS/compoundinfo_beta.txt" --check
python -B retest_reads.py "$LISTED" "$WIDE" "$XR"
python -B retest_reads.py "$LISTED" "$WIDE" "$XR" --check
python -B retest_fit.py "$XR" --check
python -B retest_eval.py "$XR" --check
python -B retest_counts.py --check
```

For a fresh model comparison, add `--refit` to both the fit and artificial control checks. Each verifies its saved proposals.
