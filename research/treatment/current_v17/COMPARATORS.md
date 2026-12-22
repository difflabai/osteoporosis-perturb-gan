# Would the model pick the drug that prevented more spine fractures?

**It missed twice.** It chose risedronate in one trial and alendronate in the other. Both trials favored teriparatide. The same two targets drove the decisions, so this is one repeated mistake. No new use for a medicine emerged.

**Did the fracture advantage come with more people leaving?** More people on teriparatide left for adverse events in both studies. The differences were uncertain. [Compare the counts and see the correction to the risedronate safety dates](COMPLETION.md).

![Teriparatide had fewer fractures than the model pick in each trial. 5.4% versus 12.0% on risedronate and 1.7% versus 7.7% on alendronate.](../../../docs/comparators.svg)

[Model choices](comparators/pairs.csv) · [Counts and tests](comparators/results.csv) · [Serious events and deaths](comparators/harms.csv) · [Who was studied](comparators/population.csv)

## Who had a new fracture?

| Group | Teriparatide | Other drug | Fewer per 100, crude 95% interval |
| --- | ---: | ---: | ---: |
| Women after menopause with severe osteoporosis, [VERO](https://www.clinicaltrialsregister.eu/ctr-search/trial/2012-000123-41/results), two years | 28 of 516 | 64 of 533 on risedronate | 6.6 (3.2 to 10.0) |
| Adults on long-term glucocorticoids, [three years](https://pubmed.ncbi.nlm.nih.gov/19877063/) | 3 of 173 | 13 of 169 on alendronate | 6.0 (1.4 to 11.1) |

These are people with a new vertebral fracture on imaging. Some fractures cause no symptoms. We used the denominators with evaluable images. Neither row measures recovery of lost bone, pain, mobility or independence. The patient groups and observation periods differ.

* In [VERO](https://pubmed.ncbi.nlm.nih.gov/29129436/), 683 people started in each group. 498 and 515 finished treatment. The primary imaging comparison favored teriparatide (posted ratio 0.407, P = 0.000094). The [registry](https://clinicaltrials.gov/study/NCT01709110?tab=results) reports serious events in 138 of 683 versus 117 of 683. That numerical imbalance needs review. It does not establish that treatment caused the events.
* In the [glucocorticoid study](https://clinicaltrials.gov/study/NCT00051558?tab=results), 214 people entered each group. New vertebral fracture was secondary (P = 0.007). Elevated calcium before dosing occurred in [21% versus 7%](https://pubmed.ncbi.nlm.nih.gov/19877063/). Registry serious event denominators are missing. A daily injection and an oral medicine also differ in treatment burden.

## Why did the model miss both?

The model scores drugs by how much the RNA of their known targets changes as cells mature. It saw cells that **break down bone**. Both drugs it picked share a target, FDPS. Teriparatide acts through PTH1R on [cells that build bone](https://pubmed.ncbi.nlm.nih.gov/23354087/). The model ranked the change at FDPS (0.606) well above the change at PTH1R (0.000045). A plain average and a compressed average made the same choices. A larger RNA change does not guarantee greater benefit from a drug.

**Google’s CellGemma could compare only one of the three pairs.** The small molecule test could not score teriparatide. Its one comparison picked menatetrenone (vitamin K2). A [one-year trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC3890406/) in postmenopausal women in China found 2 new fractures among 108 on menatetrenone and 4 among 105 on alfacalcidol. The per-protocol comparison had no clear winner (P > 0.05). The target test lacked a mapped target for menatetrenone. This trial cannot confirm the [vitamin K1 finding](EVERYDAY.md).

## What else did we recover?

We kept 12 of 14 records. None had been scored in the earlier daily outcome ranking. We found no new qualifying same-background addition or placebo contrast. Nine other comparisons involve a change in regimen, dose or product, outside a model that only distinguishes ingredients.

* **Stopping versus continuing.** In the [HORIZON extension](https://asbmr.onlinelibrary.wiley.com/doi/10.1002/jbmr.1494) after three annual infusions of zoledronic acid, new spine fractures were reported in 3.0% of 469 continuing and 6.2% of 486 stopping. The adjusted odds ratio was 0.51 (95% interval 0.26 to 0.95). This was a secondary finding. Transient changes in kidney function need review. This cannot answer the question of starting treatment.
* **Order of treatment.** In [ARCH](https://clinicaltrials.gov/study/NCT01631214?tab=results), both groups eventually took alendronate. The registry reports 4.1% with a new vertebral fracture at two years after starting with romosozumab versus 8.0% after starting with alendronate. It carried forward prior scans. The [publication](https://pubmed.ncbi.nlm.nih.gov/28892457/) used a different method for missing data. Consider [cardiovascular risk](https://www.dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=471baba2-7154-4488-9891-0db2f46791e7) separately from fracture benefit.
* **Dose and formulation.** The three dosing studies and four denosumab product comparisons cannot distinguish the ingredients by design. Missing tests are common. Check [severe hypocalcemia in advanced kidney disease](https://www.fda.gov/drugs/drug-safety-communications/fda-adds-boxed-warning-increased-risk-severe-hypocalcemia-patients-advanced-chronic-kidney-disease) for denosumab products.

**We ran the follow-up.** Using cells that form bone changed both picks to teriparatide. Averaging both cell types gave the original misses. We knew the trial outcomes, and measured profiles made the same choices. [What held up in other people?](FORMATION.md)

## How to read the comparison

Our [original filter](EVERYDAY_PLAN.md) required one readily identifiable placebo. We reviewed every other qualifying trial it rejected at that step. We saved the [study rules](https://github.com/difflabai/osteoporosis-perturb-gan/commit/be706c29de9df4d175048af0f9c5f75939b1d3cf) and [one comparison or exclusion per record](comparators_review.csv) before scoring. Then we [froze the choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/5256bd53881fcb538ece5a2d5ede5e8bc86962a5) before collecting the new trial results. This is retrospective. Some results and previous reviews were already known. Publication, missing visits and incomplete reporting can all change the apparent performance.

We used the same [ParticleGAN 0.19.0 training](LABELS.md), measured tissue and compressed control. For small molecules we read Google's [CellGemma](SECOND_GENE_PLAN.md) predictions of increases and decreases in gene activity. We reused matching prompts and ran each of 3 new molecules twice on four inputs. All new vectors matched. The common concentration of 1 µM permits comparison only. The model cannot infer drug levels in a particular tissue, patient dose, treatment order or tolerability. The separate target method uses the size of the RNA change at a drug target. A target can be shared by several treatments and its RNA alone cannot establish the effect of a drug.

We count a signal when a prespecified comparison favors the drug at a two-sided P below 0.05, or with a 95% interval excluding no difference if a P value is absent. We keep reported adjustments. Many tests are secondary, with no correction for multiple comparisons. An unclear result earns no credit and stays separate from a miss. Missing safety information stays missing. We prefer the adjusted treatment test. Our extra intervals use the raw group numbers. [All grading rules](COMPARATORS_PLAN.md) · [Source and arm choices](comparators_choices.csv) · [How we located the right arms](comparators/protocols.csv).

Each method gets credit only when it could score both drugs in a pair and picked the winner. The two target comparisons and the one small molecule comparison have no pairs in common. A tie would receive half credit. The comparison required ten independent pairs with a clear winner before considering a change in method. No such claim is possible.

[Locked ranks](comparators/list.csv) · [Direct predictions](comparators/pairs.csv) · [Direct grades](comparators/pair_grades.csv) · [Target coverage](comparators/targets.csv) · [Panel sizes](comparators/coverage.csv) · [List results](comparators/summary.csv) · [Paired comparisons](comparators/paired.csv) · [Decision](comparators/decisions.json) · [Trial snapshot](comparators/reports.csv)

## Verify the saved results

Use the [project environment](README.md) in this directory. These checks use the saved responses and require no accelerator.

```sh
export PYTHONPATH=..:../trial_effects
python -B comparators_infer.py --check
python -B comparators_rank.py --check
python -B comparators_read.py --check
python -B comparators_eval.py --check
python -B comparators_chart.py --check
python -B -m unittest test_comparators test_comparator_results
```

To reconstruct the trial assignments, use the [15 December protocol directory](everyday/source.json) described in the [daily study](EVERYDAY.md) as `PROTOCOLS` and the additional results cache as `CACHE`. For a fresh download use `comparators_collect.py "$CACHE" --download` in a separate checkout and an empty external directory. A later snapshot can change results and needs a new review. The archived reports use the registry snapshot dated 18 December 2026.

```sh
python -B comparators_panel.py "$PROTOCOLS" --check
python -B comparators_collect.py "$CACHE" --check
python -B comparators_read.py "$CACHE" --check
```

To repeat inference on the pinned model, use `python -B comparators_infer.py "$GEMMA" --check` with the [same model files and environment](SECOND_GENE.md). [Prompt and replay checks](comparators/diagnostics.csv) · [Input hashes](comparators/inputs.json)
