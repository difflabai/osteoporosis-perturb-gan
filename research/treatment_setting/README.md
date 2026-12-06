# Does hip-fracture prevention with calcium and vitamin D transfer from residential care to the community?

The randomized comparisons give different answers across populations. Decalyos II observed 42 fewer women with a hip fracture per 1,000 in residential care, with a wide interval. In the much larger Women’s Health Initiative (WHI), the estimate was 1.4 fewer per 1,000 over seven years, alongside 3.7 more people per 1,000 reporting a clinically diagnosed urinary stone. RECORD found little evidence of benefit in previously mobile older adults after a low-trauma fracture. These results give little support for promising residential-care levels of fracture prevention from routine community supplementation. [Decalyos II](https://doi.org/10.1007/s001980200023) · [RECORD, Table 3](https://gwern.net/doc/vitamin-d/2005-grant.pdf#page=5) · [WHI fractures](https://doi.org/10.1056/NEJMoa055218) · [WHI stones](https://pmc.ncbi.nlm.nih.gov/articles/PMC3127502/)

| Randomized comparison | Participants with hip fracture, combination and placebo | Difference per 1,000, active minus placebo (95% CI) |
|---|---:|---:|
| Decalyos II, two years | 27/393 and 21/190 | −41.8 (−98.4 to +5.5) |
| RECORD, follow-up 24–62 months | 46/1,306 and 41/1,332 | +4.4 (−9.4 to +18.4) |
| WHI, mean seven years | 175/18,176 and 199/18,106 | −1.4 (−3.5 to +0.7) |

Decalyos II enrolled institutionalized ambulatory women with a mean age of 85.2 years and tested 1,200 mg calcium plus 800 IU vitamin D daily. RECORD used 1,000 mg plus 800 IU. By 24 months 54.5% of participants across the RECORD arms were still taking study tablets. WHI used 1,000 mg plus 400 IU in women aged 50–79 and allowed personal supplements. WHI’s published hip-fracture hazard ratio was 0.88 (0.72–1.08). The stone counts were 449/18,176 versus 381/18,106, an excess of 3.7 per 1,000 (0.6 to 6.7). These absolute risks apply over each trial’s own follow-up. [RECORD design and adherence](https://doi.org/10.1016/S0140-6736(05)63013-9) · [WHI survival analysis](https://doi.org/10.1056/NEJMoa055218) · [Recalculated intervals](clinical.csv)

### Which practical intervention has evidence in residential care?

The earlier Decalyos I trial also observed fewer hip fractures with calcium and vitamin D in elderly women. Its 18-month intention-to-treat analysis recorded 80 versus 110 hip fractures. A separate Australian trial randomized 60 care facilities with low baseline dairy provision to add milk, cheese and yoghurt or continue their menus. Residents were vitamin D replete. The intervention added about 562 mg calcium and 12 g protein per day. There were 121 versus 203 fractures of any type (cluster-adjusted HR 0.67, 95% CI 0.48–0.93). The post hoc hip analysis gave HR 0.54 (0.35–0.83) with 42 versus 93 events. That result supports a food-service intervention in similar facilities with inadequate intake. The design cannot attribute the effect separately to calcium and protein. [Decalyos I, Table 3](https://doi.org/10.1056/NEJM199212033272305) · [Cluster-randomized food trial](https://www.bmj.com/content/375/bmj.n2364)

### Could the model anticipate the change in setting?

The primary v17 forecast a crude risk ratio of 1.08 for both later trials. The observed ratios were 1.14 in RECORD and 0.88 in WHI. Assuming equal risks was closer for WHI and farther off for RECORD. The historical training data contained six pairs from four bisphosphonates. The model has no input for residence, nutrient intake, adherence or follow-up length. Applying the Decalyos II ratio to the later placebo risks would predict 11.6 fewer hip fractures per 1,000 in RECORD and 4.2 fewer in WHI. Those are hypothetical translations. The direct randomized estimates above remain the relevant measures for each population. [All forecasts](scored.csv) · [Absolute-risk translation](absolute.csv) · [Between-trial uncertainty](shifts.csv)

### Reproduce the comparison

The four historical checkpoints use the original ALZ Unified v17 primary and challenger settings and seeds 22 and 251 on ParticleGAN 0.16.2. Forecasts were committed before scoring the later-trial estimates. Some published results were visible during study selection. Run these commands from the repository root in the reference Python 3.11 environment. [Protocol](PROTOCOL.md) · [Earlier inputs](anchors.json) · [Later sources](later.json) · [Checkpoint receipts](checkpoints.csv)

```sh
python -m pip install -r research/patient_outcomes/requirements.txt scipy==1.16.0
python research/verify_formulation.py --check-pypi
python research/treatment_setting/freeze.py
python research/treatment_setting/score.py
python research/treatment_setting/clinical.py
python research/treatment_setting/absolute.py
```
