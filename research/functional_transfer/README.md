# Can collagen release predict bone resorption?

Keep direct measurement of resorbed bone area in a drug retest. The primary ParticleGAN had the lowest error on four held-out drugs, but it predicted a pit-area IC50 of about 40 nM for AAR494. The observed value was 127 nM with a 105 nM standard error. Changing the model did not resolve this borderline assay decision.

Six unique chemical identities from two related V-ATPase inhibitor papers supplied development pairs. The first paper’s functional assay counts excavations per bone slice. ChEMBL describes the second endpoint more generally as bone resorption. The reserved paper measures area resorbed in a separate 17-day human osteoclast system. Different readouts, laboratories and chemical families are all part of this transfer. The four reserved means each come from three independent dose-response curves with quadruplicate measurements. The paper does not establish distinct donor counts for those curves. [First development series](https://pubmed.ncbi.nlm.nih.gov/9572882/) · [Second series](https://pubmed.ncbi.nlm.nih.gov/9934482/) · [Reserved study, Figure 5](https://doi.org/10.1186/1479-5876-2-6) · [Potencies, activity identifiers and development structures](potencies.csv)

## Held-out estimates

| Method | Mean absolute error | True positives | False positives | False negatives |
| --- | ---: | ---: | ---: | ---: |
| Use the proxy directly | 0.302 | 2 | 1 | 0 |
| Development-compound median | 0.412 | 2 | 2 | 0 |
| Ridge regression | 0.214 | 2 | 1 | 0 |
| Unified v17 primary | 0.190 | 2 | 1 | 0 |
| Unified v17 challenger | 0.190 | 2 | 1 | 0 |

Error is measured in log10(nM). Counts are per measured drug and dose. Compared with ridge, the primary model’s error difference was -0.024, with a paired whole-compound bootstrap 95% interval of -0.180 to +0.175. Both frozen models missed the promotion rule. The interval describes variation across only 4 held-out compounds and treats their published assay values as fixed. [Prespecified decision](PROTOCOL.md) · [Per-compound errors](errors_by_compound.csv) · [Ranks, classification and uncertainty](scores.json)

## What the measurements change

| Reserved intervention | Collagen IC50, nM | Pit-area IC50, nM | Cell-number IC50, nM | Primary forecast for pit area, nM |
| --- | ---: | ---: | ---: | ---: |
| E-64 | 4 | 17 ± 2 | >1,000 | 13.5 |
| Raloxifene | 46 | 29 ± 13 | 17 | 40 |
| AAR494 | 56 | 127 ± 105 | >1,000 | 40 |
| Zoledronic acid | 182 | 173 ± 127 | 102 | 180 |

E-64 and AAR494 reduced resorption at lower concentrations than those required to halve osteoclast number. Cell counts alone cannot adjudicate toxicity. The table preserves the uncertainty around the source means. Both v17 settings and ridge recovered the two point-estimate hits and incorrectly classified AAR494. Zoledronic acid missed the laboratory cutoff and has direct clinical evidence of fracture prevention. [Reserved assays](https://doi.org/10.1186/1479-5876-2-6) · [Individual forecasts](scored_forecasts.csv)

In the three-year HORIZON Pivotal Fracture Trial in postmenopausal osteoporosis, hip fractures occurred in 1.4% with zoledronic acid and 2.5% with placebo. Serious atrial fibrillation was recorded in 50 versus 20 patients. The separate MORE trial found new vertebral fractures in 6.6% with raloxifene 60 mg and 10.1% with placebo over three years. Its nonvertebral fracture result was inconclusive and pooled raloxifene arms had increased venous thromboembolism (RR 3.1, 95% CI 1.5–6.2). These trials answer different site-specific questions. Differences in their placebo risks preclude direct ranking between drugs. [HORIZON](https://doi.org/10.1056/NEJMoa067312) · [MORE](https://pubmed.ncbi.nlm.nih.gov/10517716/)

For a repurposing experiment, the strongest additional signal here is the separate SSTR2 study. Octreotide at 10 nM reduced resorption by mature human osteoclasts, with blockade by a receptor antagonist. The immediate-release product label reports peak total plasma concentrations of 5.2 ng/mL in healthy volunteers and 2.8 ng/mL in acromegaly after a 100 µg subcutaneous dose, approximately 5.1 and 2.8 nM active peptide. The plasma half-life is about 1.7–1.9 hours. Continuous culture exposure and transient plasma exposure are different. A decision-changing retest would measure free exposure, resorption and bone formation under the observed concentration-time range, with separate donor estimates. Fracture outcomes and tolerability in postmenopausal osteoporosis are unresolved. [Human osteoclast study, Figure 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC10806178/) · [Product pharmacokinetics and harms](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/019667s078lbl.pdf)

The transcribed Figure 5 values can be checked in the [original article XML](https://pmc-oa-opendata.s3.amazonaws.com/PMC394349.1/PMC394349.1.xml), SHA-256 `a82dc4829d735c485085dd9bb3d824b01c14573890864d200ba284025f9f9b85`.

The development activity IDs map to assays CHEMBL757692/757693 and CHEMBL842634/842632. We joined exact molecule and document and retained equality IC50 results in nM. The six recorded structures belong to the related indole series and differ from the four named interventions. [ELISA records](https://www.ebi.ac.uk/chembl/api/data/activity.json?assay_chembl_id=CHEMBL757692) · [Pit-count records](https://www.ebi.ac.uk/chembl/api/data/activity.json?assay_chembl_id=CHEMBL757693) · [Second ELISA](https://www.ebi.ac.uk/chembl/api/data/activity.json?assay_chembl_id=CHEMBL842634) · [Second resorption assay](https://www.ebi.ac.uk/chembl/api/data/activity.json?assay_chembl_id=CHEMBL842632)

## Human trial coverage

The osteoporosis queries returned zero registrations for E-64, AAR494 and octreotide, and 14 for the related cathepsin K inhibitor odanacatib. Nine odanacatib records posted results. LOFT resolves why pit suppression alone makes a poor treatment-selection rule. In 16,071 randomized women, odanacatib reduced hip fractures (0.8% versus 1.6% with placebo) while increasing stroke (1.7% versus 1.3%, HR 1.32, 95% CI 1.02–1.70). The mechanism merits a bone-function control. The adverse effect of one compound does not establish the risk of every inhibitor. [LOFT trial results](https://clinicaltrials.gov/study/NCT00529373?tab=results) · [Peer-reviewed fracture and stroke outcomes](https://pubmed.ncbi.nlm.nih.gov/31676222/)

Octreotide has an additional human check outside the disease query. A randomized crossover experiment in 15 people found that octreotide alone acutely increased circulating bone-turnover markers and PTH. Systemic endocrine effects can change the direction seen in isolated osteoclasts. This lowers the priority of systemic repurposing and makes exposure-matched, coupled bone formation and resorption the relevant test if the hypothesis is pursued. No fracture effect can be inferred from this acute study. [Human crossover experiment](https://pubmed.ncbi.nlm.nih.gov/14557467/)

ClinicalTrials.gov search snapshot from December 5, 2026. Counts include database query matches at any recruitment status. The search omits trials indexed only elsewhere or under other names. The saved study rows distinguish registration from posted results. To refresh the snapshot, run `registry.py <output_directory>` with Python. [Exact search terms](registry_queries.json) · [Counts and query URLs](registry_counts.csv) · [Returned studies and endpoints](registry_studies.csv)

## Reproduce the comparison

Each run uses the ALZ Unified v17 adapter and the ParticleGAN 0.16.2 wheel. The two reference transport settings, two seeds, 3,000 updates and separate training and sampling jitter are recorded in the parent attempt. Both settings gave identical functional forecasts at matched seeds in this dataset. Checkpoints record release, input hashes, effective optimizer rates and development error at 300, 1,000 and 3,000 updates. The fit reads development pairs and the reserved proxy only. The scorer alone joins predictions with the reserved measurements. The separate protocol and forecast commits record the order of this retrospective analysis. [Exact formulation](../patient_outcomes/formulation.json) · [Checkpoints](fits) · [ParticleGAN release](https://pypi.org/project/particlegan/0.16.2/)

From the repository root, run these commands in a clean Python 3.11 environment. The second command regenerates the inputs, replays all four checkpoints and scores the predictions. Add `--refit` to retrain from scratch.

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/functional_transfer/reproduce.py
```
