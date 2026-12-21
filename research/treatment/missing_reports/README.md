# Did atenolol protect the hip?

**Atenolol showed no clear hip benefit at two years.** Our screen found no repeat signal at two concentrations. In a separate trial of 420 women, hip density was higher than with placebo at six months. The difference was no longer clear at two years. Whether it prevents fractures remains unknown.

![Total hip density with atenolol was higher than with placebo at six months. There was no clear difference at two years. The effect on fractures remains unknown.](../../../docs/missing-reports.svg)

## What our models found

**We’d leave atenolol off the shortlist.** Among 161 drugs tested at two concentrations, the first measurements ranked it **111th** using the donor average and **112th** with ParticleGAN. Starting from CellGemma’s predictions, it ranked **33rd** and **34th** with the same two methods. The repeat gene measurements fell short at both concentrations, 1.11 and 3.33 µM. The separate growth screen raised no warning at either level.

| Concentration | CellGemma prediction | First measurement | Repeat measurement |
| --- | ---: | ---: | ---: |
| 1.11 µM | +0.162 | +0.025 | +0.014 |
| 3.33 µM | +0.073 | −0.029 | −0.012 |

We scored all three columns against the same ParticleGAN pattern. Higher scores mean a stronger shift away from that pattern. We set the [cutoff](../current_v17/repeated/cutoffs.csv) for **measured** scores at +0.126 using 203 other compounds. We only rank the [CellGemma predictions](../current_v17/more_levels/predictions.csv) against one another. Their scale can differ from that of the [measured scores](../current_v17/repeated/plates.csv.gz). These scores cannot be read as changes in bone density.

We used the lower score of each pair for the ranks. These [24-hour tests](../current_v17/PLATES.md) ask whether a drug changes gene activity in a direction that opposes the maturation of cells that break down bone. They cannot tell us whether someone will keep bone density or avoid a fracture. This comparison uses the [original predictions](../current_v17/more_levels/review.csv) and [repeat measurements](../current_v17/more_levels/chosen.csv). We checked the saved scores again after the [ParticleGAN 0.19.1 update](../current_v17/RELEASE.md). We did not train on this trial or score it as a model win.

## What changed at two years?

On 21 December we located [Khosla and colleagues’ conference report, SAT-037](https://academic.oup.com/jbmr/article/41/Supplement_1/i1/9022273) in the [2026 ASBMR meeting abstracts](https://doi.org/10.1093/jbmr/zjag152). The investigators randomized 420 postmenopausal women, median age 65.1, to atenolol (208) or placebo (212). They compared the change in total hip density over 24 months. Density initially held steady with atenolol and was higher than with placebo at six months. It then fell in both groups. The authors found no statistically significant difference at 24 months. That leaves the size of any benefit or harm uncertain.

**The timing matters.** A marker of bone breakdown fell at six months and returned to baseline by two years. Heart rate remained lower throughout. A change measured early can miss what happens to bone later. The report describes an analysis by original group assignment. We did not extract a numerical difference or interval from the graph. The abstract text gives no counts for withdrawals, harms or fractures.

**How we matched the trial.** The [APO registry entry](https://clinicaltrials.gov/study/NCT04905277) names Sundeep Khosla and lists sites at Mayo Clinic, Columbia and MaineHealth. The investigators, institutions, participant count, two blinded groups, daily 50 mg atenolol arm, follow-up and primary measurement agree. The [consent form](https://cdn.clinicaltrials.gov/large-docs/77/NCT04905277/ICF_000.pdf) also describes the six-month scans and vitamin D provision. The abstract gives neither a registration number nor the route. We infer the link and keep it separate from fully verified comparisons. As of 21 December the registry had no results table.

**What about the wrist?** In an [earlier study](https://www.jci.org/articles/view/122151), 165 women were randomized, 155 received treatment and 129 finished. The main question concerned bone turnover. At 20 weeks density at one wrist site rose by 3.6% relative to placebo with atenolol and 2.9% with nebivolol. Both comparisons used the same placebo group. There was no clear advantage at the adjacent wrist site, femoral neck or spine. Four of 30 people who started atenolol could not tolerate it, compared with none of 31 on placebo.

We looked up each drug after a [study involving bisoprolol](../active_comparisons/README.md). There is no basis here for transferring an atenolol finding to a related drug. Our [comparison of fracture records](../follow_up_groups/README.md) could not isolate fractures caused by fragile bones.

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
| With a usable comparison including the provisional hip match | 2 |
| Of these, comparisons whose source we found outside the automatic links | 1 |
| Different medicines in the usable comparisons | 1 |
| Medicines with at least one comparison in our main tables | 13 → 14 |
| Of the 5 medicines on our lab test list, how many gained a usable comparison? | 0 |

The [original review](trials.csv) found one study. We count the later conference report separately in a [21 December update](hip.csv). Without the inferred match, the number of studies falls back to one. The number of drugs with evidence stays the same. We did not pool the wrist and hip results or count them as replications.

The [selection plan](PLAN.md) and [review list](review_set.csv) preceded the new outcome extraction. We had already seen trial metadata and some familiar results. This targeted review can find missing evidence. It cannot estimate which model is most accurate. There are more matches than we reviewed. We treated trial results as clinical context only. A publication cannot fill a missing measurement of gene activity or cell growth.

We count a study once if we can identify the treatment and control, match the population to the question and compare an outcome at the same time. For bone health we also include bone density in postmenopausal women, separately from fracture prevention. In COPD we distinguish airflow and exercise measures from symptoms, flares and admissions. For Alzheimer’s we separate symptom relief from prevention and decline. A study can include several medicines or measure more than one outcome. Each record gets one label for the most relevant comparison. We kept mixtures, other patient groups and short drug-level tests out of the count. The [original rules](PLAN.md) require confirmation of the treatment route. Our update allows one provisional exception for the hip abstract and keeps all original files unchanged.

A first comparison means the drug was absent from the [earlier main tables](../active_comparisons/medicines.csv), including the most recent review of active treatments. We track narrower measurements separately. We do not imply that the paper, patients or result are new. Absence here means we could not verify a comparison within this search. These studies do not justify changing treatment.

## Check a decision

* [Every reviewed trial](updated/trials.csv) includes the study link, group sizes where available, follow-up, harms, uncertainty and sources. [Decisions by drug](updated/medicines.csv) distinguish aliases. [Coverage by list](updated/coverage.csv) counts each medicine once per list. [Unresolved list differences](differences.csv) still need lab measurements.
* [Search log](directory.csv) · [Name matches](matches.csv) · [Automatic paper links](links.csv) · [Original manual review](adjudication.csv) · [Provisional hip result](hip.csv) · [Checksums](SHA256SUMS)
* [ClinicalTrials.gov](https://clinicaltrials.gov/data-api/about-api) release 2026-12-17T10:00:07. See [query fields and filter](registry.py). One condition per search, 1,000 studies per page, following each next page token. The compressed archive keeps the search labels, study identifiers, dates, intervention names, result or derived publication IDs, PubMed accession links and input hashes. Search digests use sorted compact UTF-8 JSON with one final newline. Detail hashes use the same convention. PubMed digests cover the serialized XML record.
* We used the [existing name search](../other_trials/search.py) with known collisions removed. For every matched record we checked result and derived citations and searched PubMed by trial ID with the [secondary identifier field](https://pubmed.ncbi.nlm.nih.gov/help/#si). We verified the accession in the article, then checked the subset manually using registration numbers, sponsors, titles and study design. An automatic link can point to a methods paper or a secondary analysis. We kept those links separate from the article used.
* To replay offline, run these commands in this directory. The checks cover the stored search, trial counts, links, aliases and report. The clinical readings are manual inputs and need human review against the sources.

```sh
sha256sum -c SHA256SUMS
sha256sum -c updated/SHA256SUMS
python3 -B compare.py --check
python3 -B compare.py --updated --check
python3 -B -m unittest test_reports
```
