# Zoledronic acid prevented new spine fractures in three trials

**About 3 to 6 fewer people per 100 had a new spine fracture on X-ray over two years.** Our first search put zoledronic acid third out of four. Counting how many fractures were prevented moved it to first. We went back to check whether that result held in other groups.

![Over two years, about 3.3 fewer men per 100, 5.5 fewer women per 100 and 5.8 fewer people per 100 in Japan had a new spine fracture on X-ray with zoledronic acid. All three intervals favor treatment.](../../../docs/same-question.svg)

## What did we learn by matching trials?

We matched a yearly infusion of 5 mg against placebo, the same two-year visit and the same question. How many people had at least one new spine fracture on imaging?

| Trial | Zoledronic acid | Placebo | Fewer people per 100 (95% range) |
| --- | ---: | ---: | ---: |
| [Men with osteoporosis](https://www.ncbi.nlm.nih.gov/books/NBK391002/?report=printable) | 9/553 | 28/574 | 3.3 (1.2 to 5.5) |
| [HORIZON, postmenopausal women](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2007/022080s000_MedR_P1.pdf#page=50) | 63/2,822 | 220/2,853 | 5.5 (4.4 to 6.6) |
| [ZONE, mostly women in Japan](https://link.springer.com/article/10.1007/s00198-016-3736-y) | 10/330 | 29/327 | 5.8 (2.2 to 9.7) |

Some scans were missing. In ZONE, even assigning a new fracture to all three omitted people on treatment and none of the five omitted on placebo leaves **4.8 fewer per 100**. The same extreme check could reverse the other two results. Earlier scans may stand in for later ones.

The [long-term care trial](https://clinicaltrials.gov/study/NCT02589600?tab=results) in our original screen counted fractures of all kinds over time and found no clear benefit. That matters for frailer patients. An X-ray result alone cannot tell us whether someone had less pain, walked further or stayed independent.

## What could change the choice?

**Harms matter.** In [HORIZON](https://www.nejm.org/doi/full/10.1056/NEJMoa067312), about 8 more people per 1,000 had a serious heart rhythm problem called atrial fibrillation over three years. In [ZONE](https://link.springer.com/content/pdf/10.1007/s00198-016-3736-y.pdf#page=8), 39 in 100 developed fever versus 3 in 100 on placebo. Kidney function matters for this [existing treatment](https://www.ema.europa.eu/en/documents/product-information/aclasta-epar-product-information_en.pdf#page=4). The next useful comparison would pit it against another available drug and track painful fractures, mobility, kidney problems and reasons for stopping.

**ParticleGAN got the order right and underestimated all three benefits.** Given the change in hip bone density and the fracture risk in the placebo group, it missed by 1.36 people per 100 on average. A straight line missed by 1.06. The useful change was [how we scored the shortlist](PREFERENCES.md). It worked before model training.

[Checks, missing scans and forecasts](MATCHED_EVIDENCE_METHODS.md) · [First comparison](RECOVERY.md) · [Every trial in the first search](rank_transfer/trials.csv)
