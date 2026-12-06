# Can community fall forecasts identify effective exercise programs in osteoporosis?

The 5.5-week Nijmegen program enrolled 96 people with osteoporosis and a history of falls. Over one year the exercise group averaged 0.72 falls per person-year against 1.18 with usual care, or 46 fewer fall events per 100 person-years. The published rate ratio was 0.61 (95% CI 0.40–0.94). Balance confidence improved. Activity levels and quality of life showed no clear difference. This is direct evidence for the short program in people resembling those enrolled. Its effect on fractures remains uncertain. [Smulders randomized trial](https://pubmed.ncbi.nlm.nih.gov/21044715/)

Mikó randomized 100 women with established osteoporosis and a previous fracture. Both arms continued usual osteoporosis medicines. The intervention added 30 minutes of balance exercise three times a week for a year. Among 49 exercise and 48 control completers, six and 11 people fell at least once, with seven and 16 total falls respectively. Using the review's rounded annual rates of 0.14 and 0.33 gives a crude rate ratio of 0.42. The reported 0.534 instead matches the relative risk of becoming a faller, with P=0.17. The observed faller risk difference was −10.7 percentage points. Assigning the three missing participants every possible binary status gives −14 to −8 points in this sample. Those bounds address missingness only. Randomization uncertainty remains. Balance-test performance improved. [Mikó randomized trial](https://doi.org/10.2340/16501977-2349) · [Faller sensitivity](faller_sensitivity.csv)

The model’s interval left the Nijmegen result unresolved. In Mikó, the comparator rate of 0.33 was below the 0.69 minimum seen during training. The model flagged more falls with exercise, opposite to the crude observed direction, and the observed exercise rate fell outside the band. Such a forecast would mislead a program decision at low underlying fall rates.

## Fall rates per person-year

| Trial and comparator input | Comparator | Model | Prediction band | Observed exercise rate | In training range |
|---|---:|---:|---:|---:|:---:|
| Smulders | 1.18 | 1.05 | 0.58–1.89 | 0.72 | Yes |
| Mikó | 0.33 | 0.83 | 0.46–1.49 | 0.14 | No |

## How well did the model transfer?

Eleven community trials supplied training data, six separate trials calibrated the interval and four tested performance. The source review contributed 30 trials before exclusions. The disease trials above were kept out of all three groups. The three project reports share the same community benchmark. No participant-level prediction was attempted. [Selection by trial](selection.csv) · [Study protocol and source](PROTOCOL.md)

Mean absolute log error gives equal weight to each trial. Smaller values indicate closer forecasts. On the four reserved community trials, ridge regression averaged an absolute error of 0.063 falls per person-year and covered all four observed rates. The primary model averaged 0.161 and covered three. Its only community coverage miss was close to the reporting precision. Lipsitz’s published 0.46 falls per person-year lies just below the lower bound of 0.4615. The underlying unrounded rate could be inside the band. The primary model’s interval excluded the comparator twice, both times outside the training input range (0.69–2.40). The two ALZ variants produced identical predictions for each seed at the evaluated inputs. Each training condition contained a single arm-rate pair. Repetition and model draws add no independent trials.

| Method | Community error | Disease error | Disease rates inside band |
|---|---:|---:|---:|
| ALZ primary | 0.230 | 1.079 | 1/2 |
| ALZ challenger | 0.230 | 1.079 | 1/2 |
| Carry control forward | 0.490 | 0.676 | 0/2 |
| Mean log rate ratio | 0.414 | 0.428 | 1/2 |
| Median active rate | 0.391 | 1.008 | 1/2 |
| Ridge regression | 0.091 | 0.730 | 1/2 |

The primary model failed the prespecified requirement to beat every simple baseline on both sets. The interval targets 80% marginal coverage for exchangeable new trials. A disease-specific program with a different active comparator, delivery schedule or case mix can have a different error distribution. For care decisions, the trial's measured treatment contrast and its uncertainty carry more weight than a forecast of a single arm. [All predictions](scored.csv) · [Mean errors, interval widths and coverage](comparison.csv) · [Model decision](decision.json)

## Reproduction

Use the reference Python 3.11 research environment. The formulation checker verifies the PyPI release and wheel hash. The repository replay regenerates the published files from committed weights. To train from scratch in a separate checkout, run the four fits before replaying. The source extraction is optional and requires pdfplumber. The input PDF's SHA-256 is checked before reading the two pages. The checkout already includes the extracted rates. [Numerical source table](source.csv) · [Extraction script](extract.py)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt
python research/verify_formulation.py --check-pypi
python research/falls/prepare.py
for variant in primary challenger; do
  for seed in 22 251; do
    python research/falls/model.py fit "$variant" "$seed"
  done
done
python research/falls/model.py freeze
python research/falls/bands.py
python research/falls/score.py
python research/falls/missing.py
```
