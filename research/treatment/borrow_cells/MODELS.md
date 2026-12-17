# Did the extra lab help the model?

**A better lab ranking here. No new fracture treatment.** The lists shared four names. Average precision rose from 0.305 to 0.445 and rank correlation from 0.287 to 0.353. The net gain came from four new positives and one lost positive across five families. The exact two-sided family test gave p = 0.375. The 95% resampling interval was −1 to +8 for the original count, −2 to +6 for repeats. On the additional panel the gain was one, interval 0 to 3, p = 1.

[All comparisons](methods.csv) · [Paired differences](differences.csv) · [Other families](history_methods.csv) · [Which drugs?](outcomes.csv) · [Design](PLAN.md)

## Same ten places per method

We used a simple regression to combine predictions from chemical structure, assay models, CellGemma and responses in two other cell lines. We added three inputs from a different lab. Two measure how a drug changed gene activity relative to our measured and ParticleGAN patterns. The third uses similarity to the responses of other drugs. We also asked ParticleGAN to choose how much weight to give each input.

Every number below is a count in ten. **First** is the original 10 µM gene test (186 drugs). **Repeat** requires the first plate and the rest combined to clear a stricter check (158). **Lower** tests the same requirement near 1 µM and **Both** requires it at both levels (120). **Other** uses the original cutoff on 88 different drugs. We selected ten separately for each column. [Follow the original picks without changing them](follow.csv).

| Model | First | Repeat | Lower | Both | Other |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regression without new data | 3 | 2 | 1 | 1 | 1 |
| Regression with new data | 6 | 4 | 2 | 2 | 2 |
| Only add a flag for data coverage | 4 | 2 | 1 | 1 | 1 |
| Scramble the added data | 3 | 2 | 1 | 1 | 1 |
| Chemical neighbors | 1 | 0 | 0 | 0 | 0 |
| Two other cell lines | 5 | 3 | 1 | 1 | 1 |
| CellGemma with measurements | 1 | 1 | 1 | 1 | 2 |
| CellGemma with generated data | 3 | 2 | 1 | 1 | 2 |
| ParticleGAN with new data, 22 | 1 | 2 | 1 | 1 | 0 |
| ParticleGAN with new data, 251 | 5 | 4 | 1 | 1 | 1 |
| ParticleGAN without new data, 22 | 2 | 0 | 0 | 0 | 0 |
| ParticleGAN without new data, 251 | 4 | 2 | 1 | 1 | 0 |
| Measured swap, 22 | 1 | 2 | 1 | 1 | 0 |
| Measured swap, 251 | 5 | 4 | 1 | 1 | 1 |
| Example mean, 22 | 4 | 4 | 1 | 1 | 0 |
| Example mean, 251 | 4 | 3 | 1 | 1 | 2 |
| Gaussian search, 22 | 3 | 2 | 1 | 1 | 2 |
| Gaussian search, 251 | 4 | 3 | 1 | 1 | 1 |
| Random search, 22 | 4 | 4 | 1 | 1 | 1 |
| Random search, 251 | 2 | 1 | 0 | 0 | 1 |
| Centered, 22 | 2 | 2 | 1 | 1 | 1 |
| Centered, 251 | 3 | 2 | 1 | 1 | 0 |
| Unchanged, 22 | 2 | 2 | 1 | 1 | 1 |
| Unchanged, 251 | 3 | 2 | 1 | 1 | 0 |

Pralatrexate and colchicine accounted for the two repeated matches at both levels. Both came with growth warnings at 10 µM. On a separate test of 62 drugs at two levels within blood estimates, only pralatrexate repeated. Both models found it. Growth at the higher level still raised a warning.

## Could missing data be driving the result?

Of 186 drugs, 172 matched the extra lab by full chemical structure and 121 met the gene coverage requirement. On just those 121, regression moved from 0 to 4 matches. Ordering the raw measured scores directly gave 4. This smaller group excludes 14 of the 22 original signals. Missing values could change what happens on a fresh screen. [Counts](coverage.csv)

None of the 1,000 test shuffles reached six on the listed panel. On the additional panel, 28 reached two or more. The extra data mattered to this fitted rule. The family comparison still does not establish an advantage. The table’s single scramble retrains the combining rule. The [1,000 shuffles](scramble.csv) instead keep its weights fixed and exchange the extra inputs among test drugs with data. Reordering related predictors tests reliance on those inputs. It does not establish efficacy.

With 25%, 50%, 75% and 100% of development families, the original matches in ten went **0, 4, 4, 3** without the extra inputs and **4, 6, 5, 6** with them. These are overlapping samples. The three primary two-sided family tests gave p = 1, 0.375 and 1 in COPD, bone and Alzheimer’s disease, respectively. Each adjusted p was 1 after Holm correction. A zero interval on tied lists means there are no observed net family differences to resample. It does not establish equivalence on new drugs.

## Did ParticleGAN add anything?

No consistent gain. We compared the same weights after replacing each generated input with its measured counterpart. Both runs kept the same ten drugs and the same number of hits. The fourth development fold gave only two distinct top tens per seed across 24 raw proposals. Adding centered proposals to the examples raised this to 24 per seed. The centered lists found two and three, the same as simply reusing the examples.

With the extra inputs, seed 22 failed at step 2. Reversing the same 24 examples completed the run. The other three runs completed in the original order. These were runs of [ParticleGAN 0.18.1](https://pypi.org/project/particlegan/0.18.1/) with the Alzheimer’s Unified v17 settings. We kept both seeds, 22 and 251. The saved representations may have seen these compounds in pretraining. The split keeps families out of the new supervised fit. [Reproduce the weights and the failure logs](REPLAY.md).

## Second set of drugs

We kept the same models and checked 88 compounds in 88 other chemical families. 62 had a usable extra profile. Of the ten chosen with the new inputs, three lacked a lower reading and five lacked a growth result at the higher level.

As a further descriptive check, we found repeat data at the high level for 76 of 88. **2 passed.** Dasatinib cleared the first plate and the others as a group, but some individual plates missed. Copanlisib passed every high-level plate. It lacked growth data. At the two lower levels that fit the [separate blood estimate](../wider_plates/blood.csv), it missed both average and repeat checks.

[All additional drugs](history_drugs.csv) · [Plate results](history_repeats.csv) · [Missing slots](history_follow.csv) · [What this changes](README.md)
