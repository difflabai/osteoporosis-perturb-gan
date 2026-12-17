# Check the two-study comparison

[Decision](README.md) · [Recorded plan](PLAN.md) · [Additional source checks](FORMS.md) · [Individual estimates](effects.csv) · [Two-study results](combined.csv)

17 December 2026. This is a retrospective comparison of specific candidates. The [33 lists](../../rounds/2026-12-15-products/picks.json) were already fixed. These clinical findings do not replace missing gene measurements or score model predictions against new clinical labels.

## Sources

* Study 1 is [REFLECT-2](https://clinicaltrials.gov/study/NCT00348309?tab=results), sponsor [AVA102672](https://www.gsk-studyregister.com/trials/AVA102672). Study 2 is [REFLECT-3](https://clinicaltrials.gov/study/NCT00348140?tab=results), sponsor [AVA102670](https://www.gsk-studyregister.com/trials/AVA102670). Participants were randomized within each trial. We compared the two active groups separately with their own placebo. The same placebo people appear in both dose comparisons. Never add those comparisons to obtain a sample size.
* [REFLECT-1](https://clinicaltrials.gov/study/NCT00428090?tab=results), sponsor [105640](https://www.gsk-studyregister.com/trials/105640), tested monotherapy over 24 weeks. It also included a donepezil group. We retain its counts separately. The longer studies tested addition to existing medication. The [paper](https://pubmed.ncbi.nlm.nih.gov/21592048/) gives randomized totals of 1,496 and 1,485. The [registry flow and safety groups](participants.csv) list 1,479 and 1,468 starting treatment. They are not the same denominator as the people with a particular score at a given visit.
* [Registry terms](terms.csv) are grouped by fracture, fall and peripheral swelling. The swelling term is a descriptive safety check added after reviewing the records. For each family in each arm use the largest count and sum capped at the common denominator to [bound the number of people](bounds.csv) with at least one listed event. For each comparison use the lowest possible active fraction minus the highest placebo fraction, then reverse the choices. These [ranges](ranges.csv) express ambiguity in overlap, not sampling uncertainty. Nonserious reports have a 5% listing threshold. Missing terms stay blank. Safety windows can differ. Study 1 reports up to 48 weeks, study 2 up to week 54 including follow-up and study 3 up to 24 weeks. There is no pooling of registry terms.

[extract.py](extract.py) reads the “Any event” and “Hip” rows from the full population in the treatment phase, separately from pre-treatment injuries, other phases and subgroup analyses. Check [the counts](form.csv) against Table 8.46 on PDF page 3854 and section 8.7 in study 1, Table 8.49 on page 4072 and section 9.7 in study 2, and Table 8.47 on page 3036 and section 8.8.3 in the shorter trial. The first two narratives record 48 and 54 events but 44 and 49 people affected. The counts based on spontaneous adverse-event reports can differ. A person can have multiple fractures, and the presence of a fracture does not establish that it was caused by osteoporosis.

For the [absolute changes](absolute.csv) use the difference in affected fractions per 1,000 with Newcombe intervals from Wilson score limits. This estimates the risk observed over the treatment period. It is not adjusted for time on treatment, early exit or competing death. For positive counts use a log risk ratio with variance 1/a − 1/n + 1/b − 1/m for affected counts a, b and group sizes n, m. We do not add a constant to the zero count in the 24-week study. Neither this study nor direct density measurements are included in the two 48-week risk estimates.

The [short DXA study](https://clinicaltrials.gov/study/NCT00609362?tab=results) counted 57 assigned people. The [paper](https://pubmed.ncbi.nlm.nih.gov/21367933/) reports measurements in 53 at the femoral neck (−1.34% versus +0.28%, p = 0.055). The [longer study](../other_trials/SOURCE_CHECKS.md) used a different population and a different site, the total hip. We used outcome 18, analysis 1, the full population in the bone subset at week 80. Its 95% interval was −2.3 to −0.7 percentage points. Keep the disputed spine results out. None of these density changes is a fracture count.

## How we combined the studies

The same effect in both trials is a simplifying assumption. [analysis_core.py](analysis_core.py) compares two estimates with inverse-variance weights. For published intervals we approximate the standard error by their width divided by 3.92. We use the natural log scale for ratios and the original scale for differences. The first-versus-second columns give the difference between the two trials’ treatment contrasts, or their ratio for ratios. Uncertainty in that contrast uses the sum of the study variances. Each original estimate also gives the result when the other trial is left out.

For different true effects, solve the Paule–Mandel equation with two studies. Subtract the sum of the two sampling variances from the squared difference in estimates. Use half of the positive part for the between-study variance. Add that to each sampling variance and recompute the weights. The modified Hartung–Knapp interval uses the weighted residual sum of squares per degree of freedom, floored at one. With one degree of freedom the two-sided critical value is about 12.71. Very wide limits reflect weak information. Even two similar point estimates cannot settle whether the effects really agree. See the [Cochrane handbook on meta-analysis](https://training.cochrane.org/handbook/current/chapter-10). All intervals are nominal, with no control across outcomes. No individual records were used.

## Run locally

With Python 3.11, curl and Poppler’s pdftotext, run these commands in this directory. The first check uses only the aggregate files here. The next command downloads the specified public reports into a private working directory and regenerates tables after checking the hashes. The sponsor PDFs total about 122 MB. The extractor reads only the named summary tables. Registry downloads use the field selection and canonical JSON format of the [earlier search](../direct_trials/fetch.py). The input records match the 15 December ClinicalTrials.gov snapshot. Online records can change. If they do, inspect the update before mixing versions. [Registry terms](https://clinicaltrials.gov/terms-conditions)

```sh
python3 -B verify.py
cache=$(mktemp -d)
python3 -B compare.py "$cache"
git diff --exit-code -- '*.csv'
```
