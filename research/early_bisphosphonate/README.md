# Should indicated osteoporosis treatment wait for a wrist fracture to unite?

**The evidence supports assessing fracture risk and starting indicated treatment without requiring a healed wrist film.** In FAB, 421 adults aged 50 or older with a recent distal radius fracture were randomized to weekly alendronate or placebo. Treatment began about ten days after injury on average. At six weeks 86/193 (44.6%) versus 80/181 (44.2%) met the trial’s definition of union. At 26 weeks, arm disability and pain were similar. Requiring a documented positive film would add **4.22–4.59 weeks on average** under the visit schedule analyzed below. The trial tested healing. It did not count fractures that starting earlier would prevent during those weeks. NOGG recommends prompt treatment after a fragility fracture when fracture risk warrants it. [FAB trial](https://doi.org/10.1002/jbmr.3679) · [NOGG guidance](https://www.nogg.org.uk/sites/nogg/download/NOGG-Guideline-2024.pdf)

## Healing, function and harms

FAB randomized 215 people to alendronate and 206 to placebo at 15 UK trauma centres. About 78% in each group received a cast and 16% underwent open reduction and internal fixation. People with a contraindication to alendronate were excluded. Eligibility for the trial did not require an osteoporosis diagnosis. The primary four-week result was 48/202 versus 52/187 united. The trial's imputed alendronate-minus-placebo difference was −4.5 percentage points (95% CI −13.8 to +4.7). The protocol designated a 15-point difference in union rates as clinically important. Assigning the 13 and 19 missing outcomes in all possible ways puts the **sample** difference between −12.1 and +3.1 points. Adding sampling uncertainty at those extreme assignments gives an envelope of −20.5 to +11.5 points. [Trial protocol](https://edwebcontent.ed.ac.uk/sites/default/files/atoms/files/the_fab_trial_main_study_protocol_v3_0_10jul2012.pdf) · [Primary tables and results](results.json)

| Scheduled visit | Full union with alendronate | Full union with placebo | Alendronate minus placebo, percentage points (unadjusted 95% CI) |
| --- | ---: | ---: | ---: |
| 2 weeks | 8/202 | 13/189 | −2.9 (−7.8 to +1.7) |
| 4 weeks | 48/202 | 52/187 | −4.0 (−12.7 to +4.6) |
| 6 weeks | 86/193 | 80/181 | +0.4 (−9.6 to +10.3) |
| 8 weeks | 121/196 | 103/183 | +5.5 (−4.4 to +15.2) |

At 26 weeks, mean disability on the 0–100 DASH scale was 12.7 versus 13.3 (lower is better). The unadjusted difference was −0.6 points (95% CI −3.7 to +2.5). Mean pain was 1.3 in both groups. Malunion occurred in 70/197 versus 60/182, a difference of +2.6 points (95% CI −7.0 to +12.0). These outcomes leave more uncertainty about malunion than about mean arm disability. A separate randomized study of 50 women with osteoporosis treated with wrist plates reported mean union times of 6.7 versus 6.8 weeks when bisphosphonate began two weeks versus three months after surgery. A Japanese plate study of 80 patients reported 3.5 versus 3.1 months to complete cortical bridging, p=0.068. The studies used different radiographic endpoints. [FAB patient outcomes](https://research-information.bris.ac.uk/ws/files/206847835/Full_text_PDF_Supplementary_Material.pdf) · [Gong et al.](https://pubmed.ncbi.nlm.nih.gov/22992762/) · [Uchiyama et al.](https://pubmed.ncbi.nlm.nih.gov/24151277/)

## What a three-cortex reading predicts

FAB required bridging of at least three cortices, endosteal healing and organized trabecular bridging for full union. At six weeks, 83 of 249 participants with at least three bridged cortices still failed the full definition. The proportion meeting it among those with bridging was 80/120 on placebo and 86/129 on alendronate, exactly two thirds in each arm. Agreement between two blinded readers on full union was 130/154 films. The marker forms part of the reference definition, so its relationship to full union does not validate a test of strength or safe loading. [Article and reader agreement](https://doi.org/10.1002/jbmr.3679) · [Recovered counts](outcomes.json)

![Cortical bridging and full union by follow-up visit in each randomized arm](union.png)

Four ParticleGAN fits learned three healing states from the placebo arm at weeks two, six and eight. All treated participants were held out. For six-week full union among people with bridging, the primary forecast was 43.0%. The directly observed placebo fraction predicted 66.7%, matching the treated group. Across everyone assessed in the treated arm at week six, Brier error was 0.1860 for ParticleGAN, 0.1485 for the placebo conditional rate, and 0.2228 for treating cortical bridging alone as full union. Across the three visits their equal-visit means were 0.1384, 0.1065 and 0.1766. The model missed its advancement rule. These are contemporaneous predictions from a film. Participants may contribute again at later visits. [Protocol](PROTOCOL.md) · [Source-only forecasts](forecasts.json) · [All model and comparator scores](results.json)

In a separate observational series of plated proximal humerus fractures, three-cortex bridging at six weeks occurred in 28/34 early and 38/48 delayed alendronate recipients. ParticleGAN’s marginal wrist prediction of 84.7% with bridging came close to these shoulder rates (82.4% and 79.2%). Its prediction of 36.4% for the stricter FAB union endpoint answers a different question. Fracture site, fixation, treatment selection and eligibility all changed. Agreement with two aggregate rates cannot establish who benefits from early treatment. [Proximal humerus study and definition](https://pmc.ncbi.nlm.nih.gov/articles/PMC5114257/)

## How long could a wait-for-union policy delay a start?

For the 206 placebo participants, compare a hypothetical start at the week-two visit with a start at the first positive scheduled check. Cap the delay at week eight. Check weeks two, four and six, and allow every allocation of missing assessments consistent with the published visit totals. Assuming underlying union persists once reached, the average extra wait is **4.00–4.59 weeks** with complete ascertainment, or **4.22–4.59 weeks** when a positive must be recorded. Between 101 and 126 people would still be waiting after the six-week visit. Allowing radiographic classifications to reverse widens the latter mean range to 3.83–4.59 weeks. These finite-sample bounds describe a hypothetical prescribing policy. Actual individual starting times under that policy were never observed. [Integer bounds and sensitivity](waiting.json) · [Calculation](waiting.py)

The protocol also discussed a four-day margin for a difference in **time to healing**. Visit counts alone cannot resolve that margin. Allowing healing anywhere between assessments and allocating missing readings under monotone union gives a −10.3 to +11.3 day range for the treated-minus-placebo mean time spent unhealed during weeks two to eight. This sensitivity concerns biological healing time, whereas the waiting analysis asks when a scheduled visit can document it. [Time bounds](results.json)

For a practical alternative to waiting, the C-STOP randomized trial found 86/180 people offered case management and 51/181 offered outreach started bisphosphonate treatment by six months after an upper-extremity fragility fracture. Evidence for fracture prevention itself comes from other trials. In HORIZON after hip-fracture repair, new clinical fractures were 8.6% with zoledronic acid versus 13.9% with placebo. Delayed healing was 3.2% versus 2.7% (OR 1.17, 95% CI 0.72–1.90). The drug was randomized within a 90-day window. Timing within that window was observational. [C-STOP and initiation analysis](../replication_priorities/fracture_liaison/README.md) · [HORIZON fracture outcomes](https://pubmed.ncbi.nlm.nih.gov/17878149/) · [HORIZON healing analysis](https://pubmed.ncbi.nlm.nih.gov/21153021/)

## Source discrepancies and reproduction

The accepted supplement’s week-four row labelled “Fracture healed” lists 49 and 54. The manuscript, its Figure 2 and the registry’s total of 100 observed unions support the main analysis of 48 and 52. The supplement’s cortical categories total 201 treated people at week four, one fewer than the 202 with union status. We score both possible assignments of the missing cortex reading's union status. At weeks six and eight the supplement’s header denominators differ from the summed categories. The main-text denominators agree with the category sums and percentages. Supplementary Figure 1 labels rising counts starting at zero as “Patients at risk.” We use the measured visit totals for waiting-time bounds. [Main manuscript](https://research-information.bris.ac.uk/ws/files/182513750/FaB_Paper_JBMR_Version_Rev_2_080119.pdf) · [Supplement](https://research-information.bris.ac.uk/ws/files/206847835/Full_text_PDF_Supplementary_Material.pdf) · [EU results registry](https://www.clinicaltrialsregister.eu/ctr-search/trial/2011-000988-28/results)

Run from this directory with the [reference CPU environment](../replication_priorities/risk_readout/requirements.txt). Source extraction uses Poppler, requests and Beautiful Soup. Analysis uses SciPy, statsmodels and matplotlib. Each fit verifies the installed ParticleGAN sources against the current PyPI wheel and the pinned ALZ Unified v17 formulation. The two settings use seeds 22 and 251, 3,000 updates and 4,096 draws per visit. [ALZ settings](../replication_priorities/inputs/formulation.json) · [Model states and draws](weights/)

```sh
python -B sources.py
for variant in primary challenger; do
  for seed in 22 251; do
    python -B fit.py "$variant" "$seed" || exit 1
  done
done
python -B forecast.py
python -B score.py
python -B waiting.py
python -B verify.py
python -B figure.py
```
