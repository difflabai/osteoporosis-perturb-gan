# Who had fewer fractures after continuing alendronate beyond five years?

In the FLEX randomized extension, women who had taken alendronate for about five years either continued for another five years or switched to placebo. Among women with **no prevalent vertebral fracture and a femoral-neck T-score of −2.5 or lower** at extension entry, 16/109 continuing treatment and 21/75 stopping experienced a nonvertebral fracture. The difference was **13.32 fewer people per 100** (95% CI 1.46 to 25.63 fewer). Among women with a T-score above −2 and no prevalent vertebral fracture, the difference was 4.01 more per 100 (95% CI 3.74 fewer to 10.98 more). These are post hoc subgroups of a randomized trial of postmenopausal women. [FLEX subgroup analysis, table 2](https://doi.org/10.1002/jbmr.11)

| At extension entry | Femoral-neck T-score | Continue | Stop | Difference per 100 (95% CI) |
|---|---|---:|---:|---:|
| No prevalent vertebral fracture | above −2 | 30/203 | 14/130 | +4.01 (-3.74 to +10.98) |
| No prevalent vertebral fracture | above −2.5 to −2 | 15/121 | 13/82 | -3.46 (-13.99 to +6.03) |
| No prevalent vertebral fracture | −2.5 or lower | 16/109 | 21/75 | -13.32 (-25.63 to -1.46) |
| Prevalent vertebral fracture | above −2 | 12/79 | 4/49 | +7.03 (-5.66 to +17.74) |
| Prevalent vertebral fracture | above −2.5 to −2 | 23/64 | 13/44 | +6.39 (-11.74 to +23.11) |
| Prevalent vertebral fracture | −2.5 or lower | 27/81 | 18/57 | +1.75 (-14.15 to +16.88) |

Among women without a prevalent vertebral fracture, the lowest-minus-highest T-score contrast in absolute treatment effects was −17.33 per 100 (95% CI −31.48 to −3.16). The original investigators reported a treatment interaction with continuous femoral-neck T-score in their time-to-event analysis (P = 0.019). Among women with a prevalent vertebral fracture, the analogous crude contrast was −5.27 per 100 (95% CI −24.45 to +14.47). A direct comparison of those two contrasts gave +12.06 per 100 (95% CI −11.86 to +35.98, approximate). The difference between the two history groups remains uncertain. [Published interaction analysis](https://doi.org/10.1002/jbmr.11) · [Comparison across fracture histories](history_interaction.csv)

The overall FLEX trial found fewer clinically recognized vertebral fractures with continuation, 2.4% versus 5.3%. This is a separate outcome from the nonvertebral fractures above. The source HORIZON extension tested three additional years of intravenous zoledronic acid versus stopping. Nonvertebral fracture affected 45/616 versus 47/617, whereas scheduled imaging found fewer new morphometric vertebral fractures with continuation. Absolute risks from one extension cannot establish the best duration for another drug. Long-term treatment also entails rare atypical femur fractures, whose association with longer exposure was evaluated in a separate observational cohort. The FLEX subgroup finding supports considering hip bone density at reassessment and does not resolve an individual’s full benefit–harm balance. [FLEX randomized trial](https://pubmed.ncbi.nlm.nih.gov/17190893/) · [HORIZON extension, figure 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3427916/) · [Atypical fracture follow-up](https://doi.org/10.1056/NEJMoa1916525)

## How the held-out forecasts performed

Supplying the 28.00% observed risk after stopping alendronate in the lowest T-score group, the HORIZON model forecast 26.75% with continued alendronate. The empirical HORIZON odds ratio forecast 27.10%. Even when trained on the other two FLEX bone-density groups, a common odds ratio forecast 30.07%. The observed risk was 14.68%. Access to the new comparator risk could not recover the larger treatment difference in this group. The source model only saw whole-arm counts, so it could not learn a bone-density interaction. Across the three T-score groups without a prevalent vertebral fracture, giving each group equal weight, mean absolute error was 6.44 percentage points with the primary model and 6.57 with the corresponding source-count method.

Every target stratum is held out once. The local estimator uses only the two other strata to estimate a common treatment odds ratio (Mantel–Haenszel with a large-sample 95% interval). The main conditional comparison then supplies the observed comparator risk in the held-out group. That value would require a separate source in prospective use. Errors measure trial-arm probabilities. They do not predict who will experience an event. [Source-only risk forecasts](external.csv) · [Odds ratios from other groups](other_strata.csv) · [Held-out forecasts](predictions.csv) · [Prediction errors by method](scores.csv)

## Reproduction

The retrospective comparisons were specified before fitting the new development cohorts. Source-only models use ParticleGAN 0.16.2, the original ALZ Unified v17 configuration, eightfold event sampling, separate fits per arm, two seeds and both transport settings. Odds correction is applied before averaging seeds. All four prespecified readouts are retained. The treatment risk differences use unadjusted Newcombe intervals. The extreme-group comparison combines independent subgroup bounds by the method of variance estimates recovery. The three-group Q test uses binomial variances and two degrees of freedom. Subgroup intervals and P values are exploratory. [Protocol](PROTOCOL.md) · [Counts](observed.csv) · [Observed effects](effects.csv) · [Interaction estimates](interactions.csv) · [ALZ formulation](../inputs/formulation.json)

The evaluation command also reconstructs each FLEX arm denominator by combining the exact event counts, row total and rounded arm percentages. All six allocations are unique. [Published inputs for the reconstruction](published_flex.csv)

From the repository root, verify the scores offline with the first command. With the [pinned training dependencies](../risk_readout/requirements.txt), the loop refits each source member and checks the installed package against the current PyPI wheel.

```sh
root=research/replication_priorities
python3 -B "$root/pretreatment/evaluate.py"
for folder in pretreatment/continuation; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B "$root/clinical_events/train_arms.py" enriched "$setting" "$seed" --data-dir "$root/$folder" --check-pypi || exit 1
    done
  done
done
```
