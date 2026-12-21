# Did the picks prevent fractures?

**The two lists were identical. Both missed a drug with a clear fracture result.** We asked which drugs prevented fractures. Bone density alone couldn’t settle that question.

**Zoledronic acid went from third to first** when we read more of CellGemma’s answer. It reduced spine fractures in a trial in men. Removing genes that the model said both rose and fell knocked it out of the top two. [Compare all four drugs](FULL_DECODER.md)

**We missed denosumab.** It was the only drug to pass in both trials. Both rankings based on drug targets put it fifth of eight. [Compare the four pairs](RECOVERY.md)

**Zoledronic acid moved up one place. We still missed it.** The same two drugs made both shortlists. Splitting the calculation in half changed one of those choices. [Compare both directions](SECOND_GENE.md)

![The two lists both chose odanacatib and vitamin K1. Neither picked zoledronic acid, which reduced fractures.](../../../docs/everyday.svg)

### First check the miss

**Zoledronic acid** ranked fourth of four with ParticleGAN. A rule as simple as choosing the two largest trials included it. In [men with osteoporosis](https://pubmed.ncbi.nlm.nih.gov/23113482/), 1.6% vs 4.9% developed a new vertebral fracture seen on imaging over two years. That’s about **three fewer per hundred** (relative risk 0.33, 95% interval 0.16 to 0.70). Serious events affected 149/588 vs 154/611. The trial can’t tell us how many people avoided pain or disability. A practical test for our next ranking is whether it recovers this result in a separate set of studies.

### Why neither pick earns a new use

1. **Odanacatib** came first. In [LOFT](https://pubmed.ncbi.nlm.nih.gov/31676222/), 251/6,770 vs 542/6,910 women with follow-up imaging had a vertebral fracture. That’s about four fewer per hundred. The [registered rate](https://clinicaltrials.gov/study/NCT00529373?tab=results) uses person-time. We took the counts of people from the paper. **Stroke occurred more often**, 136/8,043 vs 104/8,028 (hazard ratio 1.32, 95% interval 1.02 to 1.70). Development stopped. The registry safety table includes the extension. The base-study stroke numbers are separate.
2. **Vitamin K1** came second. [ECKO](https://clinicaltrials.gov/study/NCT00150969?tab=results) recorded 11 vs 21 clinical fracture events, with no suitable test for that count. A woman could fracture more than once. The [trial report](https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.0050196) gives a different clue. By four years **9/217 vs 20/223 women** had a first clinical fracture (hazard ratio 0.45, 95% interval 0.20 to 0.98). This was secondary. At two years P = 0.08. The primary density tests, the fragility analysis and spine imaging didn’t confirm a benefit. Serious events affected 15/217 vs 25/223. Counting the first fracture instead gives **both** lists two hits. We report that separately.

**What’s worth checking?** Look for independent first-fracture data for the same form of K1 in postmenopausal women with low bone mass. A [review across vitamin K trials](https://pubmed.ncbi.nlm.nih.gov/31076817/) found a possible benefit for clinical fractures, but the lower-bias studies allowed no benefit (odds ratio 0.76, 95% interval 0.58 to 1.01). K1 and K2 are different. [Interactions with warfarin matter](https://ods.od.nih.gov/factsheets/VitaminK-HealthProfessional/). The evidence does not justify starting a supplement.

There is a useful check outside the small molecules. **Denosumab** reduced vertebral fractures in [one trial](https://pubmed.ncbi.nlm.nih.gov/19671655/) and [another](https://pubmed.ncbi.nlm.nih.gov/24646104/). It’s an antibody our structure model can’t rank. [Low calcium can be dangerous in advanced kidney disease](https://www.fda.gov/drugs/drug-safety-communications/fda-adds-boxed-warning-increased-risk-severe-hypocalcemia-patients-advanced-chronic-kidney-disease). We retained such drugs in the target comparison.

## Did ParticleGAN improve the choices?

**It didn’t find an extra positive trial.** We kept Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) fixed. One list used measured tissue. For the other we used [ParticleGAN 0.19.0 with mixed labels](LABELS.md) to model the tissue. We ranked how far each predicted drug response pointed away from the disease pattern. The fixed prompt level lets us compare predictions. It tells us nothing about a useful or safe dose.

| Rule for choosing 2 drugs from 4 | Possible benefit | Did not clear the test | Couldn’t score |
| --- | ---: | ---: | ---: |
| ParticleGAN with CellGemma | 1 | 0 | 1 |
| Measured tissue with CellGemma | 1 | 0 | 1 |
| Largest trials | 2 | 0 | 0 |

Both methods picked the same two drugs, in the same order. All we could score for vitamin K1 was a separate question. **Even if we knew every missing answer**, ParticleGAN would still tie this comparator. We let each shared drug have only one outcome in [these bounds](everyday/paired.csv). The result applies to these fixed lists. More data on different drugs could change which method works best.

* Across the 4 small molecules, 2 passed the stated test and 1 were unresolved. Picking 2 at random would retrieve at least one known positive 83% of the time. We gave no credit for unknowns and kept their count visible.
* Removing trials in either earlier review leaves only two drugs for two slots, with one positive. Only one of the two picks had a fracture as its primary outcome. See the [secondary outcome checks](everyday/sensitivity.csv).
* A second ranking used protein targets. Of 8 mapped drugs, 8 had a target measured in tissue. This method got **1/2**, with 0 unresolved. The best comparison got 2/2. The pools overlap. Don’t add these counts to the structure comparison.

## How much evidence did we recover?

We searched 202 [protocols](everyday/screen.csv) and kept **13 trials**. The registry supplied 8 aligned statistical tests. Matching reports filled 1 gap. We could score 9 comparisons. 7 passed and 2 did not. **4 remain unresolved.** We retained 5 unadjusted intervals as checks only. Subtracting two reported group averages cannot supply a missing adjusted test.

To give each drug one chance we took its largest eligible trial, leaving **9** drug records, 5 positive, 1 below the threshold and 3 unresolved. Other trials let us look for repeats. 7 of the 13 trials appeared in earlier reviews. We didn’t train on outcomes, but we know parts of the literature and some studies could be in model training data. This is a retrospective test.

The patient question is whether people have fewer fractures over at least 12 months. Prefer a new vertebral fracture on imaging. If only new or worsened vertebral fractures, overall fractures or a clinical definition is reported, preserve that definition. Favor fewer affected people, lower incidence or a lower hazard, with clinical and imaging results always identified separately. For the larger-effect screen require at least one fewer person with a fracture per hundred over the stated period. A relative reduction alone can’t supply it. Counts of events and rates per person-year cannot be used as counts of people. Keep postmenopausal, male, secondary and mixed populations separate.

A positive means a favorable prespecified comparison with a nominal two-sided P below 0.05 or a 95% interval excluding no effect when a test wasn’t available. The [plan](EVERYDAY_PLAN.md) allowed secondary measures. Multiple tests, selective reporting, missing outcomes, harm or a small effect can all change the interpretation. We didn’t combine scales, impute trial success or count model repeats as people. We found **no new treatment** that met our conditions for follow-up. Don’t use these rankings to change care.

<details>
<summary>Review the records, comparisons and replay steps</summary>

* We saved the [rules](https://github.com/difflabai/osteoporosis-perturb-gan/commit/f61c40118abbd354d9ba76d60be982b12d24bda4), [trial set](https://github.com/difflabai/osteoporosis-perturb-gan/commit/9afddee2ad3413a5a45d4e13773cbb3b83b30455) and [ranks](https://github.com/difflabai/osteoporosis-perturb-gan/commit/7c1c6c8730870d7bc85340bd4c560d0c00f9c987) before extracting this outcome set. Each [trial](everyday/protocols.csv) has a [review](everyday_review.csv), [group description](everyday/population.csv), [result selection](everyday_choices.csv), [test and source](everyday/results.csv) and [serious events](everyday/harms.csv). Review numbers start at one within protocol or results separately. Zero means unmatched. Read the notes before using pooled or incomplete safety data.
* [All ranks](everyday/ranks.csv) · [Scores](everyday/scores.csv) · [Methods](everyday/methods.csv) · [Shared targets](everyday/dependence.csv) · [Molecule choices](../../rounds/2026-12-20-everyday-structure/picks.json) · [Target choices](../../rounds/2026-12-20-everyday-target/picks.json). CellGemma made 45 [drug and blank predictions](everyday/forecast.json), including tissue and blood.
* [Every comparison](everyday/comparison.csv) · [Paired estimates](everyday/paired.csv) · [Decision](everyday/decision.csv). We kept lists fixed in 5,000 resamples of related drugs, linking shared targets including complexes. An interval describes variability in credited hits against the best comparator in each resample. Repeated families can contribute more than one copy of a pick. This is separate from refitting a model or reranking slots. [Ties and omissions](everyday_compare.py) are reported even when they hurt the result.
* Use the [model environment](README.md) with the [COPD repository](https://github.com/difflabai/copd-perturb-gan) as `LUNG`, the [Open Targets](../human_targets/README.md) 26.09 directory as `TARGETS` and the pinned CellGemma snapshot as `GEMMA`. Set `PROTOCOLS` to the parent of the `osteo` directory of [15 December protocol records](everyday/source.json) and `CACHE` to the directory containing the results cache and registry version. The [18 December snapshot](everyday/reports.csv) includes hashes. The [downloader](everyday_collect.py) accepts `--download` for a separate working cache. Live changes require a new version. Run from this folder. To regenerate the predictions use `--check` instead of `--inspect` with matching hardware and model files.

```sh
export PYTHONPATH=..:../trial_effects
python -Bu everyday_screen.py "$PROTOCOLS" --check
python -Bu everyday_infer.py "$GEMMA" --inspect
python -Bu everyday_rank.py --check
python -Bu everyday_population.py "$PROTOCOLS" "$CACHE" --check
python -Bu everyday_read.py "$CACHE" --check
python -Bu everyday_compare.py --links --check
python -Bu -m unittest test_everyday_rank test_everyday_results test_everyday_report
python -Bu everyday_sensitivity.py "$CACHE" --check
python3 everyday_chart.py --check
```

</details>
