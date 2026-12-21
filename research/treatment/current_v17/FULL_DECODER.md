# Did a longer prediction find a drug we missed?

**Yes. Zoledronic acid moved from third to first out of four.** We still identified only one of the two positive fracture results. The same two drugs made the cut when we shortened CellGemma’s answer or used measured tissue. This gives us a way to check our method. It adds no new use for a drug.

![Zoledronic acid rose to first and risedronate to second. The early read chose vitamin K1 and odanacatib. The short and long lists had one positive trial each.](../../../docs/decoder.svg)

The trial column describes a single outcome for each drug. The early read uses the predicted increase and decrease at the [first two positions](SECOND_GENE.md). The short and long versions decode different lengths of the **same three responses** for each drug. We used cells that break down bone. The [two direct comparisons against teriparatide](COMPARATORS.md) asked a different question.

## Which results mattered?

* **Zoledronic acid.** In the [chosen trial in men](https://www.nejm.org/doi/full/10.1056/NEJMoa1204061), 1.6% on zoledronic acid and 4.9% on placebo had a new spine fracture on imaging by two years. That’s about **three fewer per 100**. The study used 5 mg infusions at the start and a year later. Serious events affected 149/588 and 154/611 respectively. Heart attacks were more frequent (nine versus two). Investigators did not attribute them to the drug. These numbers cannot tell us how many people avoided pain or disability. Another [trial in a different population](https://clinicaltrials.gov/study/NCT02589600?tab=results) did not find fewer nontraumatic fractures per person-year (rate ratio 1.05, 95% interval 0.90 to 1.22).
* **Risedronate.** In the [two-year comparison](https://clinicaltrials.gov/study/NCT00619957?tab=results) of 35 mg weekly against placebo in men, the fracture estimate was 4.9% versus 7.7%. The interval for the relative risk ran from 0.245 to 1.932. The fracture result was secondary and uncertain. The primary outcome was spine density. Serious events were reported for 29/191 versus 15/93 in the blinded period.
* **Odanacatib** passed its fracture test but [increased stroke risk](https://pubmed.ncbi.nlm.nih.gov/31676222/). The two largest trials gave us both positive signals and included this harm. **Vitamin K1** remains unscored on the selected endpoint. Its separate [first-fracture result](EVERYDAY.md) was secondary. These drugs are not interchangeable.

[Trials, endpoints and time points](everyday/results.csv) · [Safety records](everyday/harms.csv) · [Populations](everyday/population.csv)

## Was the longer answer more reliable?

**No.** ParticleGAN and Google CellGemma made two different choices from the early read but found no extra positive trial. The early list had one positive and one unresolved result. The new list had one positive and one miss. Using trial size gave two positives. Across four drugs, we had two positives, one miss and one unknown. We needed at least five positives and five misses to compare methods reliably. Neither drug on the [separate primary-outcome list](multi/all_arms.csv) met that list’s test.

| Same four drugs, two picks | First | Second | Positive trials |
|---|---|---|---:|
| Earlier two positions | Vitamin K1 | Odanacatib | 1 |
| First 1,024 tokens | Risedronate | Zoledronic acid | 1 |
| Up to 8,192 tokens | Zoledronic acid | Risedronate | 1 |
| Same length, measured tissue | Risedronate | Zoledronic acid | 1 |
| Same length, simple compression | Zoledronic acid | Risedronate | 1 |
| Two largest trials | Odanacatib | Zoledronic acid | 2 |

**We tried to break the match.** In 54 responses including blanks, 48 still reached the longer limit. The median number of distinct recognized genes rose from 481 to 2,646. About 1,302 entries per long response repeated a gene. Giving each gene only its first appearance on each side of the list swapped the order of the picks. Also dropping genes given both signs removed zoledronic acid from the top two. Using just the first blank control kept zoledronic acid but substituted odanacatib for risedronate. We ran those extra checks after seeing the main results.

Each of the four drugs exceeded the gap between the blank controls on all three long ParticleGAN draws, including risedronate. The rank correlations between draws were −0.4, 0.2 and 0.8. Three draws do not give us three new drugs or trials. We would keep measured bone density and drug class in the next [fracture forecast](../fractures/FOLLOWUP.md) and compare them against a score using the [cells that form bone](FORMATION.md).

[Coverage and repeats](full_decoder/responses.csv) · [Individual draws](full_decoder/draw_scores.csv) · [Rank stability](full_decoder/stability.csv) · [Extra checks by rule](full_decoder/checks/results.csv) · [Blank comparisons](full_decoder/checks/drugs.csv)

## Verify the results

[Plan](FULL_DECODER_PLAN.md) · [Frozen choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/04d1bbcff8e61835fa372ee13ac31867fb0e758c) · [Extra checks](FULL_DECODER_CHECKS.md) · [Answers by drug](full_decoder/picks.csv) · [All methods](full_decoder/summary.csv) · [Comparisons](full_decoder/paired.csv) · [Decision](full_decoder/decision.json)

From this directory in the [project environment](README.md), use the [pinned Google model](https://huggingface.co/google/cellgemma-e4b/blob/6212145e0131d3744171739ea5232afc6aaa7c76/README.md) as `GEMMA`. We used the Tahoe decoder on constructed tissue profiles. These scores predict gene changes and have no calibrated clinical units. The drug prompt used 1 µM. Trial exposures are separate. The [saved token IDs](full_decoder/draws/) let you replay the work on CPU. The last three commands also compare the files with the original model and decode the saved responses again.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B full_decode.py --check
python -B full_rank.py --check
python -B full_eval.py --check
python -B full_sensitivity.py --check
python -B full_checks.py --check
python -B -m unittest test_full_decode test_full_checks
python -B full_infer.py "$GEMMA" --batch 6 --check
python -B full_decode.py "$GEMMA" --check
python -B full_sensitivity.py "$GEMMA" --check
```

For fresh sampling use a separate checkout, start with an empty `full_decoder/draws` directory and run `python -B full_infer.py "$GEMMA" --batch 6` on the recorded GPU setup. This command can resume existing batches. It writes a new inference record. Replays verify file hashes for the saved archive. A separate sample need not reproduce the same output bytes.
