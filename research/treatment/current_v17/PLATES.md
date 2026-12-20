# Did more measurements give us a bone treatment lead?

**No. We found enough repeat measurements for 161 drugs, up from 120.** Only pralatrexate consistently changed gene activity at two plausible concentrations. Other tests showed much less cell growth. We wouldn’t move it forward.

![Of 161 drugs, only pralatrexate passed the gene check at two levels. None passed growth too.](../../../docs/repeat-levels.svg)

## Which results deserve a closer look?

| Drug | What looked interesting | Why we stopped |
| --- | --- | --- |
| Pralatrexate at 1.11 and 3.33 µM | Both average scores and every plate passed, including after solvent adjustment. | The growth reading nearest the upper level was only 21% of control. |
| Pralatrexate at 0.370 and 1.11 µM | Both lower levels also passed the gene test. | One PRISM reading at 0.625 µM would have to count twice. Two other screens raised warnings. |
| The other 160 compounds | We checked all available repeated pairs in range. | None cleared even the average gene test at two qualifying levels. |

The third combination, 0.370 and 3.33 µM, also includes the upper growth warning. In [two NCI screens](more_levels/external.csv) at 1 µM, the median treated readings were 21.4% and 52.4% of control across 57 and 60 cell lines. The older PRISM reading at 0.625 µM was 85.6%. One clear reading does not settle this disagreement. [The prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9f3d9c4d-9386-4451-b712-0fbdc5478d8f) also describes serious harms.

The next useful result would show less bone breakdown without reducing viable cells or bone formation. We would need measured unbound exposure in the relevant tissue, then evidence of fewer fractures with tolerable harms.

[Every selected pair](more_levels/chosen.csv) · [All alternatives](more_levels/every.csv.gz) · [Growth measurements](more_levels/external.csv) · [How often each check passed](more_levels/coverage.csv)

## What did we recover?

The first rule picked the two highest sufficiently different levels within a drug’s estimated free blood concentration. It did that **before** checking for repeats. A single reading at the higher level could prevent a comparison even if two lower levels had plenty of measurements.

We checked for repeats first in a [second analysis](MORE_LEVELS_PLAN.md). Using only the level, blood estimate and plate count, we kept the highest repeated level and the highest repeated level at most half that high. We preserved every original pair with enough measurements. That recovered **41 more drugs** for comparison. This was a check on existing data after seeing earlier results. We didn’t create new samples.

| Question | Count |
| --- | ---: |
| Drugs with two in-range levels before requiring repeats | 225 |
| Original pairs with repeat readings at both levels | 120 |
| Drugs with at least one in-range repeated level | 200 |
| Drugs with two qualifying levels after checking for repeats first | **161** |
| Passed both gene averages on that selected pair | 1 |
| Also passed on every plate and after solvent adjustment | 1 |
| Also cleared the growth check | **0** |

**What if we tried every available pair?** The chart at the top allows a drug to succeed on *any* pair. We found 795 in-range drug and concentration combinations with repeats among 200 drugs. From those we could make 1,757 pairs across 161 drugs. One drug passed both averages. One passed every plate and solvent adjustment. No drug passed growth too. These comparisons overlap. Each drug counts once, even if many combinations succeed.

**How much is missing?** We had nearby growth measurements for both selected levels for 55 of 161 drugs. We required two distinct readings at or above 80% of control. 37 passed that check and 11 also had support from another screen. Allowing any pair raised those counts to 51 and 23. That is a coverage result, not a safety guarantee. Most growth data come from cancer cell lines. We used [PRISM](../wider_plates/PLAN.md) first and cross-checked [NCI and CTRP](../growth_panels/PLAN.md) and [Sanger GDSC](../growth_transfer/PLAN.md). We retained conflicting measurements and unknown values.

The blood estimates are screening limits. They don’t tell us the sustained unbound concentration in tissue or the free fraction in each lab. We kept the [parent identity and exposure rules](REPEAT_PLAN.md). We included research compounds and drugs outside the original product lists. The larger counts on this page do not replace the [original medicine decisions](../../../README.md).

## Does ParticleGAN help choose the next lab measurement?

**At one level we could test many more compounds.** The model and the direct average each found 10 repeat signals in ten. We still need to know whether the drug can reach that level and keep cells healthy.

We applied the [change as human bone-resorbing cells matured](LABELS.md) from day 0 to day 9, with five and eight donors respectively to 24-hour drug measurements in THP1 cells. We compared the average directly, the same compression without a generator, our [ParticleGAN 0.19.0 Unified v21 model](LABELS.md) and an equal mix. All used the same 975 genes. A larger score means gene activity shifted farther away from the reference disease or maturation pattern. Each drug got one chance at its highest repeated level up to 10 µM, even if it exceeded the exposure estimate.

Of 798 compounds, 32 passed the direct threshold on the remaining plates. Ten at random would find about 0.4. The top tenth includes 80 compounds. A rank correlation of 1 means the order repeats exactly, 0 means no consistent ordering.

| First-plate method | Hits in 10 | Hits in top tenth | Rank correlation | 95% range |
| --- | ---: | ---: | ---: | ---: |
| Direct average | 10 | 29 | 0.440 | 0.375–0.504 |
| Compressed average | 10 | 29 | 0.441 | 0.375–0.505 |
| ParticleGAN 0.19.0 | 10 | 29 | 0.441 | 0.376–0.506 |
| Direct + ParticleGAN | 10 | 29 | 0.441 | 0.376–0.505 |

The change in rank correlation for ParticleGAN versus the direct average was +0.001 (−0.002 to +0.005). We used 2,000 paired resamples of chemical groups, keeping the rankings fixed before resampling. The target is the direct score, which can favor the direct method. [Different targets and other thresholds](repeated/agreement.csv) are reported separately.

All ten ParticleGAN choices repeated, but nine showed low growth in a separate screen. The other, resiquimod, had no confirmed free exposure covering the chosen 10 µM here. None of the ten was within our free blood limits. A rule can find reproducible changes while selecting unsuitable treatments.

To avoid comparing a drug on an easy plate with one on a hard plate we also compared compounds at the same level on the same plates. Across 10,598 such comparisons in 59 groups (726 compounds), ParticleGAN got 63.7% of the order right, the direct average 63.0%. Each group’s weight was its number of compounds. Guessing gets 50%. The pairs reuse compounds. [Matched results](repeated/same_summary.csv) · [Every first choice](repeated/leaders.csv) · [Missing data and checks](repeated/support.csv)

## What if we haven’t measured the drug yet?

We gave [Google’s CellGemma](https://huggingface.co/google/cellgemma-e4b) the drug, exact chemical structure, concentration and starting cell patterns, including one from ParticleGAN. We used its probabilities for the first predicted gene going up or down, subtracting a blank. We scored the weaker of the two responses. An exact match here identifies a structure in the screen. It does not guarantee an available formulation or rule out overlap with CellGemma’s training data.

| Same drugs and concentrations | Drugs | Later positives | ParticleGAN on first plates, hits in 10 | CellGemma with ParticleGAN, hits in 10 |
| --- | ---: | ---: | ---: | ---: |
| [Original repeated pairs](repeated/cell_agreement.csv) | 120 | 1 | 1 | 0 |
| [After checking coverage first](more_levels/performance.csv) | 161 | 1 | 1 | 0 |

Here a hit only requires the direct score to clear the threshold at both levels on the other plates. It can fail the original plate or a growth check. The rank correlations after recovery were 0.344 (0.195 to 0.484) using first measurements and −0.112 (−0.267 to 0.044) with CellGemma.

All three versions of the first measured score put pralatrexate first. CellGemma with ParticleGAN placed it 35th in the original set and 46th in the expanded set. None of the 41 added pairs reached the later-plate threshold. No selected levels shared a plate across concentrations. [Every rank](more_levels/review.csv) · [All concentrations](more_levels/recovered.csv)

## Verify the numbers

We started with 10,653 drug and concentration combinations. After withholding development drugs and unresolved identities we had 8,611 combinations for 1,041 drugs, covering 15,532 drug, level and plate readings. The same physical plate can appear for several drugs. We used the same detection checks and hash order for every rule. First and later describe the split, not calendar order. Plates can share a cell line and lab. No extra patient or donor is implied.

We fixed the [thresholds](repeated/cutoffs.csv) on separate compounds. The original analysis has a [plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/e1b0a656160cb99b08a715a016e52ecbd7a538a3), [first-plate predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/22d0882cfe88207f05dca8f8c37c99cd41691ea6), [CellGemma outputs](https://github.com/difflabai/osteoporosis-perturb-gan/commit/b3fe36e8e7d6f88c061a8f2747f5770103557e1c) and [results](https://github.com/difflabai/osteoporosis-perturb-gan/commit/7e4dc90a3e397f5a18448ab9f6b7401969f9614c). The later [coverage plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/89c7f821045b845c1396c8cbe1f09c7bb8b28aa7) precedes the [recovered roster](https://github.com/difflabai/osteoporosis-perturb-gan/commit/243f591c6921c366a5659a9b163de4dd4bb16bd7), [plate checks](https://github.com/difflabai/osteoporosis-perturb-gan/commit/f2d0d916c7ea9b74fb83a9d2e9c66b6c82d34d1a) and [additional model outputs](https://github.com/difflabai/osteoporosis-perturb-gan/commit/60c05f88ffb86f07dcd60b7d62674062135d18e6). It is a sensitivity analysis, with the earlier results known.

Use the [project environment](../README.md) and set LUNG, BONE and NEURON to the three checkouts. For a full data replay, set LISTED and WIDE to the caches from [individual wells](../individual_wells/REPLAY.md) and [wider plates](../wider_plates/REPLAY.md), GEMMA to the [pinned local snapshot](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) and CACHE to a private working directory outside the checkout. Run from this folder. The saved scores and measurements suffice for the checks before the blank line.

```sh
export PYTHONPATH="..:../trial_effects:$LUNG/research/treatment:$LUNG/research/treatment/trial_effects"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B repeat_roster.py --check
python -B repeat_test.py --check
python -B repeat_checks.py --with-cell --check
python -B more_select.py --check
python -B more_checks.py --cell --check
python -B levels_chart.py --check
python -B -m unittest test_repeat_plates test_more_levels

python -B repeat_measures.py "$LISTED" "$WIDE" --check
python -B repeat_open.py "$LISTED" "$WIDE" --check
python -B repeat_cell.py "$GEMMA" "$CACHE/paired" --check
python -B more_cell.py "$GEMMA" --cache "$CACHE/recovered" --check
```

The last two commands rerun inference where needed on a fresh cache. The original and recovered comparisons share exact outputs when their inputs match. [Recorded settings](repeated/cell.json) · [Additional vectors](more_levels/cell.json)
