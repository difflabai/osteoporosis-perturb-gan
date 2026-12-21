# Could ParticleGAN ever have found the lab hits we missed?

**Our original scoring rule could never pick cortisone acetate.** It was the only one of seven familiar compounds to pass the later checks. At least five competitors would always rank higher. Its fracture warning still rules it out as a lead here.

**What to change** · Give compounds with prior human experience their own shortlist before choosing what to measure. Hold their chemical relatives out of training. Repeating this search with the same scoring rules would leave 64 of 100 known lab passes out of reach.

![Of 100 lab passes, 36 could reach the first five in their group. Starting lists included 22 passes. Extra ParticleGAN proposals added none. The final list kept 6.](../../../docs/attainable.svg)

## What blocked the familiar hits?

We looked separately at the [7 exact matches](attainable/familiar.csv) to a phase 4 record or an earlier list. “Familiar” means one of those matches. It says nothing about current supply. Four competitors always outranked cortisone acetate. Another group of four compounds collectively blocked the fifth place. No matter which of the 16 scores we emphasized, at least one compound in that group also finished ahead. A test looking only for individually better rivals missed that constraint.

The checks covered a bone target, a comparison signal and cell health. They do not establish fracture prevention. Cortisone acetate has a [label listing osteoporosis and vertebral fractures](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=cc158d11-f356-4696-8b73-5d2681dcbcf2). We would set it aside even if we could select it. We need a measured improvement in bone function with tolerable harms.

## How we separated a problem with the inputs from a problem with learning

We reserved four groups of chemical families. We gave each compound 16 scores predicting the [follow-up tests](COMPONENT.md) and compared it only with the others in its held group. Our original search picked five per group. We asked if **even one** combination of weights could bring each candidate into the first five. The weights could favor any score but could never turn a low value into a high one. Each compound got its own best chance, with hindsight.

| What the test counts | Lab passes |
| --- | ---: |
| Confirmed across all 1,476 compounds | 100 |
| Still possible after counting individually better rivals and ties | 60 |
| Proven possible under some mix of scores | 36 |
| On any of the 256 initial lists | 22 |
| On an initial list or one of 768 original ParticleGAN proposals | 22 |
| Chosen for the final 20 with ParticleGAN 0.19.1 | 6 |

**14 passes were possible but absent from every starting list and original ParticleGAN proposal.** The other gap is selection. Being in a proposal does not guarantee a place on the final list. An individual proof does not mean one shared rule could recover every pass. One unresolved compound was also out of reach.

We proved the result for all 1,476 compounds, including those with missing lab results. [294 could make the cut](attainable/summary.csv). The stronger check excluded 301 additional compounds that the old test could not rule out. For 6 successful weight vectors, the cutoff depended on our usual tie order. Other weights might avoid that tie.

## Could four inputs help the generator?

**No new compound reached the first five.** We retrained [ParticleGAN 0.19.1](https://pypi.org/project/particlegan/0.19.1/) using the four ways of changing weights that moved the training scores most. These captured 92.5% of the variation on average. Across 768 full-data proposals, all 52 compounds were already on a starting list. No previously identified compound with a pass appeared among those proposals.

The new search kept 19 of the old 20 choices. A gain of four passes with a quarter of the families disappeared with more data. The weakest-test rule found three more passes at full size. The paired 95% interval for the change in hits was -1 to +1 over 10,000 resamples of chemical families. None of this establishes treatment benefit.

Each cell below shows **passes / unclear results** in 20 choices. We kept the same four held groups throughout.

| Training families | Old search | Four inputs |
| --- | ---: | ---: |
| Quarter | 1 / 0 | 5 / 0 |
| Half | 5 / 0 | 3 / 0 |
| All | 6 / 0 | 6 / 0 |
| All, shuffled | 2 / 0 | 3 / 0 |

| Full training comparison | Passes / unclear |
| --- | ---: |
| One round | 6 / 0 |
| Seed 22 | 6 / 0 |
| Seed 251 | 6 / 0 |
| **Four rounds, both seeds** | 6 / 0 |
| Same networks before training | 6 / 0 |
| Resample and add noise | 6 / 0 |
| Fitted normal distribution | 4 / 0 |
| Random forest for a complete pass | 2 / 0 |
| Random forest for the weakest test | 9 / 0 |

We trained for 1,200 updates in each of four rounds with two seeds, keeping 24 examples each time. All 128 trained runs completed across four groups, including the smaller sets and shuffled controls. In the full comparison the optimizer used the alternate matrix calculation on 50 of 38,400 updates. The [22 comparisons](directions/tests.csv) did not satisfy the [rule for proceeding](DIRECTIONS_PLAN.md).

## What is a proof here?

* **Possible.** We saved a set of integer weights, each zero or positive. We check every competitor with exact integer sums. At most four can be ahead. Exact ties favor the earlier chemical key. The recorded position is one example and need not be the best position.
* **Excluded.** Sometimes no single rival is better on every score, but a weighted average of several rivals is. At least one must then finish ahead. We also allow a tie only if an earlier rival has positive weight. The verifier tries every way four rivals could cover the certified groups. If four cannot cover them, the top five is impossible.
* **Scope.** The proof covers unrounded training ranks for the 16 original inputs under nonnegative weights. It does not apply to [negative weights](SIGNED.md), new inputs or a different roster. We compared the result with all [4,096 previous lists](attainable/audit.csv) using these inputs and the actual unshuffled choices. Every selection had a feasible certificate. We knew earlier outcomes, so this is retrospective development.

[Proof plan](ATTAINABLE_PLAN.md) · [Proofs before joining outcomes](https://github.com/difflabai/osteoporosis-perturb-gan/commit/220c01ae5bfd1869418081c8cb010d43d315ab93) · [Familiar compound details](attainable/evidence.csv) · [New search lists before grading](https://github.com/difflabai/osteoporosis-perturb-gan/commit/90ceb3849c3ab23d7bf2794dfcb4345bbadc2878) · [Full results](directions/orders.csv.gz)

## Reproduce

In this directory, use the [treatment environment](../requirements.txt). The first command checks the certificates without calling a solver. The third rebuilds them with SciPy. Keep the [cross-project roots and single-thread settings](RIDGE.md) for the four-input replay.

```bash
python -B attainable_verify.py
python -B attainable_eval.py --check
python -B attainable_search.py --check
python -B -m unittest test_attainable
python -B directions_rank.py --check
python -B directions_eval.py --check
python -B -m unittest test_directions
```

For a fresh training check use the released wheel in `WHEEL`. From here, run the following before repeating the last three checks.

```bash
for fold in 0 1 2 3
do
    python -B directions_fit.py "$WHEEL" directions/draws "$fold" --check
done
```
