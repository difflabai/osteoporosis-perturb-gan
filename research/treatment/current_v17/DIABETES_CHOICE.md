# Did empagliflozin prevent more broken hips than sitagliptin?

**We have no usable answer for that pair.** Our model picked empagliflozin. [Their trial](https://clinicaltrials.gov/study/NCT01177813?tab=results) didn’t list the hip fracture outcome we needed. Across 11 trials of related drugs, we found just one person with a serious event labeled hip fracture. That trial tested a different drug.

[What changed when we compared 30 diabetes trials?](MATCHED_REPORTS.md) Our strongest reason to study linagliptin is fewer serious reports of low blood sugar. The hip fracture results conflict.

![Only one trial listed hip fractures. One person on canagliflozin and none on sitagliptin had one. There was no hip fracture count for empagliflozin versus sitagliptin.](../../../docs/diabetes-choice.svg)

**What the trials tell us.** The [one hip fracture report](https://clinicaltrials.gov/study/NCT01137812?tab=results) was among 377 people taking canagliflozin. There were none among 378 taking sitagliptin. A [different trial](https://clinicaltrials.gov/study/NCT02532855?tab=results) listed one fracture of the femoral neck on each side. We kept the terms separate. These trials did not establish an effect on fragility fractures in people with osteoporosis.

**Could a US survey fill the gap?** We had follow-up on 121 and 282 people aged 65 or older with diabetes and no fracture recorded in the first year. Too few fractures were recorded to compare the two drug classes. Fewer than ten in each group had a recorded osteoporosis diagnosis.

## Did the model help?

Empagliflozin ranked first and sitagliptin second. The earlier ParticleGAN setting reversed that choice. On the only pair with a hip fracture count, every tissue method chose the side without the event. A rule that always picked a DPP-4 inhibitor did just as well.

## Why we set the stair finding aside

The [survey follow-up](DIABETES_CHOICE_METHODS.md) found new trouble climbing ten steps in 12 of 60 people taking empagliflozin and 14 of 125 taking sitagliptin. These were people who initially had no difficulty. The gap was **8.8 more per 100** with empagliflozin before adjustment and **13.2 more** after adjustment. We checked what was driving that difference.

* **One report mattered too much.** One person accounted for 54% of the weighted reports on sitagliptin. Fourteen actual reports on that side had the statistical weight concentration of fewer than three equally weighted reports.
* **We tried many comparisons.** The difference didn’t clear the correction across the 16 secondary questions here or the 42 across all three projects. Only two of seven checks leaving one year out had enough data.
* **We couldn’t confirm a broader mobility difference.** There were too few observations or events for the named pair. The wider drug groups pointed in the same direction on the stairs, especially in people with a repeat purchase. The differences for walking three blocks and a mile were uncertain. These checks reuse people.

This deserves a check in separate data. It does not establish that either drug caused trouble climbing stairs, falls or fractures.

## What would we study?

In [US Medicare records](https://pubmed.ncbi.nlm.nih.gov/34705014/) fracture risk was similar across these two classes. The estimated hazard ratio was 0.90 with a 95% interval of 0.73 to 1.11. Our [earlier comparison](METABOLIC.md) found fewer serious reports of low blood sugar with linagliptin than glimepiride. That is a different choice. We could not confirm fewer injuries.

**Keep fracture prevention and safe movement as the tests.** We would prioritize a comparison that records confirmed falls, low blood sugar, fractures and mobility together. These data offer no reason to choose between empagliflozin and sitagliptin to protect bone.

[How we counted, model results and harms](DIABETES_CHOICE_METHODS.md) · [Every trial](diabetes_choice/arms.csv) · [All eight drugs](diabetes_choice/scores.csv) · [Earlier screen](METABOLIC.md)
