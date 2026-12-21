# Did our search find a new use for a drug in osteoporosis?

**No. We missed a drug that prevented fractures.** Both lists missed **zoledronic acid**. It rose from fourth to third of four drugs in our model, one place outside the top two. In a two-year trial, 1.6% of men on it had a new spine fracture on imaging versus 4.9% on placebo. Both lists chose **odanacatib**. It reduced fractures but raised stroke risk. Development stopped.

We asked Google’s **CellGemma** which drugs might shift gene activity toward a healthier pattern. We now read both increases and decreases. One list uses tissue patterns learned by **ParticleGAN 0.19.0**, the other uses measurements. **Vitamin K1 moved to first, but the picks stayed the same.** [Compare all 4 drugs](research/treatment/current_v17/SECOND_GENE.md) · [First test](research/treatment/current_v17/EVERYDAY.md) · [Repeat trials](research/treatment/current_v17/RECOVERY.md)

![Both lists chose vitamin K1 and odanacatib. Zoledronic acid, which reduced fractures, rose from fourth to third and stayed outside the top two.](docs/second-gene.svg)

## Does the vitamin K1 result hold up?

Both lists also picked **vitamin K1**. A trial recorded 11 fractures on K1 and 21 on placebo. We checked how many women had a fracture. Over four years it was **9 of 217 versus 20 of 223**, a secondary finding.

The main bone density tests found no clear benefit. We’d look for another trial of K1 in women with low bone mass after menopause, with fractures as a main outcome. This finding doesn’t justify starting a supplement. [Review the evidence and risks](research/treatment/current_v17/EVERYDAY.md)

[Open the report](https://difflabai.github.io/osteoporosis-perturb-gan/) · [Look up 329 medicines](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Compare the three searches](https://difflabai.github.io/copd-perturb-gan/searches/)

## Did the lab screen find a lead?

**No reliable lab lead. The growth tests disagreed.** Of **329 medicines**, 160 fell short and 168 lacked enough data. **Azacitidine** looked promising in one test, but cells grew poorly in two others. We’d set it aside.

![Osteoporosis. Of 329 medicines, 1 depends on the study, 160 fell short and 168 had too little data.](docs/decision.svg)

We also found enough repeat tests for 161 drugs, up from 120. Only pralatrexate changed gene activity consistently at both levels. Growth tests raised concerns. [Which bone tests repeated?](research/treatment/current_v17/PLATES.md) [Earlier bortezomib check](research/treatment/clinical_overlap/README.md)

<details>
<summary>What did the two lab checks measure?</summary>

1. **Gene activity.** Did the drug counter the changes in gene activity seen as cells that break down bone mature? We required a clear change at two drug levels within the estimated range in blood.
2. **Cell growth.** At similar levels, did cells grow at least 80% as much as cells without the drug?

We checked medicines listed in the US or Canada. We needed two reliable lab readings within the estimated blood range. The lower level had to be at most half the higher one. These lab tests can’t establish a benefit to patients. Drug levels in blood can differ from those in bone. [How we compared medicines](research/treatment/exposure_gaps/PLAN.md)


[Find missing tests](https://difflabai.github.io/copd-perturb-gan/comparisons/#find?show=all&disease=osteo) · [Compare all three diseases](https://difflabai.github.io/copd-perturb-gan/searches/) · [See the 5 osteoporosis plans for missing tests](https://difflabai.github.io/copd-perturb-gan/searches/#find?show=fits&disease=osteo)

</details>

## What did ParticleGAN add?

After we fixed training, the model learned how bone cells change as they mature. A simple average still predicted the difference more accurately in people left out of training. [What we fixed in ParticleGAN](research/treatment/current_v17/LABELS.md) · [Repeat the training](research/treatment/current_v17/RELEASE.md#run-the-current-training-comparison)

**ParticleGAN went from six to eight complete lab passes in 20.** A simpler model got nine. A vote on one pick per group cut our count to five. The only extra medicine to pass was cortisone acetate, which carries a fracture warning. [See the new choices](research/treatment/current_v17/SIGNED.md)

[Did feedback help?](research/treatment/current_v17/ITERATION.md) · [What happened in a second lab?](research/treatment/current_v17/SPIN.md) · [More model tests](research/treatment/current_v17/README.md) · [Earlier results](HISTORY.md)

<details>
<summary>See the earlier lab and ranking charts</summary>

![At the same azacitidine level, median signals were 99% of control in the PRISM repeat, 31% in the first run and 31% in the NCI screen.](docs/search.svg)

![In ten picks each, both ParticleGAN runs and chemical similarity found one repeat. CellGemma drug features found three, and one other cell type found five, four with growth warnings.](docs/methods.svg)

![Lab repeats agreed on the order 68% of the time at the high level and 59% at lower levels. Regression matched the high-level order 58% of the time. ParticleGAN matched 53% and 55%.](docs/order.svg)

[Measurements and rankings](research/treatment/repurpose/README.md) · [Scoring protocol](research/PROTOCOL.md)

</details>

## Explore the evidence

[When do bone scans predict fractures?](research/treatment/fractures/README.md) · [What happened with azacitidine?](research/treatment/growth_panels/README.md)

[All comparisons](RESEARCH.md) · [Treatment studies](research/treatment/README.md) · [Study guide](STUDY_GUIDE.md) · [Clinical evidence](STATUS.md#clinical-evidence-reviewed-separately)
