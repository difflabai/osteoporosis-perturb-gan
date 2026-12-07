# BONE ZONE forecast for vertebral fractures after intensive care

The frozen ParticleGAN forecast is a **0.5350 risk ratio** for a new vertebral fracture on zoledronic acid versus placebo at 12 months after critical illness. The one-year HORIZON-PFT estimate for the same drug and an imaging-defined vertebral fracture is **0.40**. BONE ZONE enrolls women aged at least 50 and men aged at least 70 after ICU admission. Recovery, death and availability of follow-up imaging can all change what a one-year fracture comparison represents. [Trial registration](https://clinicaltrials.gov/study/NCT04608630) · [Trial protocol and statistical analysis plan](https://doi.org/10.1016/j.ccrj.2026.100173)

The source model combines clinical and imaging-based vertebral fracture outcomes. A later sensitivity analysis identified the clinical HORIZON training row and refitted that row using the trial’s imaging counts. [Endpoint verification and one-year results in ZONE](../early_visits/README.md)

The target is the registered **secondary** outcome of incident vertebral fracture assessed by lateral DXA at 12 months. Femoral-neck bone mineral density is the trial’s primary outcome. For this test we used the frozen vertebral-fracture model, whose bisphosphonate estimate was fitted using 11 studies of postmenopausal osteoporosis. Exponentiating its log risk ratio gives the prediction. The empirical estimate is 0.6075 and the equal-risk benchmark is 1. HORIZON-PFT’s year-one comparison recorded new vertebral fractures in 42/2,814 on zoledronic acid and 106/2,847 on placebo. We use the reported 0.40 relative effect. [FDA statistical review, Text Table 3](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2007/022080s000_StatR.pdf#page=7) · [Frozen vertebral model and validation](https://github.com/difflabai/osteoporosis-perturb-gan/tree/44e6eacaf4e7dfc086a656d30443b8d6628d51de/research/patient_outcomes) · [Archived model forecasts](vertebral_forecasts.csv)

Score the trial’s prespecified active-to-placebo risk ratio for incident vertebral fracture. If only arm counts are reported, use the crude risk ratio among participants with evaluable imaging in each arm and label it as such. Separate clinically apparent fragility fractures, mortality, missing scans and unblinding from the imaging endpoint. If only a combined denosumab/zoledronic acid contrast is available, leave this comparison unscored. The original model lacked training support for denosumab. Its class forecast cannot rank the two active drugs.

The primary model is closer than every simple comparator only for an observed risk ratio strictly between approximately **0.46751 and 0.57124**. The precision of the fracture result may be limited in a trial designed around bone mineral density.

## Scoring after publication

The Australian registry reports final enrollment of 238, last enrollment on February 27, 2026, and active follow-up without further recruitment. The investigators had revised the target to 330. ClinicalTrials.gov still showed 450 and recruiting at the time of the forecast. The arm-specific fracture outcomes were unavailable. [Australian registry](https://anzctr.org.au/Trial/Registration/TrialReview.aspx?ACTRN=ACTRN12621000085875) · [Fracture-count scenarios](../setting_evidence/README.md)

The dated registry extract records recruitment status, outcome, arms, planned enrollment and estimated completion when the predictions were frozen. We checked the registry, public trial materials and publications indexed under the registration. We found no numerical results for this target. The public Git commit records the predictions before scoring. [Registry extract](trial.json) · [All locked forecasts](forecasts.csv)

Use the prespecified outcome, time point, population and effect direction above. Report the estimate, its published interval and level, source date, analysis denominators, missing follow-up, and any material protocol changes. A different estimand or an undefined ratio leaves the forecast unscored. Compare absolute errors in the stated units. The primary prediction must be strictly closer than each simple reference for a point-estimate win. The challenger is exploratory. Check whether that conclusion holds across the published interval and rounding precision. A single prospective comparison is insufficient to establish a clinical treatment rule.

From the repository root, verify the committed forecasts offline. When a matching result appears, use the same command with `--estimate VALUE` and, when available, `--interval LOW HIGH` and `--resolution INCREMENT` (for example, 0.01 for a two-decimal report). Numerical scoring writes to standard output.

```sh
python3 research/replication_priorities/prospective/evaluate.py
```
