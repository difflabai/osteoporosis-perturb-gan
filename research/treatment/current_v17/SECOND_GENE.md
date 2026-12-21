# Did reading both directions recover a missed fracture result?

**Zoledronic acid moved up one place. We still missed it.** The same two drugs made both shortlists. Splitting the calculation in half changed one of those choices.

**Zoledronic acid went from third to first** when we read more of CellGemma’s answer. It reduced spine fractures in a trial in men. Removing genes that the model said both rose and fell knocked it out of the top two. [Compare all four drugs](FULL_DECODER.md)

![Both lists chose vitamin K1 and odanacatib. Zoledronic acid, which reduced fractures, rose from fourth to third and stayed outside the top two.](../../../docs/second-gene.svg)

[Every drug and its trial](second_gene/display.csv) · [Original test](EVERYDAY.md) · [Can we see it twice?](RECOVERY.md)

## What changed

We asked whether a drug could move gene activity back toward the pattern seen in reference tissue. Our first reading of Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/README.md) mostly picked up increases. We changed the calculation to give equal weight to predicted increases and decreases relative to the model’s usual response. We left the drugs, people, trials and number of picks alone. The chart shows ranks. Lower numbers are better. **Measured** uses the same new calculation with real tissue profiles in place of those learned by [ParticleGAN 0.19.0](LABELS.md). Both lists predict how tissue might respond to each drug.

**Vitamin K1** moved ahead of odanacatib on the ParticleGAN list. The registered fracture measurement counts events. Our separate check of [women experiencing a first fracture](https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.0050196) was secondary. Odanacatib passed the fracture test but [raised stroke risk](https://pubmed.ncbi.nlm.nih.gov/31676222/). The safety concern matters more than its rank.

**Zoledronic acid** rose from fourth to third. Both new lists put it outside their two picks. In [the selected trial in men](https://pubmed.ncbi.nlm.nih.gov/23113482/), fewer people had new spine fractures on imaging. A simple list based on study size picked it. We also missed [denosumab on a separate test of drug targets](RECOVERY.md).

**The second slot is unstable.** When we split the calculation in two, one half chose zoledronic acid alongside vitamin K1, the other chose odanacatib. With just four drugs, a shift by one place can flip the decision.

## Did ParticleGAN earn another test?

**No.** In 4 drugs we could verify 2 passes, 1 miss and 1 unknown. We needed at least five passes and five misses to judge a better way of choosing drugs. We also required two more passes than each competing list even if missing results went against us, better ordering of the known results and a gain that persisted when we resampled groups of similar targets.

| Fractures | Signals among picks |
| --- | ---: |
| ParticleGAN, first gene | 1 / 2 |
| ParticleGAN, both directions | 1 / 2 |
| Measured tissue, both directions | 1 / 2 |

A signal means a favorable result in the [one selected trial test](EVERYDAY_PLAN.md). A miss applies to that test alone. Missing means the available record did not let us make that comparison. **One of the new ParticleGAN picks also cleared our effect size check.** Odanacatib raised a safety concern. One death comparison was missing. These safety flags come from raw counts. The [safety and population checks](EVERYDAY.md) still apply. A high rank cannot establish a usable dose, tolerable harms, clinical benefit or repair.

Both lists picked the same drugs, so filling in a missing result cannot separate them. The compressed profile also picked the same two. Neither original nor updated method selected a pass in a separate one-slot test on two different primary outcomes. Neither of those two trials passed its original test.

This is a retrospective check. We knew the earlier outcomes when we [set the rules](https://github.com/difflabai/osteoporosis-perturb-gan/commit/a6330e04df811fcca19e346be726eae6d571e85d). We [saved the rankings](https://github.com/difflabai/osteoporosis-perturb-gan/commit/7b1888f533e2553f3654e3bc133cbcb92fa74244) before grading the new lists. The repeated analysis adds no people or independent trials.

## How much of the model did we read?

We evaluated **20 different prompts**, including comparisons with no drug. We read the entire first-gene probability distribution on the covered single-token genes. We then chose eight starting genes spaced by probability, keeping repeats. After each one we read the probability of a minus sign and each covered gene that could follow. We averaged those joint probabilities before normalizing each direction. We subtracted the blank and compared this response with the reverse of the tissue difference. [Exact calculation and limits](SECOND_GENE_PLAN.md)

* The median probability captured on the first positive path was **98.4%**. The probability of a minus sign at the next step exceeded half in **160 of 160** paths.
* The median probability captured on the second, negative path was **99.8%** and the lowest was **95.4%** across prompts. No averages fell below 10%. We kept the same rule throughout. Low coverage makes that half of the ranking particularly uncertain.
* All eight repeat runs matched exactly. The first-gene outputs from the earlier daily study also matched exactly. On the older primary panel, the minimum cosine similarity to the previous cached calculation was 0.9981, where one means the same direction. The older primary panel’s first-position list was unchanged when we repeated the calculation without caching.

The two positions only approximate the response. The [full prompt checks](second_gene/diagnostics.csv) include every probability retained and the sensitivity to splitting the eight paths. Repeating a path adds no patients.

## Check the results

[All methods](second_gene/summary.csv) · [Paired comparisons and missing results](second_gene/paired.csv) · [Rank changes](second_gene/changes.csv) · [Coverage](second_gene/mass.csv) · [Shortlists](second_gene/picks.csv) · [Locked scores](second_gene/ranks.csv) · [All graded rows](second_gene/graded.csv.gz)

From this directory with the [project environment](README.md), the saved outputs can be checked without a GPU.

```sh
python second_gene.py --check
python second_gene_rank.py --check
python second_gene_checks.py --check
python second_gene_eval.py --check
python second_gene_chart.py --check
python -m unittest test_second_gene test_second_grade
```

For fresh inference use `python second_gene.py "$GEMMA"` with the local model revision in the [run receipts](second_gene/receipts.json). Add `--inspect` to check prompt identities without running the model. The common model prompt cannot tell us which dose to use.
