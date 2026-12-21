# How we tested the extra comparisons

[Patient results](OUTSIDE.md) · [Plan and candidate list](https://github.com/difflabai/osteoporosis-perturb-gan/commit/bb66cad5d46e7ca4453a1b55ea73d47480ddf45f) · [Arm and visit choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/33af3e2ce836f9d7f33601609c5c11a239ae52df) · [Saved predictions](https://github.com/difflabai/osteoporosis-perturb-gan/commit/af3a25766604e408adbf11cdc78345abc52f443c)

## What did we know when we made the predictions?

This is a retrospective check on published trials. We used the [ClinicalTrials.gov data API](https://clinicaltrials.gov/data-api/about-api) and [stored the search](outside/search.json) on 21 December 2026. [Eligibility rules](OUTSIDE_PLAN.md) preceded downloading the result tables for this comparison. We saw results during manual review and knew some findings from earlier work. The [study decisions](outside/review.csv), [input values](outside/predictors.csv) and [forecasts](outside/forecasts.csv) were recorded before joining the [outcomes](outside/observations.csv) and grading them. This makes the calculation auditable. It cannot establish prospective performance.

* We sought completed comparisons outside our original panels. [Candidates](outside/candidates.csv) are filtered by registry language, available results, indexing and treatment headings. We can miss eligible studies. Each row of the [decision file](outside/review.csv) records why we used or omitted a trial. We selected one contrast and a joint visit. Outcome, analysis and row indices count from one. Arm indices count from zero. A negative analysis index reverses the reported estimate and interval. The scaling factors orient both measures so that positive favors the first arm. We convert fracture counts directly to minus the natural log of the odds ratio. The raw change column for counts is a count difference, so use the scaled column for analysis.
* The model sees only [the first measurement](outside/query.csv) from each comparison after training. [The earlier studies](linked/pairs.csv) provide training pairs. We excluded training drugs that also appear in the contrast, keeping shared background treatment separate. The scope column names the excluded training labels. A scope of `all` keeps all training studies. There are **1 trial, 1 treatment contrast and 1 training set**. [Serious events](outside/events.csv) use their own denominators. [Study flow](outside/flow.csv) follows the periods, assignments and labels reported by each trial.
* Reversing the comparison cannot change the patient result. We supplied both directions of each training pair with equal weight per treatment, centered and scaled within the training set, then used half the difference of the forward and reversed predictions. The [primary run](outside_fit.py) uses the unmodified [ParticleGAN 0.19.1 release](RELEASE.md) with the [Alzheimer’s settings](../formulation.active.json). We added independent normal variation of 0.1 training standard deviations to both columns of sampled pairs and divided by the square root of 1.01. See [what happens without this change](LINKED.md).
* The [6 fits](outside/runs.csv) cover three methods and two seeds (22 and 251) per training set. We drew 4,096 synthetic pairs at each of 750, 1,500 and 3,000 steps. We gave more weight to pairs with a nearby first value, proportional to exp(−2 × squared distance) on the training scale. We averaged the two forecasts at 3,000 steps. We repeated without extra variation and with independently sampled first and second values. All methods use the same exclusions. We checked generator and prior parameters and reproduced [the draws](outside/runs.csv) from saved parameters. These draws add no trials or patients.

## How to read the scores

The [primary score](outside/errors.csv) is mean absolute error in **absolute log odds of a new spine fracture**, first averaged within each [treatment contrast](outside/by_group.csv), then across contrasts. We compare against no change, a straight line through zero, the same nearby-pair calculation on the original observations and a straight line fitted to generated pairs. Lower error wins. Each difference is ParticleGAN error minus the listed method’s error. A negative number favors ParticleGAN. Direction compares signs of trial differences. A zero on either side gives no credit. See [the full estimates](outside/graded.csv).

One trial cannot support a between-treatment interval, an omission test or a claim to outperform a simpler method. We leave those intervals blank. We required at least five contrasts, at least 10% less error than the strongest simple method, a paired interval below zero, an advantage with either seed and every omission, and worse performance when breaking the training pairs. We show the subset inside the training range and, where possible, the subset between the smallest and largest observed absolute inputs. An input inside the range does not guarantee comparable patients.

## Replay

Use Python 3.11 and the [release environment](RELEASE.md) from this directory. The following checks use the committed files without downloading study records.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=..:../trial_effects
python -B outside_search.py --check
python -B outside_fit.py --check
python -B outside_eval.py --check
python -B outside_hip.py --check
python -B -m unittest test_outside
```

To retrain, set `WHEEL` to the release wheel and `MODELS` to a fresh scratch directory. This rebuilds and replays every fit before comparing the files.

```bash
python -B outside_fit.py "$MODELS" --wheel "$WHEEL" --index $(seq 0 5)
python -B outside_fit.py "$MODELS" --check
```

The raw API snapshot is separate. Use `DATA` for a local copy with query.json, headings.json and outcomes/ containing the [listed study files](outside/records.csv). The extraction checks reject changed records. Only when the registry still serves the pinned version, add `--refresh` to the first command and `--download` to the second to populate an empty cache. A new registry version needs a separate comparison. The committed tables preserve the selected measurements and permit offline scoring after a registry update.

```bash
python -B outside_search.py "$DATA" --check
python -B outside_fetch.py "$DATA" --check
python -B outside_design.py "$DATA" --check
python -B outside_join.py "$DATA" --check
python -B outside_patients.py "$DATA" --check
python -B outside_hip.py "$DATA" --check
```
