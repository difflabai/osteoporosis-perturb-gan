# Did we pick the drug that prevented fractures twice?

**No.** Of four drugs with a second trial, only denosumab cleared our fracture screen twice. The antibody wasn’t on the small molecule list. Both rankings that could score it by its targets put it fifth of eight, outside the two picks.

![Four drugs had a second trial. One passed twice, two missed at least one test and one remains unclear.](../../../docs/recovery.svg)

We checked 13 trials covering **nine drugs**. We took the two largest eligible trials per drug where possible. In 3 of the 4 pairs, we could check both statistical tests. A single miss rules out two passes even when the other answer is unknown. A miss can mean too little information for a firm answer. A pass can be small, secondary or sensitive to how many questions the trial tested.

## What happened to the drugs?

**Denosumab** reduced new spine fractures seen on X-rays in [FREEDOM](https://www.nejm.org/doi/abs/10.1056/NEJMoa0809493). Over three years, 2.3% of women on treatment had a fracture versus 7.2% on placebo. [DIRECT](https://pubmed.ncbi.nlm.nih.gov/24646104/) followed a Japanese population for two years and counted new **or worsening** spine fractures. Its estimates were 3.6% versus 10.3%. Each difference clears our screen of one fewer person in 100. We kept the two results separate because the questions and populations differed.

Denosumab has a [severe low calcium warning in advanced kidney disease](https://www.fda.gov/safety/medical-product-safety-information/prolia-denosumab-drug-safety-communication-fda-adds-boxed-warning-increased-risk-severe-hypocalcemia). Our matched safety tables lacked death counts. This is a known treatment that our ranking missed. A useful next test is whether a method can recognize treatments that prevent fractures when directly compared with another medicine.

Neither pick has a repeat here. **Odanacatib** reduced fractures but had [more strokes](https://pubmed.ncbi.nlm.nih.gov/31676222/). **Vitamin K1** still needs a separate trial measuring how many people break a bone. [ECKO](https://journals.plos.org/plosmedicine/article?id=10.1371/journal.pmed.0050196) counted people with a clinical fracture separately from the registered total number of events. We did not substitute one for the other.

## Could a missing result give ParticleGAN the win?

**No on the small molecule list.** The ranks show which drugs we chose with Google’s CellGemma using a tissue profile learned by [ParticleGAN 0.19.0](LABELS.md) or one measured directly. A dash means outside that shortlist. We kept [all original choices](EVERYDAY.md). No drug gets a replacement.

| Drug | ParticleGAN rank | Measured rank | Largest trial | Next largest |
|---|---:|---:|---|---|
| Odanacatib | 1 | 1 | Pass | No repeat |
| Vitamin K1 | 2 | 2 | Unclear | No repeat |

The two choices were identical on each panel. Any missing answers would change the count equally. There was just one usable pair of small molecules from different target groups with one pass and one miss. Both ranked it correctly. On the separate drug target list both ranked just one of four pairs correctly.

[All drugs and trial IDs](recovery/pairs.csv) · [Doses, visits, effects and harms](recovery/trials.csv) · [Every shortlist](recovery/picks.csv) · [Only the choices that differ](recovery/different.csv)

## How much can we learn without a reported test?

**Two of four** unclear results had usable counts of people in both groups. Both estimated ranges included no effect and a potentially meaningful benefit. No further ranges were available beyond those we checked earlier. None of the three unclear largest studies had a second eligible trial. A larger sample of model outputs cannot fix that.

**We checked the estimates against the trials.** Our screen agreed with the reported test on 3 of 3 comparable results. There were no missed or extra positives in these three comparisons. We keep the trial’s own analysis wherever we have it. Every missing trial test stays unknown. These ranges help decide which records to look for next.

<details>
<summary>Methods, records and replay</summary>

* This [plan](https://github.com/difflabai/osteoporosis-perturb-gan/blob/afa05208a77a4b26b92e8d8da679c70318c07daa/research/treatment/current_v17/RECOVERY_PLAN.md) was fixed after the [first comparison](EVERYDAY_PLAN.md) and before this audit. It is a retrospective check. A pass requires a favorable nominal two-sided test below 0.05 or a 95% interval excluding zero difference or a ratio of one when the P value is missing. Trial designs, background care, outcomes and time periods can differ. We do not pool their effects. Only consistency by drug is tested. We require two larger effects, compatible treatments and populations, and a safety review for further consideration. No new use meets all those conditions here.
* Our [dependency review](recovery/links.csv) flagged one record for shared titles, links to other study IDs or language suggesting pooled or extended results. [Review notes](recovery_notes.csv) explain the decisions. We found no evidence that a chosen pair counted the same trial twice. Summary records cannot rule out overlap in patients.
* [Intervals](recovery/intervals.csv) put benefit on the positive side. We check crude 95% differences using Welch for means or Newcombe for the proportion of people. For separate standard errors, we show the widest approximate normal interval allowed by unknown correlation using their sum, and a zero-correlation alternative. For centered [95% limits on group means](recovery/arm_limits.csv), we use the larger half-width and the same approximation. These approximations cannot recover a trial’s exact adjustment, errors, loss to follow-up or P value. We see no flips of sign or size category where both are comparable. [Coverage](recovery/coverage.csv) separates missing information from an estimate that includes zero. See [registered fields](https://www.clinicaltrials.gov/policy/results-definitions) and [Cochrane on effect measures](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-06).
* Our size threshold is one fewer person with a fracture per 100. The extra scenario only removes unknowns from the possible larger effects when the high end falls short. The [methods table](recovery/methods.csv) keeps the first, second and combined questions separate. The two-pass rule can be ruled out by a first miss even if no repeat exists. The observed-pair column instead leaves every absent repeat open. Safety gaps and flags cover both trials. [Paired comparisons](recovery/comparisons.csv) subtract shared slots, bound the effect of unresolved choices, and repeat the original 5,000 resamples of drugs grouped by shared targets. Bounds on the possible count and sampling uncertainty answer different questions. A zero-width difference in known hits can reflect identical picks.
* These data cannot establish patient benefit from an RNA score, tolerable harms, or repair of damage. [Summary data](recovery/summary.json) · [Original safety records](everyday/harms.csv) · [Trial sources](everyday/reports.csv).

Use the [original analysis environment and source directories](EVERYDAY.md). The first four commands only need the repository. The last two verify the original downloaded records against saved hashes.

```sh
python -B recovery.py --check
python -B recovery_pairs.py --check
python -B recovery_chart.py --check
python -B -m unittest test_recovery
python -B recovery_extract.py "$CACHE" --check
python -B recovery_links.py "$CACHE" "$PROTOCOLS" --check
```

</details>
