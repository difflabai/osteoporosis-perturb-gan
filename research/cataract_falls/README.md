# Can earlier cataract surgery prevent falls and fractures?

Among women over 70 waiting for **first-eye** surgery in Nottingham, four of 154 assigned expedited surgery and 12 of 152 assigned routine scheduling fractured over a year. That is **5.3 fewer women with fractures per 100** (unadjusted 95% CI 0.2 to 10.9 fewer). Earlier surgery also improved daily visual function. The finding rests on 16 women with fractures and only one hip fracture. After one eye had already been operated on, earlier **second-eye** surgery improved visual function again. Its fracture benefit remains uncertain. The two decisions involve different starting levels of vision, and about half the second-eye participants had taken part in the first trial. [First-eye trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC1772474/) · [Second-eye trial](https://doi.org/10.1093/ageing/afj005)

![Randomized fall and fracture differences and separate Australian fall incidence estimates](outcomes.png)

## What changed for the women offered earlier surgery?

| One-year outcome | First eye, expedited / routine | Difference per 100, expedited minus routine (95% CI) | Second eye, expedited / routine | Difference per 100 (95% CI) |
| --- | ---: | ---: | ---: | ---: |
| At least one fracture | 4/154 vs 12/152 | −5.3 (−10.9 to −0.2) | 5/120 vs 2/119 | +2.5 (−2.4 to +7.8) |
| At least two falls | 28/154 vs 38/152 | −6.8 (−16.0 to +2.4) | 22/120 vs 22/119 | −0.2 (−10.0 to +9.7) |
| At least one fall | 76/154 vs 69/152 | +4.0 (−7.2 to +14.9) | 48/120 vs 41/119 | +5.5 (−6.6 to +17.5) |

These are crude risks per randomized woman over observed follow-up, with Newcombe intervals. The studies also used diaries, time-to-event analyses and negative binomial models to account for different follow-up lengths. The first-eye total fall rate ratio was 0.66 (95% CI 0.45 to 0.96). The second-eye estimate was 0.68 (0.39 to 1.19). A small number of frequent fallers can change the total considerably while the proportion who fall once stays similar. Observers and participants knew the scheduled treatment. In the first trial the median time from clinic to surgery was 42 versus 350 days. The second trial stopped recruitment early as waiting times fell. [First-eye outcomes](https://pubmed.ncbi.nlm.nih.gov/15615747/) · [Second-eye outcomes](https://pubmed.ncbi.nlm.nih.gov/16364936/) · [Calculations](results.json)

Six months after randomization, the first-eye difference on the 100-point VF-14 scale for vision-related daily activities was +17.3 points (95% CI 14.5 to 20.2), and the second-eye difference was +7.5 (5.1 to 9.9). The first trial recorded five posterior capsule ruptures among 150 tabulated operations, with two anterior vitrectomies. The second reported three anterior vitrectomies. Neither trial provides a precise estimate of rare serious harm. A prior fall alone did not identify a group with established prevention of subsequent first falls in either trial. [First-eye surgical and functional tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC1772474/) · [Second-eye paper, Table 2 and fracture paragraph](https://www.academia.edu/63326820/Falls_and_health_status_in_elderly_women_following_second_eye_cataract_surgery_a_randomised_controlled_trial)

**Two people in the second-eye control arm had three fractures between them.** Five treated people sustained five fractures. Counting affected people gives a relative risk of 2.48 and a two-sided Fisher p of 0.446. Using three control people would mix events with people. The comparable groups for the first-eye outcome had 4 versus 12 people with fractures. One additional affected woman in the early-surgery group would move its exact p from 0.042 to 0.086. A precise fracture-prevention claim for one or both eyes therefore needs more events. [Second-eye source transcription](second_eye.json) · [Original paper](https://doi.org/10.1093/ageing/afj005)

## Can the published rates be used to plan capacity?

The first trial reports 352 falls, alongside rates of 1.00 and 1.52 per 1,000 patient-days for expedited and routine surgery. Even giving everyone a full year of observation and rounding each printed rate up, the rates imply at most 141.2 falls. Even the higher rate applied to everyone would require an average follow-up over 754 days to account for 352. The absolute rates as printed cannot represent the stated crude annual follow-up. Their ratio is consistent with the reported relative result. The companion economic analysis of the same participants estimated 0.934 versus 1.390 falls per person in that year, or 0.456 fewer with earlier surgery. Those bootstrapped means imply about 355 falls, close to the reported 352. They should not be treated as exact event counts. [Trial](https://pmc.ncbi.nlm.nih.gov/articles/PMC1772474/) · [Companion economic analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC2095519/) · [Units audit](results.json)

A service can use its **own measured fall rate while patients wait** to estimate the scale of a scheduling change. At 0.81 falls per person-year, applying the UK second-eye trial ratio to 100 people receiving surgery six months earlier implies about **13 fewer fall events**, with a range from **8 more to 25 fewer** using the trial's ratio interval. For two weeks earlier, the same assumptions imply about one fewer fall, with a range from 0.6 more to 1.9 fewer. This scenario assumes the effect starts immediately and stays constant, the same case mix and a fixed baseline rate. It estimates events, including recurrent falls. It cannot predict which person avoids injury. [Scheduling calculator](wait.py) · [Australian baseline study](https://pubmed.ncbi.nlm.nih.gov/35702892/)

```sh
python -B research/cataract_falls/wait.py second --patients 100 --days-earlier 182.625 --baseline-rate 0.81
```

## Independent fall and fracture evidence

FOCUS followed 409 older Australians recruited through eight public ophthalmology clinics. The available populations declined to 346 after first-eye surgery and 188 after second-eye surgery. Mean observation times were 249, 313 and 203 days. Age- and sex-adjusted fall rates were 1.17, 0.81 and 0.41 per person-year. In the 118 people completing all three assessments they were **0.80, 0.81 and 0.32**. In that subset, mean binocular visual acuity with habitual correction improved from 0.32 to 0.15 to 0.07 logMAR (lower is better). Among those with refraction measurements, a between-eye difference of at least one dioptre occurred in 58/112 before surgery, 85/107 after the first eye and 36/109 after the second. Differences in who received surgery, when they received it and follow-up completion limit causal interpretation. The different period lengths also affect crude fall counts. [FOCUS paper and tables](https://pmc.ncbi.nlm.nih.gov/articles/PMC9546129/) · [Extracted cohort data](cohort.json)

**The after-second-eye table cannot support seven people having three or more falls.** It reports 31 fallers among 188, seven in a row labeled “More than two falls”, a mean of 0.21 falls, SD 0.54 and a maximum of four. Seven people with at least three would imply 45 or more total falls. The rounded mean allows only 39 or 40. Exactly two integer distributions also match the rounded standard deviation and maximum. They permit **one or two people with at least three falls**, and **five or seven with at least two falls**. This holds using either a sample or population SD. We retained the authors' rate estimates and left the ambiguous row out of model scoring. Raw diary counts would resolve its intended label. [Publication, Box 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC9546129/) · [Feasible distributions and other period bounds](count_bounds.json) · [Integer analysis](counts.py)

In 1,113,640 US Medicare beneficiaries, the crude hip-fracture risks were 12.95 per 1,000 among people having surgery versus 12.31 per 1,000 in the cataract-diagnosis group. Applying the same six age-group weights to both arms gave **11.65 versus 13.55 per 1,000**. The fully adjusted published hip-fracture odds ratio was 0.84 (95% CI 0.81 to 0.87). For any fracture the age-standardized risks were nearly identical, 54.31 versus 54.35 per 1,000. The comparison used the year after surgery versus the calendar year of a recorded cataract diagnosis. Age adjustment cannot remove differences in eligibility, comorbidity, index timing or access to surgery. The data do not identify an optimal interval between eyes. [Medicare study, subgroup table and methods](https://jamanetwork.com/journals/jama/fullarticle/1273017) · [Six age groups](medicare.csv)

## What did ParticleGAN learn?

Eight source fits used ParticleGAN 0.16.2 and the ALZ Unified v17 formulation. We used separate fall and fracture models to avoid assuming which fallers fractured. Each woman contributed one outcome per model. The fall model learned the frequencies of zero, one, and two or more falls with treatment arm as its condition. We froze the fits, weights and tail assumptions before extracting the Australian tables. UK headlines and the overall Australian rates were already public and visible during preparation. Numerical outcomes for the complete Australian subset were extracted after the freeze. The two UK trials partly overlap and the Australian cohort provides independent observational data. [Protocol](PROTOCOL.md) · [Shared ALZ formulation](../replication_priorities/inputs/formulation.json) · [Source counts](development.csv) · [Fits and learning-curve readouts](forecasts.json)

| UK first-eye forecast evaluated in second-eye participants | Fall-category Brier error | Fracture Brier error | Absolute error in fracture difference per 100 |
| --- | ---: | ---: | ---: |
| Observed first-eye arm rates | 0.5531 | 0.03032 | 7.78 |
| Pooled first-eye rates for both arms | 0.5529 | 0.02896 | 2.49 |
| ParticleGAN primary | 0.5557 | 0.02929 | 2.49 |
| ParticleGAN challenger | 0.5583 | 0.02929 | 2.49 |

Lower error is better within a column. Both ParticleGAN settings generated **zero fractures** in the final 4,096 draws per arm and seed, despite 16 affected women in training. The primary model's predicted difference in recurrent falling was less than 0.05 percentage points. The model missed the advancement criteria. Synthetic draws do not increase the participant count. [Scores and comparison code](score.py) · [Results](results.json)

To forecast *total* falls from the top-coded outcome, the primary analysis supplied the observed mean number of falls in recurrent fallers, estimated separately from each first-eye trial arm (4.74 routine and 3.42 expedited). The model predicted a rate ratio of 0.783. Giving both groups the same recurrent-faller mean changed it to 0.998. The apparent model benefit thus came principally from the supplied trial information. Anchoring to each preceding Australian rate gave a mean absolute error of **0.165 falls per person-year** for the primary model and **0.079** for the observed first-eye trial means alone. In the 118-person subset, the first transition showed almost no change and the second showed a substantial decline. Average absolute errors for both approaches were about 0.25. Neither comparison validates an individual scheduling rule. [Frozen predictions](forecasts.json) · [Both transitions and tail sensitivities](results.json)

## What decision does the evidence support?

When cataract impairs daily activities in an older adult, earlier first-eye surgery improves vision-related function and may also prevent falls and fractures. After one eye is treated, visual disability and the consequences of unequal refraction remain reasons to discuss timing of the second eye. The UK randomized fracture estimate for the second eye permits both benefit and harm. The Australian clinical standard recommends considering functional limitations, binocular vision, comorbidities and the person's preferences when planning both eyes. [Australian cataract care standard](https://www.safetyandquality.gov.au/clinical-care-standards/cataract)

A different decision concerns **same-day surgery versus two weeks between eyes**. In BICAT-NL, among adults selected for expected uncomplicated surgery, 404/417 versus 407/417 achieved the second-eye refractive target at four weeks. The trial met its five-point noninferiority margin, observed no endophthalmitis in either arm and found €403 lower societal costs with same-day surgery at 2020 prices. The randomized refractive result applies to this low surgical-risk population. Neither it nor the UK fall result establishes that moving second-eye surgery forward by two weeks prevents fractures. A scheduling study for that claim needs a common time origin, the waiting intervals actually achieved, prospective falls and adjudicated injuries per person, vision-related daily function and operative harms. [BICAT-NL randomized trial](https://pubmed.ncbi.nlm.nih.gov/37201546/)

## Replay

The model requires the [ALZ-formulation environment](../replication_priorities/risk_readout/requirements.txt). Source replay uses curl, Poppler, Beautiful Soup and lxml. Analysis uses NumPy, SciPy, statsmodels and Matplotlib. The UK second-eye values and Medicare age cells were transcribed from the original publications. The source command also rechecks the independent cohort's table label in both XML and the journal PDF.

```sh
cd research/cataract_falls
python -B sources.py /tmp/cataract-studies --download
python -B counts.py
python -B forecast.py
python -B score.py
python -B verify.py
python -B figure.py
for task in falls fracture
do
  for variant in primary challenger
  do
    for seed in 22 251
    do
      python -B fit.py "$task" "$variant" "$seed"
    done
  done
done
cd ../..
python -B research/build.py --check
```
