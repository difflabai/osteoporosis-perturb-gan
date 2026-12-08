# Can a care home tell how often hip protectors were worn during falls?

**Count wearing on fall reports before deciding a home needs no further support.** In one British Columbia home, 65.6% of residents who fell had worn protectors on at least one fall, yet only 42.6% of falls were protected. Held out of training, ParticleGAN estimated 64.9% for that home. Both the model and the raw resident percentage missed it even with seven audit slots for 14 homes. This test evaluated coverage over the same year. A future-year forecast and an individual resident’s fracture benefit remain untested. [Frozen protocol](PROTOCOL.md) · [Individual home predictions](forecasts.csv) · [Original Canadian measurements, Figure 5.1](https://summit.sfu.ca/item/17240)

![Canadian home measurements and pooled Hamburg program-arm forecasts. Orange circles on the left identify the three homes with protectors worn in fewer than half of recorded falls.](hip_protectors.png)

## Which homes did the forecasts find?

Each of the 14 homes in one health authority was held out of preprocessing and fitting. Three homes had protectors worn in fewer than half of falls. The coverage error is the average absolute difference in percentage points, giving every home equal weight. Expected counts share a tie at the audit boundary. The final column allows one audit from each held-out group of three or four homes.

| Method | Coverage error | Low-coverage homes found in 4 audits | In 7 audits | One per group |
| --- | ---: | ---: | ---: | ---: |
| Percentage of fallers ever protected | 7.0 | 2 | 2 | 2 |
| Linear regression | 7.9 | 2 | 2 | 2 |
| Three nearest homes | 8.6 | 1 | 2 | 1 |
| ParticleGAN | 11.2 | 2 | 2 | 1.5 |
| Training-home mean | 12.0 | 0.25 | 1 | 0.75 |

All 14 primary model forecasts exceeded 50%. Ranking homes therefore identified some low-coverage sites that a 50% predicted-coverage cutoff would have cleared. At actual coverage below 60%, the model’s four audits reached two of six homes. Its mean absolute error was 11.6, 11.3 and 11.2 points at 750, 1,500 and 3,000 updates. Ten matched primary/challenger fits had identical archived arrays. Training was retrospective, with the display and some aggregate results known during design. The 20 model fits and their generated draws reuse the same 14 homes. [Held-out scores](scores.csv) · [Trained weights and draws](weights)

## Transfer to a randomized offer program

Hamburg investigators randomized 49 clusters. Intervention staff received 60–90 minutes of training and three free protectors per resident. Controls received a brief demonstration and two sample protectors per cluster. Applying the Canadian model to each arm’s pooled percentage of fallers ever protected gave virtually the same fall coverage in both arms. One control cluster with 15 residents lacked fall records. [Hamburg trial, Tables 3–4](https://doi.org/10.1136/bmj.326.7380.76)

| Hamburg arm | Fallers ever protected | Measured protected falls | Canadian ParticleGAN | Canadian linear regression |
| --- | ---: | ---: | ---: | ---: |
| Staff training and pads | 158/237 (66.7%) | 552/946 (58.4%) | 61.9% | 66.4% |
| Control | 40/274 (14.6%) | 160/1,409 (11.4%) | 62.7% | 20.3% |

The control input falls below the lowest Canadian home (28.6%). Pooled percentages also weight people and falls differently across homes. Using Hamburg’s published unweighted cluster-average inputs of 68% and 15% still yielded 61.9% and 62.7%, against measured cluster means of 54% and 8%. Individual Hamburg home pairs were unavailable. Even knowing totals for falls, fallers and fallers who ever wore pads leaves wide mathematically possible coverage. In the intervention arm those counts alone permit 16.7%–91.6%, and in the control arm 2.8%–83.4%. At least one fall per ever-wearer must be protected and at least one fall per never-wearer must be unprotected. [External forecasts](external_coverage.csv) · [Bounds](audit_bounds.csv)

## What can guide offers?

The published Fracture Risk Scale placed about 40%–41% of subsequent hip fractures in the top quarter of residents in British Columbia and Manitoba. The Ontario-trained ParticleGAN placed about 38%–39% there. If the same fraction of future fractures could be prevented at every score level, restricting offers to the first quarter would leave roughly three-fifths of the potential benefit outside that group. For that quarter to contain 80% of preventable cases, the preventable fraction would have to be 5.7–6.0 times larger inside the Fracture Risk Scale queue. None of the trials allocated offers using that score or measured this ratio. The queue can prioritize a conversation when capacity is limited. These data give no basis for denying other residents an offer. [Provincial risk-score study](../care_home_review/README.md) · [Assumptions and results](offers.csv)

In Hamburg, 21/459 residents in intervention homes and 39/483 in control homes fractured a hip (21 and 42 fractures). The cluster-adjusted risk difference was −3.5 percentage points (95% CI −7.3 to +0.3). In Belfast, free provision with nurse support produced an adjusted fracture rate ratio of 1.05 (95% CI 0.77–1.43). Acceptance began at 37.2%, with 19.9% wearing at 72 weeks. In a Japanese trial of ambulatory older women, the overall hazard ratio was 0.56 (95% CI 0.31–1.03). The fall-history and low-BMI subgroup estimates do not validate targeting by the Canadian risk score. In Hamburg, resident refusal was recorded on 249 of 394 unprotected intervention falls. These findings support asking about comfort and willingness alongside monitoring actual wearing. [Hamburg](https://doi.org/10.1136/bmj.326.7380.76) · [Belfast](https://doi.org/10.1093/ageing/afh200) · [Japan](https://doi.org/10.1007/s00198-008-0824-7)

For comparison, using Finnish fracture rates per protected and unprotected fall predicted 8.2 and 34.3 fractures in the corresponding Canadian groups. Applying Norwegian rates predicted 27.8 and 45.8. Canada recorded seven and 13, respectively. Calibrating to Canada’s unprotected rate gave 3.1 or 7.9 predicted protected fractures, depending on the source. Norway’s rates predicted Hamburg’s two fracture counts closely (20.0 and 42.6), while Finland’s predicted 11.7 and 31.0. Wearing during a particular fall was observational in all three source populations. These calculations also condition on Hamburg’s observed number of falls. They do not estimate a randomized program effect. In Canada, 3,779 falls with known wearing status contributed to the coverage analysis. After excluding 259 falls with unresolved injury data, 3,520 falls among 1,033 residents contributed to the fracture comparison. [Measured counts](fall_fractures.csv) · [Transfer calculations](fracture_transfer.csv) · [Finland](https://doi.org/10.1056/NEJM200011233432101) · [Norway](https://doi.org/10.1136/ip.2007.018275) · [Canada, Chapter 5](https://summit.sfu.ca/item/17240)

## Reproduction

From this directory, use the repository’s pinned environment with pandas, SciPy, lxml, Pillow, Matplotlib and Poppler. Fitting verifies the PyPI wheel and the shared ALZ Unified v17 formulation. Each fold supplies only training homes to fitting and standardization. The chart reader uses vector coordinates, and an independent raster reader checks all 28 percentages. The verification command independently reconstructs all 18 primary predictions from saved draws. Commands compare with committed outputs by default. The figure command takes a destination path.

```sh
python -B source.py /tmp/hip-protectors
python -B clinical.py /tmp/hip-protectors
OPENBLAS_NUM_THREADS=1 python -B fit.py --jobs 4
python -B forecast.py
python -B score.py
python -B verify.py /tmp/hip-protectors
python -B figure.py /tmp/hip-protectors/hip_protectors.png
```
