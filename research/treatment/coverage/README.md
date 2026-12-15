# What did the missing data change for osteoporosis?

A second drug database let us compare **11 more medicines**. All 11 fell short. Separate studies of **azacitidine** changed the lab result depending on how the medicine entered the body. It has no demonstrated fracture benefit in this search and can [lower blood cell counts](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=3495a71a-cc04-4776-851f-f185956f32af).

## Why one peak changed the answer

ParticleGAN put **azacitidine** fourth and fifth in two searches. Its gene readings in leukemia cells passed at 3.33 and 10 µM, with one signature per level from the same series. Both had adequate growth in the separate cancer cell test. A free peak of at least 10 µM would therefore meet our two checks. The next lower gene reading, at 1.11 µM, missed. These are [observations after 24 hours](../repurpose/concentrations.csv), with no measurement of how long drug remained in the culture.

| Human reference | Route | Estimated free peak in blood | Both checks |
| --- | --- | ---: | --- |
| [Japanese study, nine patients per route](https://pmc.ncbi.nlm.nih.gov/articles/PMC11158173/) | IV | 15.03–16.05 µM | Yes, using the mean peak |
| Same study | Under the skin | 4.04–4.31 µM | No |
| [Second study, six adults](https://www.ema.europa.eu/en/documents/assessment-report/vidaza-epar-public-assessment-report_en.pdf#page=18) | IV | 9.91–10.59 µM | Depends on binding |
| Same study | Under the skin | 2.70–2.89 µM | No |
| [Label reference for drug interactions](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/208216s007lbl.pdf#page=15) | IV | 9.33–9.96 µM | No |

We applied a published [6–12% serum binding range](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=0e95e33f-8aba-4f19-b332-2416580d358b) to each reported total peak. That range comes from a separate source. It describes uncertainty about binding alone. The patients had a blood disorder, and concentrations varied between people. The label figure may reuse study data. These rows are comparisons of references, not separate votes.

**A peak can be very brief.** The Japanese study reports a mean IV half-life of about 26 minutes. It also gives a mean total exposure of 1,440 ng·h/mL. Divide by the parent molecular weight (244.207) to get 5.90 µM·h. Even if all drug were free, the mean time at or above 10 µM cannot exceed 5.90 ÷ 10 hours, or **about 35 minutes**. This bound uses the area under the concentration curve after one administration. It requires no assumption about the shape of that curve. It does not measure bone exposure, intracellular effects or how long a gene change lasts.

A [separate bone cell test](../repurpose/README.md#what-about-cells-that-form-bone) measured a formation marker and metabolic activity. It cannot tell us how much bone was preserved. The next useful result would show that a short exposure reduces bone breakdown without impairing new bone formation. This is a reason to study the response, with no case here for using azacitidine for osteoporosis.

## What about the other three possibilities?

- **Decitabine** needed at least 1.11 µM. The [selected IV study](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=358764ca-4c69-d516-af0c-bf8a348d26ca) gives at most 0.645 µM.
- **Lapatinib** needed 10 µM. Its [mean steady-state peak and binding](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=eee37f88-ec6a-4c30-b8aa-e2c71f93088c) put the estimate below 0.042 µM.
- **Pralatrexate** remains unresolved. The [PDX-008 report, Table 2](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2009/022468s000_ClinPharmR.pdf#page=16) gives separate peak means for two forms of the drug. The mean peak of their sum must lie between the larger mean and the sum of both means. Applying the [approximate 67% binding](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9f3d9c4d-9386-4451-b712-0fbdc5478d8f) gives 2.306–4.019 µM. The rule switches from a passing pair to a miss at 2.30769 µM and gives a growth warning above 3.33333 µM. Binding uncertainty alone can change the result. We need a matched measurement of both forms together.

## Where more data would help

In the [original search](../repurpose/PROTOCOL.md), **71 of 186 medicines** had two lab measurements within an estimated peak level of free drug in blood. We asked which missing number could change that decision. We replayed the original rule at every possible peak, without making up any measurements.

| What kept us from completing the original check? | Medicines |
| --- | ---: |
| All tested levels exceeded the original estimate | 33 |
| The only qualifying level missed the gene target | 22 |
| Missing peak and too few lab levels | 1 |
| No possible peak selects a pair meeting the gene target | 53 |
| Every pair meeting the gene target has a growth warning | 2 |
| A suitable peak could leave only growth data missing | 0 |
| A suitable peak could satisfy both checks | 4 |

Those last five rows divide the **60 missing blood estimates**. Only 4 could change the decision by supplying a peak alone. New cell measurements could change which pair the rule chooses for any medicine. A single in-range level that missed cannot be rescued by adding only a lower reading.

## What the second database adds

We matched [e-Drug3D](https://doi.org/10.5281/zenodo.17063565) using the full chemical identity. It supplied **16 missing estimates** of free blood levels. Of these, **11** allowed a two-level comparison. All 11 missed on gene activity. These are existing lab readings paired with another estimate. No new patients or lab observations were added.

We used the second database only when the first lacked a peak. Of 37 medicines with values from both sources, 3 differed by more than tenfold. The typical ratio of the larger estimate to the smaller was 1.542. Formulation, timing, rounding and patient groups can differ. Using the second estimate in place of an existing one would allow 2 additional comparisons that missed. We report those separately. A total blood level alone does not establish free drug exposure.

## Check our work

[Study plan](PROTOCOL.md) · [Decision for every medicine](audit.csv) · [Every possible peak interval](intervals.csv) · [Second reference](reference.csv) · [Human study records and sources](human.csv) · [Study calculations](studies.csv) · [Counts](summary.json)

The rule selects the highest measured level no higher than the peak, then the highest at most half that level. The interval file includes the left endpoint and excludes the right. A blank upper endpoint means no upper limit. Concentrations are in µM. Where binding is given as an inequality we use conservative bounds. Only the separate compiled reference takes its percentages at face value. An interval that includes both passing and failing possibilities stays unresolved.

Run `python3 -B audit.py --check`, `python3 -B studies.py --check` and `python3 -B test_coverage.py` here. These checks need only the standard library. To rebuild the secondary reference, download `e-Drug3D_2118.zip` and `e-Drug3D_2118_PK.csv` from the [pinned record](https://zenodo.org/records/17063565) and run `python reference.py DIRECTORY` with RDKit 2025.9.6. Both input hashes are checked.
