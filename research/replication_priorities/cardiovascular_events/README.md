# How do fracture prevention and cardiovascular risk compare in the first year of romosozumab?

In ARCH, starting romosozumab in postmenopausal women with osteoporosis and a prior fracture was associated with **15 fewer people with a clinical fracture and 9 more with a major cardiovascular event per 1,000** in the first year than starting alendronate. The lower cardiovascular risk observed in the placebo-controlled FRAME trial substantially underestimated the count in ARCH’s romosozumab arm. For treatment selection in an ARCH-like population, the active-comparator evidence bears directly on both outcomes. [ARCH](https://doi.org/10.1056/NEJMoa1708322) · [ARCH registry, 12-month clinical fractures](https://clinicaltrials.gov/study/NCT01631214?tab=results) · [US label, adjudicated cardiovascular events](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=471baba2-7154-4488-9891-0db2f46791e7)

## What happened in the same year of exposure

| Trial and endpoint at 12 months | Romosozumab | Comparator | Difference per 1,000 (unadjusted 95% CI) |
| --- | ---: | ---: | ---: |
| FRAME clinical fracture | 58/3,589 | 90/3,591 placebo | −8.9 (−15.6 to −2.3) |
| FRAME major cardiovascular event | 30/3,581 | 29/3,576 placebo | +0.3 (−4.0 to +4.6) |
| ARCH clinical fracture | 79/2,046 | 110/2,047 alendronate | −15.1 (−28.1 to −2.2) |
| ARCH major cardiovascular event | 41/2,040 | 22/2,014 alendronate | +9.2 (+1.5 to +17.1) |

Clinical fractures include symptomatic vertebral and nonvertebral fractures. Major adverse cardiovascular events (MACE) cover adjudicated cardiovascular death, nonfatal myocardial infarction or nonfatal stroke. Safety denominators count participants who received treatment. Fracture analyses retain the assigned efficacy populations. The two margins have different clinical consequences and do not identify people who personally gained or experienced both events. The ARCH year-one clinical fracture endpoint was outside the sequential multiplicity procedure. [FRAME](https://doi.org/10.1056/NEJMoa1607948) · [ARCH registry](https://clinicaltrials.gov/study/NCT01631214?tab=results) · [Exact counts and source locations](clinical_counts.csv)

ARCH compared monthly romosozumab with weekly oral alendronate for the initial year, followed by alendronate in both arms. At the primary analysis (median follow-up 2.7 years), 198/2,046 versus 266/2,047 had a clinical fracture. The year-one cardiovascular comparison had a hazard ratio of 1.87 (95% CI 1.11–3.14). FRAME enrolled a different fracture-risk population and used placebo. The comparison across studies cannot distinguish a drug effect, a comparator effect and population differences. The US label advises against starting romosozumab within a year of myocardial infarction or stroke and directs clinicians to weigh other cardiovascular risk factors. It limits treatment to 12 monthly doses and advises considering subsequent antiresorptive therapy when treatment remains warranted. [ARCH](https://doi.org/10.1056/NEJMoa1708322) · [US prescribing information](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=471baba2-7154-4488-9891-0db2f46791e7)

## Can the earlier trial predict events in the new setting?

We fitted the source trial arms separately and evaluated every frozen forecast against ARCH. The observed active-minus-comparator difference was **+0.92 percentage points**. Lower Brier scores indicate more accurate event probabilities, weighting the two arms equally.

| Source-only forecast | Active risk | Comparator risk | Predicted difference (points) | Evaluation Brier score |
| --- | ---: | ---: | ---: | ---: |
| Trial arm frequencies | 0.84% | 0.81% | +0.03 | 0.01532 |
| Pooled trial risk | 0.82% | 0.82% | +0.00 | 0.01532 |
| Primary ParticleGAN, positive draws | 0.30% | 0.30% | +0.00 | 0.01543 |
| Primary ParticleGAN, continuous | 0.34% | 0.38% | −0.04 | 0.01541 |
| Challenger ParticleGAN, positive draws | 0.30% | 0.30% | −0.00 | 0.01543 |

The prespecified enriched primary model’s Brier score minus the trial-frequency score was +0.00011 (conditional 95% interval +0.00005 to +0.00018). The source frequencies gave more accurate probabilities in this evaluation. The primary model assigned both arms the same 0.30% event risk. That implies about six events in each arm, compared with 41 and 22 observed. This interval concerns forecast accuracy in the evaluation trial with both trained forecasts held fixed. Ordinary sampling, enrichment, alternate readouts and pooled baselines are retained. [All arm forecasts](forecasts.csv) · [Target effects](effects.csv) · [Score comparisons and intervals](scores.csv)

Using only FRAME, the Jeffreys beta-binomial prediction for people with major cardiovascular events was **7–30 in the active arm and 7–29 in the comparator arm**. We observed **41 and 22**. Under the assumed common risk in each corresponding arm, the intervals have at least 95% simultaneous posterior predictive coverage. They allow for source estimation error and target sampling variation. A uniform prior gives the same inside/outside conclusions. [Predictive counts under both priors](predictive_counts.csv)

If the comparator risk in the evaluation setting were already known, carrying forward the source risk difference, risk ratio or odds ratio would give active-arm risks of 1.12%, 1.13% or 1.13%, respectively. The observed active-arm risk was 2.01%. This diagnostic uses target comparator outcomes. None of these aggregate methods can identify individual treatment responders. [Comparator diagnostic](comparator_diagnostic.csv)

## Reproduction

This retrospective check used aggregate counts from publicly reported trials. Each model trained on the earlier trial alone. Both ALZ Unified v17 variants use 3,000 updates and seeds 22 and 251. The trainer checks the ALZ specification digest, the installed ParticleGAN release and the downloaded PyPI wheel and code with `--check-pypi`. The forecast and count checks run from the repository root with the saved fits. The loop reproduces the model fits in the pinned CPU environment. [Design](PROTOCOL.md) · [Formulation](../inputs/formulation.json) · [Training environment](../risk_readout/requirements.txt) · [Context counts](clinical_counts.csv)

```sh
root=research/replication_priorities
study="$root/cardiovascular_events"
python3 -B "$root/clinical_events/evaluate.py" --data-dir "$study"
python3 -B "$study/transfer.py"
for sampling in ordinary enriched; do
  for setting in primary challenger; do
    for seed in 22 251; do
      python3 -B "$root/clinical_events/train_arms.py" "$sampling" "$setting" "$seed" \
        --data-dir "$study" --check-pypi || exit 1
    done
  done
done
```
