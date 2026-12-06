# Which osteoporosis candidates have evidence of fracture prevention?

The first entry in the confirmation table is technetium **Tc-99m** medronate, a diagnostic bone tracer. Clinical studies of the therapeutic product Yunke used **Tc-99** methylene diphosphonate. Keep the two products distinct. Of the interventions examined here, IV zoledronic acid has direct randomized evidence of fewer new clinical fractures after hip fracture. Its result also reveals a limitation of the functional screen. [Confirmation table](../../results/catalog_screen/confirmation_ranking.csv) · [Diagnostic label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=703d347c-e240-408a-b69d-9713e958a201) · [Fracture trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC2324066/)

| Catalog candidate | Worst repeat rank | Evidence and decision |
| --- | ---: | --- |
| Technetium Tc-99m medronate | 6 | About half of an IV diagnostic dose remains in the skeleton during the first 24 hours. The label reports distribution of radioactivity. Therapeutic suppression of resorption and prevention of fractures require separate measurements. [Diagnostic label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=703d347c-e240-408a-b69d-9713e958a201) |
| Catalogue entry labeled sodium gluconate | 7 | The encoded structure differs from the registered sodium gluconate molecule. The historical rank cannot support a treatment claim for the marketed salt. [Structure audit](../molecular_counterscreen/README.md) · This sodium salt is a constituent of IV electrolyte replacement fluid. That formulation supplies no evidence for a fracture-prevention effect of isolated sodium gluconate. Keep the identity separate from calcium gluconate. [Plasma-Lyte A label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6ec9e61c-2c26-402f-8604-f446b2e34058) |
| Carboplatin | 7 | Dose-limiting marrow suppression materially affects the benefit–harm balance for chronic prevention. The screen supplies neither a matched antiresorptive concentration nor a tolerable exposure with fracture benefit. [Carboplatin label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=4c89cedc-e48b-445c-ad05-54dbe60e4fb0) |

All three missed the original repeat qualification rule. The v17 assay measures collagen release and resorbed area. Its development and test sets contain no matched proxy inputs for these three catalog products. [Original confirmation rules and ranks](../../results/catalog_screen/confirmation_ranking.csv) · [Measured potencies and chemical identifiers](../functional_transfer/potencies.csv)

## What is known about therapeutic Tc-99?

- A four-arm randomized study of 112 postmenopausal patients compared regimens with a common background of pulsed electromagnetic field treatment, calcium and active vitamin D. At six months the Yunke-plus-background arm reported pain relief in 64.3%, versus 28.6% with background alone (28 per arm). This is a symptom result. The abstract reports bone density and offers no incident fracture count. Its two values for pain relief in the four-component arm disagree, so we used the stated A and D arms. [Randomized study](https://pubmed.ncbi.nlm.nih.gov/38357942/)
- In a nonrandomized study of postmenopausal women with differentiated thyroid cancer receiving TSH suppression, 70 received Tc-99 and 72 received alendronate. At 12 months mean lumbar BMD increased 4.2% and 5.1%, respectively. No fractures were observed in either group. Upper gastrointestinal events occurred in 0/70 and 6/72. The absence of fractures in both groups leaves comparative prevention unresolved. Prospective incident fragility fractures, function and harms against an established antiresorptive would change the development decision. [Full study, Tables 2 and 4 and safety results](https://doi.org/10.2147/CMAR.S354471) · [Study registration](https://clinicaltrials.gov/study/NCT02304757)

## What would a 100 nM screen have missed?

For zoledronic acid, the independent human osteoclast experiment measured a collagen-release IC50 of 182 nM and pit-area IC50 of 173 ± 127 nM (mean ± SE). The primary v17 forecast was about 180 nM. The point estimate and forecast both miss the screen’s 100 nM cutoff. Ridge forecast approximately 128 nM and reaches the same decision. The magnitude of the experimental uncertainty matters here. [Original functional comparison and measurements](../functional_transfer/README.md)

In HORIZON, 2,127 adults were randomized after surgical repair of a low-trauma hip fracture. Estimated 24-month risk of another clinical fracture was 8.6% with IV zoledronic acid versus 13.9% with placebo (difference −5.3 percentage points, hazard ratio 0.65, 95% CI 0.50–0.84). The trial reports Kaplan–Meier risks. Both groups received vitamin D and calcium. Fever and musculoskeletal symptoms were among the common adverse effects after treatment. Use incident fracture outcomes to set the clinical reference and retain the resorption cutoff for its narrower assay question. [HORIZON trial, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2324066/)

## Reproduce the comparison

This retrospective audit used sources checked on December 5, 2026. It starts from the nominated catalog rows in the pinned source table. It compares their exact recorded names, ignoring case, with every development and held-out identity in the functional assay. The panel was chosen for this review. It does not estimate predictive performance across the full catalog. A missing match means that the archived model inputs contain no such record. Each clinical contrast retains its population, endpoint and comparator in the source report. Rounded arm rates yield approximate differences. Blank denominators identify published summary measures and are never used as patient counts. [Panel and source digest](panel.json) · [Arm values and primary sources](clinical.csv) · [Calculated contrasts and matching assay rows](audit.json)

From the repository root, use the pinned environment in [the v17 requirements](../patient_outcomes/requirements.txt) and run the commands below. The first replays both ALZ Unified v17 settings and both seeds with ParticleGAN 0.16.2. The second verifies the formulation and checkpoint input digests and rebuilds the clinical contrasts offline.

```sh
python -B research/functional_transfer/reproduce.py
python -B research/candidate_translation/audit.py
git diff --exit-code -- research/functional_transfer research/candidate_translation
```
