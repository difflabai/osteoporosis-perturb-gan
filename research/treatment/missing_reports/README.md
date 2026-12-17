# Did atenolol protect the hip?

**Atenolol improved bone density at one wrist site.** We found a two-year hip study in 420 women, but couldn’t verify its results. Whether atenolol prevents fractures remains unknown.

![Density at one wrist site increased by 3.6% relative to placebo at 20 weeks. No clear change at the femoral neck. The two-year total hip result is missing.](../../../docs/missing-reports.svg)

We looked up the individual drugs after a study of bisoprolol raised a question about related medicines. Atenolol gained its first bone density comparison in our main table. It had fallen short in our lab screen. In the 20-week study of postmenopausal women, bone density improved at one wrist site. There was no clear benefit at the top of the thigh bone or the spine. Four of 30 people who started atenolol could not tolerate it, compared with none of 31 on placebo.

**The two trials answer different questions.** The [first study](https://www.jci.org/articles/view/122151) randomized 165 women according to its enrollment diagram. Of these, 155 started treatment and 129 finished. The abstract uses 155. The main question concerned markers of bone turnover. Bone density was another measure. At the wrist end of the radius, the difference from placebo was 3.6% for atenolol and 2.9% for nebivolol. The same people provided the placebo comparison. There was no clear advantage at the adjacent radius site, femoral neck or spine.

The [second study](https://clinicaltrials.gov/study/NCT04905277) completed follow-up in February 2026 according to the registry. The main question concerned total hip density after 24 months. We found no posted table or verified paper giving the answer. Even an improvement there would leave fracture risk to be tested. We give no credit to bisoprolol or other drugs in the same family for an atenolol result.

**What we set aside.** A [small trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC5310667/) reported higher density at the top of the thigh bone with a mixture of melatonin, strontium and two vitamins. It cannot tell us which ingredient helped. We kept [diabetes](https://pubmed.ncbi.nlm.nih.gov/28515791/) and [thyroid](https://pubmed.ncbi.nlm.nih.gov/31702015/) studies separate. They recruited for other conditions. The thyroid analysis includes another trial record. There is no clean way to assign its full sample to this trial.

Neither final ParticleGAN list gained a match here. A CellGemma name match pointed to nicotinamide riboside, a different compound from the niacinamide on the list. None of the 18 unresolved drug results that could change the list comparison had a trial match.

## How much did this add?

| Step | Count |
|---|---:|
| Randomized records without a posted results table, including terminated studies | 882 |
| At least one matched medicine name or alias | 34 |
| With a registry or PubMed link among those matches | 13 |
| Different papers linked automatically | 18 |
| Trial records chosen for a closer look, with or without links | 8 |
| With a usable comparison for this review | 1 |
| Of these, comparisons whose source we found outside the automatic links | 0 |
| Different medicines in the usable comparisons | 1 |
| Medicines with at least one comparison in our main tables | 13 → 14 |
| Of the 5 medicines on our lab test list, how many gained a usable comparison? | 0 |

The [selection plan](PLAN.md) and [review list](review_set.csv) preceded the new outcome extraction. We had already seen trial metadata and some familiar results. This targeted review can find missing evidence. It cannot estimate which model is most accurate. There are more matches than we reviewed. We treated trial results as clinical context only. A publication cannot fill a missing measurement of gene activity or cell growth.

We count a study once if we can identify the treatment and control, match the population to the question and compare an outcome at the same time. For bone health we also include bone density in postmenopausal women, separately from fracture prevention. In COPD we distinguish airflow and exercise measures from symptoms, flares and admissions. For Alzheimer’s we separate symptom relief from prevention and decline. A study can include several medicines or measure more than one outcome. Each record gets one label for the most relevant comparison. We kept mixtures, other patient groups, short drug-level tests, uncertain links and incomplete reports out of the count.

A first comparison means the drug was absent from the [earlier main tables](../active_comparisons/medicines.csv), including the most recent review of active treatments. We track narrower measurements separately. We do not imply that the paper, patients or result are new. Absence here means we could not verify a comparison within this search. These studies do not justify changing treatment.

## Check a decision

* [Every reviewed trial](trials.csv) includes the study link, group sizes where available, follow-up, harms, uncertainty and sources. [Decisions by drug](medicines.csv) distinguish aliases. [Coverage by list](coverage.csv) counts each medicine once per list. [Unresolved list differences](differences.csv) still need lab measurements.
* [Search log](directory.csv) · [Name matches](matches.csv) · [Automatic paper links](links.csv) · [Manual review](adjudication.csv) · [Checksums](SHA256SUMS)
* [ClinicalTrials.gov](https://clinicaltrials.gov/data-api/about-api) release 2026-12-17T10:00:07. See [query fields and filter](registry.py). One condition per search, 1,000 studies per page, following each next page token. The compressed archive keeps the search labels, study identifiers, dates, intervention names, result or derived publication IDs, PubMed accession links and input hashes. Search digests use sorted compact UTF-8 JSON with one final newline. Detail hashes use the same convention. PubMed digests cover the serialized XML record.
* We used the [existing name search](../other_trials/search.py) with known collisions removed. For every matched record we checked result and derived citations and searched PubMed by trial ID with the [secondary identifier field](https://pubmed.ncbi.nlm.nih.gov/help/#si). We verified the accession in the article, then checked the subset manually using registration numbers, sponsors, titles and study design. An automatic link can point to a methods paper or a secondary analysis. We kept those links separate from the article used.
* To replay offline, run these commands in this directory. The checks cover the stored search, trial counts, links, aliases and report. The clinical readings are manual inputs and need human review against the sources.

```sh
sha256sum -c SHA256SUMS
python3 -B compare.py --check
python3 -B -m unittest test_reports
```
