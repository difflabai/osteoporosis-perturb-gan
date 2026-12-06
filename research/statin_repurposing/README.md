# Do statins prevent fractures in cardiovascular trial populations?

Two randomized trials give little reason to count on a statin for fracture prevention. In LIPID, 9,014 people with ischemic heart disease received pravastatin 40 mg/day or placebo for a mean six years. Fractures were collected through adverse-event reports. A fracture was reported for 175 versus 183 participants (HR 0.94, 95% CI 0.77–1.16). For fractures requiring admission, the HR was 1.05 (0.80–1.37). Only 17% of participants were women. [LIPID fracture analysis](https://pubmed.ncbi.nlm.nih.gov/11229669/)

In JUPITER, 17,802 people with elevated high-sensitivity CRP were randomized to rosuvastatin 20 mg/day or placebo. First confirmed fractures affected **221/8,901 versus 210/8,901** (HR 1.06, 95% CI 0.88–1.28). The interval excluded a 20% hazard reduction. The crude absolute difference was 1.2 additional people with a fracture per 1,000 randomized (95% CI −3.3 to +5.8) over the observed follow-up. Hip fractures affected 23 versus 14 participants (HR 1.67, 0.85–3.23), too few to establish an increase. About 37% reported a prior fracture. Neither trial selected people for diagnosed osteoporosis. [JUPITER fracture analysis, Tables 1–2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578729/) · [Event counts and uncertainty](event_differences.csv)

JUPITER stopped after a median 1.9 years for cardiovascular benefit. Its primary cardiovascular outcome HR was 0.56 (0.46–0.69), and physician-reported diabetes was more frequent with rosuvastatin. A person prescribed a statin for cardiovascular prevention still needs a separate fracture-prevention decision. After repair of a low-trauma hip fracture, HORIZON directly tested that decision. Patients assigned annual zoledronic acid within 90 days of repair had new clinical fractures in 8.6% versus 13.9% with placebo. [JUPITER cardiovascular trial](https://pubmed.ncbi.nlm.nih.gov/18997196/) · [HORIZON after hip fracture](https://pubmed.ncbi.nlm.nih.gov/17878149/)

## What did LIPID predict about JUPITER?

The primary ParticleGAN median corresponded to a hazard ratio of 0.90. The learned rule retained the entire earlier estimate (0.94). A forecast centered on HR 1.00 came closest to the later HR of 1.06 and had the lowest distributional error under all three precision assumptions. An illustrative common-effect average of the published trial estimates was HR 1.00 (0.87–1.15). The two drugs, participant populations, follow-up periods and fracture ascertainment all differed. The JUPITER interval alone already excludes the research benchmark. [Clinical contrasts](contrasts.csv) · [Scores](scores.csv)

## Reproduce the forecast

Only the earlier statin trial and eight paired drug programs from the other two diseases enter the forecast. Predict the later trial’s standard error from the median ratio of later to earlier standard errors in those development programs. The ParticleGAN distribution uses four frozen disease-held-out fits (two variants, seeds 22 and 251) trained with ParticleGAN 0.16.2 and the ALZ Unified v17 configuration. A separate linear model learns the fraction of the earlier effect to retain. Its residual variance is calibrated using predictions that each leave out an entire development drug program. No later statin result or sampling precision enters either model. All trial reports were already public. These forecasts apply to study estimates and cannot identify individual responders. [Protocol](PROTOCOL.md) · [Training programs and fitted weights](../confirmation_drift/README.md) · [Formulation](../patient_outcomes/formulation.json)

Use the treatment research environment and run these commands from the repository root. The forecast can be regenerated with the later trial and all scoring files removed.

```sh
python -B research/statin_repurposing/forecast.py
python -B research/statin_repurposing/score.py
python -B research/verify_formulation.py --check-pypi
python -B research/replay_treatment.py
```
