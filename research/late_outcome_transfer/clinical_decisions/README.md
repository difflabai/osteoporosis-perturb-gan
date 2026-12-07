# Does a bone-forming drug prevent clinical fractures versus an active treatment?

VERO randomized postmenopausal women who had at least two moderate vertebral fractures or one severe vertebral fracture and a bone density T-score of −1.5 or lower. During 24 months, clinical fractures occurred in 30 of 680 women assigned teriparatide and 61 of 680 assigned risedronate. The Kaplan–Meier risks were 4.8% and 9.8%, about five fewer women with a clinical fracture per 100 treated at this trial's baseline risk. The stratified hazard ratio was 0.48 (95% CI 0.32–0.74). Clinical fracture was a prespecified, gated secondary outcome combining symptomatic vertebral fractures and nonvertebral fragility fractures. The primary endpoint concerned new radiographic vertebral fractures. The nonvertebral fragility fracture estimate alone was less precise (HR 0.66, 95% CI 0.39–1.10). [Randomized VERO report](https://pubmed.ncbi.nlm.nih.gov/29129436/) · [Registered endpoints and counts](https://clinicaltrials.gov/study/NCT01709110?tab=results)

The cumulative clinical-fracture estimates were 1.8% versus 2.6% at six months and 2.8% versus 5.3% at twelve months. These descriptive time points show how the absolute difference accumulated. In the safety population, 138/683 teriparatide recipients and 117/683 risedronate recipients experienced a serious adverse event of any cause. Attribution requires event-specific assessment. The initial treatment burden also differs between daily injection and weekly oral therapy. This evidence supports a group-level advantage for teriparatide over risedronate in women meeting these severe-risk criteria. The earlier abaloparatide-to-alendronate study used different drugs and followed a selected extension population. [Timing analysis, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7497508/) · [Registered safety results](https://clinicaltrials.gov/study/NCT01709110?tab=results)

## Would the archived forecasts change a choice?

At a 1-point minimum benefit the primary spread model forecast 0.85 percentage points and would decline. The observed 2.45-point difference in extension-only radiographic fractures and the direct forecast both crossed that threshold. Both arms received alendronate in the extension.

| Forecast | Mean decision loss per 1,000 |
| --- | ---: |
| Observed source odds ratio | <0.001 |
| Half the source log odds ratio | 0.23 |
| No treatment contrast | 3.00 |
| Binary ParticleGAN, primary | 3.00 |
| Binary ParticleGAN, challenger | 3.00 |
| Within-class spread ParticleGAN, primary | 1.28 |
| Within-class spread ParticleGAN, challenger | 1.31 |

Lower values indicate better agreement with decisions based on the observed group risks. The table averages across hypothetical minimum benefits from 0 to 10 percentage points. Loss is measured in event equivalents per 1,000 people, using equal weight across thresholds and intervention arms. These analyst-selected scenarios score the earlier study only. The independent trial outcomes above were never fed into the forecasts. [Frozen sensitivity analysis](PROTOCOL.md) · [All arm decisions and thresholds](decisions.json)

Run `python3 -B decisions.py` from this directory to verify the decision table. Run `python3 -B registry.py` to compare the dated trial extract with the current registry. A change requires checking what the trial posted. [Registry extract](registry.json)
