# Fracture risk when considering pioglitazone after stroke

The earlier PROactive diabetes trial found a fracture excess in women and a small numerical decrease in men. A women-only approach to fracture risk would miss men after stroke. In IRIS, among insulin-resistant people without diabetes who had recently had a stroke or TIA, men taking pioglitazone had a higher fracture rate than men taking placebo (hazard ratio 1.83, 95% CI 1.36–2.48). The estimated hazard ratio in women was 1.32 (0.98–1.78). The trial did not establish a difference in relative treatment effect between sexes (interaction p=0.13). These findings also argue against advancing pioglitazone as a fracture-prevention treatment on the strength of its bone-cell RNA prediction. [Original osteoporosis screen](../../STATUS.md) · [PROactive safety findings](https://dailymed.nlm.nih.gov/dailymed/fda/fdaDrugXsl.cfm?setid=4b5506c4-8cc2-44fb-ba2b-0e29fb73943d&type=display) · [IRIS fracture study](https://pubmed.ncbi.nlm.nih.gov/27935736/)

### How much fracture harm accompanied vascular prevention?

IRIS investigators estimated five-year risks in participants grouped by their fracture risk score at entry. The table uses the investigators’ published treatment differences, rounded to one decimal place and expressed per 100 people assigned to pioglitazone versus placebo. Counting the number of people with a first outcome gives different results from counting every recurrent event. The serious-fracture endpoint in this secondary analysis was a fracture requiring hospitalization. [IRIS Table 3 and methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC6557695/)

| Five-year outcome | Lower fracture score, <6 (1,347 people) | Higher fracture score, ≥6 (2,441 people) |
| --- | ---: | ---: |
| Fewer people with stroke or MI (95% CI) | 3.7 (0.2 to 7.3) | 3.5 (0.5 to 6.5) |
| More people with any fracture (95% CI) | 1.8 (−0.7 to 4.4) | 6.4 (3.2 to 9.6) |
| More people with a serious fracture (95% CI) | 0.6 (−0.9 to 2.1) | 3.2 (1.0 to 5.6) |

For each stroke or MI avoided, the point estimates correspond to **0.49 additional fractures in the lower-score group and 1.83 in the higher-score group**. Restricting the harm outcome to serious fractures gives 0.16 and 0.91, respectively. A common tradeoff looks different depending on the outcomes a person values. For example, counting one serious fracture as equal to one stroke or MI gives 3.1 and 0.3 fewer weighted events per 100 in the two groups. Plausible ranges from the two marginal intervals extend from −1.9 to 8.2 and −5.1 to 5.5. Each range has at least approximately 90% joint coverage for its two underlying contrasts under their nominal 95% coverage. No individual-level overlap or covariance is assumed. These are additive weights across outcomes, which may occur in the same person. [Weights, break-even estimates and uncertainty](results.json)

The score was developed within IRIS and 88 participants lacked a risk stratum. It used age, sex, race and ethnicity, disability, BMI and two medication classes. The trial lacked baseline fracture history and osteoporosis diagnosis. The analysis provides no external validation of its six-point cutoff or of the demographic coefficients as treatment-selection criteria. Participants received cautious dose escalation toward 45 mg daily. The parent trial restricted heart-failure eligibility, and 172 people on drug versus 51 on placebo stopped because of edema or weight gain. The two-outcome calculation omits those burdens. [Risk-score limitations](https://pmc.ncbi.nlm.nih.gov/articles/PMC6557695/) · [IRIS primary trial](https://www.nejm.org/doi/full/10.1056/NEJMoa1506930)

### What carried from one trial to the other?

| Study and population | Any fracture in men, placebo → drug | Any fracture in women, placebo → drug |
| --- | ---: | ---: |
| PROactive, type 2 diabetes and macrovascular disease | 2.1% → 1.7% | 23/905 (2.54%) → 44/870 (5.06%) |
| IRIS, after stroke or TIA without diabetes | 3.93% → 6.50% | 8.80% → 10.23% |

PROactive reported cumulative counts over a **mean** follow-up of 34.5 months. The IRIS figures are digitized Kaplan–Meier estimates at that **fixed** time. Follow-up, baseline risks and event ascertainment differed. IRIS specifically elicited and adjudicated fractures. In men, the PROactive risk difference remains between −0.47 and −0.35 percentage points for every integer count that rounds to the label values. In IRIS the corresponding estimate was +2.57 points (2.30–2.91 allowing for plot reading). In women it was +1.44 points (0.80–1.75). The reading ranges measure graphical precision. The male and female point estimates both remained positive when read at 30 and 36 months. At five years the curves gave about +5.2 points in men and +4.8 points in women. [FDA label, section 5.4](https://www.accessdata.fda.gov/drugsatfda_docs/label/2011/021073s043s044lbl.pdf#page=6) · [Original IRIS figure and safety study](https://academic.oup.com/jcem/article/102/3/914/3061916) · [Readable reproduction of both original panels, slide 41](https://cme.tarsusmedicaleducation.com/sites/default/files/course/2022-02/Current%20Treatments%20for%20NASH_A%20Deeper%20Dive.pdf#page=41)

Eight ParticleGAN 0.16.2 fits used the unchanged ALZ formulation, two variants and two seeds. Each model saw one trial and was tested in the other. Equal-weight probability units encode the four source arm risks. A model sample is a generated outcome and adds no trial participants.

| Held study | Source sex/arm frequency, Brier loss | Source placebo rate for both arms | ParticleGAN primary | ParticleGAN challenger |
| --- | ---: | ---: | ---: | ---: |
| IRIS | 0.06997 | 0.07069 | 0.07366 | 0.07366 |
| PROactive | 0.02982 | 0.02905 | 0.02772 | 0.02784 |

In the clinically relevant diabetes-to-stroke direction, neither model generated a single fracture in 4,096 draws per condition per fit. The reverse primary forecast improved the overall score by predicting 3.42% for every group while missing the treatment contrast. Even supplying the true IRIS placebo rates to the empirical PROactive relative risks predicted 3.18% on drug in men and 17.51% in women. The observed IRIS values were 6.50% and 10.23%. A zero model placebo estimate leaves its relative risk undefined. [All forecasts and local-placebo comparisons](results.json)

After scoring, we restored the frozen networks and applied identical latent draws under each treatment label. Both labels changed the continuous output. Averaging the primary model's two seeds trained in PROactive, the scaled continuous drug-minus-placebo differences were +0.085 points in men and +0.270 in women. The male difference changed sign between seeds. Thresholding hid small differences, but the unthresholded outputs also fell well short of the observed fracture excess. The continuous readout has no established calibration for individual risk. [Diagnostic and timing](protocol.md) · [Restored-network results](readout_diagnostic.json)

### Reproduce

Use the repository’s ParticleGAN environment. Verify the exact SHA-256 values for the sources by downloading the FDA label as `label.pdf`, the slide deck as `course.pdf` and the NIH author manuscript JATS as `risk.xml` into one directory. The extractor uses Poppler and Pillow, reads the published subgroup table, and separates the plotted lines from the annual confidence bars. An independent read from a separately rendered full slide agreed within 0.08 percentage points at all 16 landmarks. [NIH JATS](https://pmc-oa-opendata.s3.amazonaws.com/PMC6557695.1/PMC6557695.1.xml) · [Extraction and source hashes](extract.py)

```bash
python -B research/pioglitazone_fractures/extract.py /path/to/sources
for held in proactive iris; do
  for variant in primary challenger; do
    for seed in 22 251; do
      python -B research/pioglitazone_fractures/fit.py "$held" "$variant" "$seed" || exit 1
    done
  done
done
python -B research/pioglitazone_fractures/evaluate.py
python -B research/pioglitazone_fractures/readout_check.py
python -B research/build.py --check
```
