# Which group lost more spine density?

**Do not use outcome 17 for a drug comparison.** The [registry results](https://clinicaltrials.gov/study/NCT00386100?tab=results) and [sponsor’s clinical study report](https://www.gsk-studyregister.com/trials/AVT105913) disagree about the group labels. The report and [published study](https://pubmed.ncbi.nlm.nih.gov/21682834/) point toward greater loss with rosiglitazone added to metformin. We left all original values intact and set aside all 15 rows in that outcome, including four where our simple sign check alone gave no warning.

This diabetes trial tested the combination Avandamet against metformin alone. Metformin was titrated. Bone density was a secondary measurement in a subset of the participants. The table below concerns the 87 people per group evaluable from week 20, with earlier readings carried forward where needed. It is not a count of completed week 80 visits.

| Week 80 change from baseline | Rosiglitazone with metformin | Metformin alone | Reported difference in percentage points (95% interval) |
| --- | ---: | ---: | ---: |
| Registry spine groups, outcome 17 | +0.1% | −2.1% | −2.2 (−3.5 to −0.9) |
| Sponsor spine groups, Table 30 | −2.1% | +0.1% | −2.2 (−3.5 to −0.9) |
| Hip, registry outcome 18 and sponsor Table 31 | −1.5% | 0.0% | −1.5 (−2.3 to −0.7) |

The registry identifiers are OG001 for Avandamet and OG000 for metformin. We matched each week and subgroup using the analysis description before checking the sign. In 11 of 15 spine comparisons the posted group difference has the opposite sign from the model estimate. None of the other sites in that study had this problem. Adjustment or a reversed subtraction convention can explain an isolated discrepancy. Here the full report actually assigns the week 80 values to opposite groups. The postmenopausal week 20 line in Table 30 also has a malformed interval. We did not try to correct that line. [All checks](analysis_checks.csv)

The hip comparison was consistent. The femoral neck interval included zero. In the full safety population, 28 of 344 people on combination treatment and 27 of 334 on metformin had a serious event. Effects on blood sugar are a separate question. This substudy cannot estimate fracture prevention.

## Source copies checked on 16 December 2026

* [Clinical study report](https://filehosting-v2.pharmacm.com/api/Attachment/Download?tenantId=80217381&parentIdentifier=AVT105913&attachmentIdentifier=4ff402db-ca4c-4f55-8791-af26d37edb3e&fileName=gsk-avt105913-clinical-study-report-redact.pdf), AVT105913, Table 30 on printed page 63 and Table 31 immediately after. SHA-256 `6a92c77aef600d47f06ef8c056e29b03f9a21d67735bedc9890ac4916cbc8951`
* [Sponsor summary](https://filehosting-v2.pharmacm.com/api/Attachment/Download?tenantId=80217381&parentIdentifier=AVT105913&attachmentIdentifier=0e54b758-1276-43fc-ba04-2b94525f9a6a&fileName=20523.pdf), page 6. SHA-256 `d3ded9f3fea288b8f95e5fe141c9d7cb1f1dcf3469ae50cd00f2de3a36c548d4`
* [Registry snapshot and analysis instructions](REPLAY.md). Any later correction needs a fresh version check.
