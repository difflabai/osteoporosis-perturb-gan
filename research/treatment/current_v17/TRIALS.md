# What did the extra bone trials change?

**The same drug missed at the first dose and passed at three others on bone density. Its later stroke signal keeps it off our shortlist. Only one drug here repeated a benefit on vertebral fractures.** These are results of a retrospective search. No new medicine cleared our research checks.

[Read the individual comparisons](READINGS.md) · [What we fixed in advance](MULTI_PLAN.md) · [All scores](multi/results.csv)

![Neither small molecule had a positive result on the selected comparison. Each CellGemma rule scored 0 in 1 and the three target rules scored 0 in 2.](../../../docs/more-trials.svg)

## One drug, four different amounts

ParticleGAN with CellGemma, the measured profile and simple compression all picked **odanacatib**. We had two small molecules to choose from. Neither passed the fixed comparison. There was no positive small molecule for any rule to find.

| [Odanacatib trial](https://clinicaltrials.gov/study/NCT00112437?tab=results) | Extra change in spine density over placebo at 12 months | P | People with a serious event in years 1 and 2 |
|---|---:|---:|---:|
| Placebo | Reference | — | 8/83 |
| 3 mg, first eligible group | −0.49 percentage points | 0.343 | 12/82 |
| 10 mg | +1.63 | 0.003 | 10/77 |
| 25 mg | +2.78 | ≤0.001 | 9/79 |
| 50 mg | +3.50 | ≤0.001 | 14/78 |

One trial, one placebo group. Choosing the highest amount once we knew these results would turn a miss into a hit. A larger [trial and extension](https://pubmed.ncbi.nlm.nih.gov/31676222/) found fewer fractures but also **more strokes**, 1.7% vs 1.3% during LOFT. That risk matters more to our shortlist than the density reading.

The second molecule, zoledronic acid, answers a different question. Women had already received six years of treatment. [Continuing for three more years](https://pubmed.ncbi.nlm.nih.gov/25545380/) gave a 0.78 percentage point difference in total hip density (P 0.183). This cannot tell us the effect of starting treatment.

## Which result held up for fractures?

**Denosumab** had two positive vertebral fracture comparisons. The studies defined the outcome differently. Keep their absolute risks separate.

| Study | What it measured | Denosumab vs placebo |
|---|---|---:|
| [FREEDOM](https://pubmed.ncbi.nlm.nih.gov/19671655/) | New vertebral fracture by 36 months | 2.3% vs 7.2% |
| [DIRECT](https://pubmed.ncbi.nlm.nih.gov/24646104/) | New or worsening vertebral fracture by 24 months | 3.6% vs 10.3% |

DIRECT enrolled people with previous vertebral fractures. [Serious events](https://clinicaltrials.gov/study/NCT00680953?tab=results) affected 65/475 vs 68/481 during 24 months. This comparison alone cannot settle individual benefits or harms. Denosumab is an antibody outside our structure prompts.

**The target ranking missed the only confirmed result in four.** Two choices per rule. ParticleGAN, compression and measured target change all picked the two small molecules. Denosumab passed. The preselected [romosozumab](https://clinicaltrials.gov/study/NCT01992159?tab=results) test was one-sided, so we left it open. Another study did find a density change. The two largest studies per drug and outcome agreed on denosumab for density and separately for fractures. Odanacatib split on density. The romosozumab pair remained open.

**Next decision.** Only one of the nine added trials measured fractures as our selected outcome. All four ranked drugs already appeared in the earlier panel. The biggest gain would come from independent fracture outcomes for other drugs, with prior treatment and amount kept separate. For a new lab lead we’d first need evidence of bone formation at a plausible exposure without losing cells.

## How we recovered comparisons

We added **9 trials**. With the [earlier panel](../trial_effects/README.md), that gives [17 trials for 8 drugs](multi/combined.csv) in the main comparison. Matched reports filled in missing tests for one trial here. The new ranking used one additional study for each of 4 drugs, spanning 4 distinct sets of targets and 4 gene symbols. We report a repeat check only when two trials studied the same drug and type of outcome.

Across all three projects, 61 eligible studies with multiple treatment arms and 29 smaller studies from the original screen added 90 distinct trials to 50 previous ones. Of the 92 records inspected in detail including the separate walking and symptom checks, 25 lacked any registered analysis for the chosen outcome. We matched 28 arm comparisons to [published studies or reviews](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/multi/papers.csv) for 18 of those 25. One additional study had an analysis of a different contrast. Three trials masked the order of the doses. Those three remain open even though none of the reported arms passed.

We chose the largest additional trial per drug. We used the first eligible group in protocol order, one placebo and one preselected primary comparison. The other amounts are [sensitivity checks](multi/all_arms.csv). We retained the [original scoring convention](../trial_effects/SCORING.md) for direction, two-sided P below 0.05 or a favorable 95% interval. The ledger labels credible intervals separately. A positive result is specific to one test. We do not claim every primary outcome passed or that these tests correct for all comparisons. We do not pool effects across doses or diseases.

## How we tested the models

* We [locked the inputs](https://github.com/difflabai/osteoporosis-perturb-gan/commit/07415cda559991b89cf9cc5ba124cdf34497c80d) and [published the picks](https://github.com/difflabai/osteoporosis-perturb-gan/commit/7bc4a8c48952094b955803e62c808b2833d0e8b0) before retrieving the new set of results. These are public trials. Seven of the 50 new ranking studies appeared in six earlier review files. Prior knowledge, other sources and model pretraining remain possible. We show results excluding those studies and separately restricting to previously absent drugs.
* The main test uses the largest absolute [change in a drug target](multi/genes.csv) in the [matched tissue profiles](CONTEXT.md) from ParticleGAN 0.19.0, Unified v21. Both diagnostic groups contributed to each training update. The score ignores direction of drug action. Missing genes get zero with coverage flags. We tested the same patients and genes using direct measurements and simple compression.
* For 2 small molecules we also ran [Google CellGemma E4B](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) with the verified structures, the four tissue inputs and a blank per input. We read the probability of each of 18,226 exact single-token genes after the first positive or negative sign. We subtracted the blank and scored alignment against the reverse disease pattern. This approximation leaves out later genes. [Eight checks](multi/first/stats.csv) had cosine similarity above 0.995 to a forward pass without prefix reuse. That checks computation. It says nothing about benefit. The shared 1 µM prompt is a model input only.
* We compared the [same number of picks](multi/credits.csv), including simple controls such as how many drugs share a target. [Results](multi/results.csv) include shared credit for ties, linked bounds for unknown outcomes, precision across the resolved ranking, checks by outcome and omission of shared genes where possible. A common drug has the same outcome under every method. Neither test met the [rule for expanding the ranking study](multi/decision.json).

## Reproduce the comparison

The [screen](multi/screen.csv) uses Open Targets 26.09 and the ClinicalTrials.gov API 2.0.5 protocol snapshot processed 11 December 2026. The [entry criteria](multi/context_hashes.csv) and [outcome records](multi/results_hashes.csv) use 18 December 2026 with matching study update dates. We transformed the records and manually checked group mappings. Live records can change. See the [API](https://clinicaltrials.gov/data-api/api) and [terms](https://clinicaltrials.gov/terms-conditions).

Run `python -B multi_guide.py --check` and `python -B multi_plot.py --check` here to verify the reading guide and chart offline. For the full audit, set LUNG, BONE, NEURON, TARGETS, GEMMA and TRIALS as in the [registry replay](../trial_effects/REPLAY.md). Use the pinned treatment environment and the original local caches for exact verification. The [shared readers](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/multi_review.py) and [group map](https://github.com/difflabai/copd-perturb-gan/blob/main/research/treatment/current_v17/multi/arms.txt) live in COPD. Run each command from the indicated project's `research/treatment/current_v17` directory.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
# COPD
python -B multi_screen.py --check
python -B multi_collect.py context
python -B multi_people.py --check
# Each project
python -B multi_inputs.py "$GEMMA" --check
python -B multi_first.py "$GEMMA" --check
python -B multi_rank.py --check
# COPD
python -B multi_collect.py results
python -B multi_review.py --check
# Each project
python -B multi_score.py --check
python -B test_multi.py
```

The `multi_first.py` check reads the saved predictions. To rerun inference add `--cache` with a new external directory per project and a compatible GPU. For new data the collection commands accept `--download`. Verify record versions before comparing outputs.
