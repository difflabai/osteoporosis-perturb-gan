# Does the UK hip-fracture screening effect carry to a Dutch primary-care program?

In the UK SCOOP trial, hip fractures occurred in 164/6,233 women assigned to screening and 218/6,250 assigned to usual care over five years. That is 8.6 fewer hip fractures per 1,000 randomized women. Hip fracture was a prespecified secondary outcome (hazard ratio 0.72, 95% CI 0.59–0.89). The primary outcome of osteoporosis-related fractures had a hazard ratio of 0.94 (0.85–1.03). Only 898 women in the screening arm received a treatment recommendation. [SCOOP primary report](https://pubmed.ncbi.nlm.nih.gov/29254858/) · [SCOOP arm counts](https://academic.oup.com/jbmr/article/33/6/1020/7605190)

The Dutch SOS program enrolled women aged 65–90 with at least one clinical risk factor after a questionnaire, and included vertebral assessment and treatment referral. Its hip-fracture analysis reported 133/5,516 in screening and 143/5,405 in usual care across a mean 3.7 years. The crude difference was 2.3 fewer hip fractures per 1,000 analyzed women (95% interval 8.3 fewer to 3.6 more). The adjusted hazard ratio was 0.91 (0.71–1.15). The trial randomized 5,575 and 5,457 respectively. Use the published Table 3 denominators to reproduce the benchmark. Of 1,417 women identified for medication, 982 reported starting it. The difference between programs cannot establish which implementation feature changed the effect. [SOS primary report, Figure 1 and Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC6900199/)

For the decision to invite an entire population, Denmark’s ROSE trial randomized before mailing the questionnaire. Over ten years 1,081/17,072 women allocated to screening and 1,012/17,157 controls had a first hip fracture. The incidence rate ratio for the primary major osteoporotic fracture outcome was 1.01 (0.95–1.06). Attendance and drug initiation are essential to planning a program, but comparisons restricted to attendees change the population and lose the original randomization. For a new service, track the invitation denominator, scan attendance, treatment starts, and fractures in both arms. [ROSE ten-year trial, Tables 2 and 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11024575/)

## External forecast

Both seeds in both model settings generated zero hip fractures in either source arm despite 382 observed hip fractures. The half-count rule then gave a risk ratio of one. Anchoring that ratio to the Dutch control arm predicted 26.5 fractures per 1,000 screened women. The program observed 24.1. Shrinking the empirical log risk ratio halfway toward zero predicted 23.0. Both ALZ settings generated identical counts across arms within each seed. Neither improved on the no-effect baseline. The point errors compare methods on one selected trial and carry no evidence of a general advantage for shrinkage. [Source counts](source.csv) · [External counts](external.csv) · [Scored forecasts](scores.csv)

| Method | Predicted events per 1,000 | Observed events per 1,000 | Absolute error per 1,000 |
| --- | ---: | ---: | ---: |
| ALZ primary | 26.5 | 24.1 | 2.3 |
| ALZ challenger | 26.5 | 24.1 | 2.3 |
| No effect | 26.5 | 24.1 | 2.3 |
| Source counts | 20.0 | 24.1 | 4.2 |
| Half log ratio | 23.0 | 24.1 | 1.1 |

Every method uses the observed external control risk. Source counts use the empirical intervention-to-control risk ratio. Half log ratio takes its square root. The published outcomes were known when choosing the comparison. The recorded training inputs and source draws precede external scoring in Git. The model has only two source arms and no patient-level covariates. [Protocol](PROTOCOL.md)

At about five years, Danish population invitations yielded 534 versus 532 hip fractures, despite the UK volunteer trial’s 8.6 fewer fractures per 1,000. Grouping the events improved the Dutch forecast but missed the direction of the ten-year Danish difference. [Grouped event rates and an additional randomized trial](grouped/README.md)

## Reproduce the result

From the repository root, install the pinned CPU-compatible environment with Python 3.11. Each fit checks the ALZ formulation digest and verifies the imported ParticleGAN 0.16.2 sources against the latest wheel listed on PyPI. Use the same two seeds, two settings and 3,000 updates in each project. Running without write flags verifies the archived outputs. [ALZ formulation](../replication_priorities/inputs/formulation.json) · [Training requirements](../replication_priorities/risk_readout/requirements.txt)

```sh
python3.11 -m venv .venv-eligibility
.venv-eligibility/bin/python -m pip install -r research/replication_priorities/risk_readout/requirements.txt
for setting in primary challenger; do
  for seed in 22 251; do
    .venv-eligibility/bin/python research/eligibility_transfer/fit.py "$setting" "$seed"
  done
done
python3 research/eligibility_transfer/evaluate.py
```
