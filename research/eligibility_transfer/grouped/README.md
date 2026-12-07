# Hip fractures after UK screening and Danish population invitations

At about five years, the UK and Danish studies support different expectations for offering screening. Among women who had already enrolled in UK SCOOP, screening was associated with 8.6 fewer hip fractures per 1,000 randomized women. Denmark randomized before mailing invitations. In the full ROSE cohort there were 534/17,072 hip fractures after invitation to screening versus 532/17,157 under usual care, a crude difference of 0.3 more per 1,000 (95% interval 3.4 fewer to 4.0 more). Its adjusted hip-fracture subhazard ratio was 1.002 (0.889–1.130). The Danish crude risk ratio was 1.34 times the UK ratio (approximate 95% CI 1.06–1.69). This study-level comparison bundles eligibility, risk threshold, pathway, and uptake. It cannot identify the effect of any one of them. [SCOOP randomized outcomes](https://pubmed.ncbi.nlm.nih.gov/29254858/) · [ROSE five-year counts](https://link.springer.com/article/10.1007/s00198-017-4326-3/tables/3) · [ROSE adjusted analysis](https://link.springer.com/article/10.1007/s00198-017-4326-3/tables/4) · [Matched follow-up calculation](compare_periods.py)

At ten years, 1,081/17,072 women allocated to screening and 1,012/17,157 controls had experienced a first hip fracture. The crude difference was 4.3 more per 1,000 (95% interval 0.7 fewer to 9.4 more). The native adjusted incidence rate ratio for hip fractures was 1.07 (0.98–1.16). Five- and ten-year estimates come from the same randomized women. For a service that mails invitations, use all invitees as the denominator when estimating workload and fractures prevented. Retain separate counts for attendance, treatment eligibility and medication initiation. [ROSE ten-year report, Tables 2–3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11024575/)

A UK trial tested a narrower primary-care pathway, using a nurse assessment to select women for spine radiographs to find existing vertebral fractures. Among six-month respondents, 19/979 women assigned to screening versus 17/1,942 controls received a new osteoporosis prescription (OR 2.24, 95% CI 1.16–4.33). At one year, the study recorded three hip fractures among 1,062 assigned to screening and six among 2,138 controls. Follow-up questionnaires were incomplete. This pathway changed prescribing, while nine reported hip fractures leave its effect on that outcome unresolved. [COSHIBA, Tables 2 and 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC3378696/)

## What the model learned from the source arms

In all four replays, changing the treatment label changed the continuous generator output, but zero of 4,096 paired draws crossed the event threshold in either direction. The old binary result therefore reflects loss of arm information at the threshold. The new model learned the distribution of event fractions among 16 people sampled from one source arm. The expected fraction equals that arm's original event proportion. The 4,096 training quantiles encode the published counts and add no participants. [Design](PROTOCOL.md) · [Source counts](../source.csv) · [Source contrasts for every seed](source_fidelity.csv)

The primary recovered 60–95% of the source absolute difference across seeds. Its predicted source control risks were 11.0% and 11.4%, compared with 3.49% observed. Before clipping, 25–36% of its generated group fractions were outside [0,1], across arms and seeds. Passing the difference rule concealed poor calibration in both arms. The grouped forecast was closer than all three simple comparators in the Dutch trial. It missed the direction observed in the Danish invitation population. The primary did not pass the combined source and external criteria. An observed event count and a model's arithmetic error in one trial cannot establish comparative clinical effectiveness. [All forecasts, including the challenger](external_scores.csv) · [Observed arm differences and intervals](trial_effects.csv)

## Calibration to each external control arm

All figures are events per 1,000 intervention participants during the respective study follow-up. The observed intervention rates were 24.1 in SOS and 63.3 in ROSE-10y. Each prediction uses that trial's measured control proportion. Errors are absolute. The primary and challenger results use their two original ALZ seeds. [Initial external population](../external.csv) · [Additional trial](second_trial.csv)

| Method | SOS forecast | Absolute error | ROSE-10y forecast | Absolute error |
| --- | ---: | ---: | ---: | ---: |
| Equal risks | 26.5 | 2.3 | 59.0 | 4.3 |
| Source counts | 20.0 | 4.2 | 44.5 | 18.8 |
| Half the source log risk ratio | 23.0 | 1.1 | 51.2 | 12.1 |
| ParticleGAN, binary threshold | 26.5 | 2.3 | 59.0 | 4.3 |
| ParticleGAN, binary continuous mean | 13.4 | 10.7 | 29.8 | 33.5 |
| ParticleGAN, grouped mean | 24.9 | 0.8 | 55.5 | 7.8 |

## Reproduction

Use the environment documented in the [original comparison](../README.md#reproduce-the-result). Each fit checks the latest published wheel, replays the original hard counts and verifies both the paired binary diagnostics and group-fraction fit. The scoring command reads the external arms only after fitting. The additional comparison was selected from published literature. [Formulation](../../replication_priorities/inputs/formulation.json)

```sh
for setting in primary challenger; do
  for seed in 22 251; do
    .venv-eligibility/bin/python research/eligibility_transfer/grouped/fit_grouped.py "$setting" "$seed"
  done
done
python3 research/eligibility_transfer/grouped/score_grouped.py
python3 research/eligibility_transfer/grouped/compare_periods.py rose_five_year.csv
```
