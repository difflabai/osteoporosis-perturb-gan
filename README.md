# Preventing fractures in osteoporosis

**RG-108 and DMOG passed both checks in human cells.** ParticleGAN picked them on its first shortlist. Both raised a bone formation marker while cell activity stayed above our cutoff. [Simpler methods](research/treatment/feedback/within/README.md) missed both in their first five picks.

![RG-108 and DMOG reached 122% and 121% of the untreated marker level, with cell activity at 84% and 92%. Daminozide and CBHA also passed. C646 missed the marker cutoff.](docs/candidates.svg)

## What to test next

Do the cells deposit more mineral at drug levels people could tolerate? [Other studies](research/treatment/feedback/within/FUNCTION.md) disagree. A marker alone cannot tell us whether bones get stronger.

## In people

A [separate trial of minodronate](research/treatment/human_use/README.md) in Japanese women with previous spinal fractures found fewer new ones on imaging over two years.

<details>
<summary>Compare spinal fracture risk with placebo</summary>

![Estimated risk of a new spinal fracture was 10.4% on minodronate and 24.0% on placebo.](docs/people.svg)

</details>

## What did the models add?

[Eight of ten compounds passed](research/treatment/feedback/within/README.md) when we combined five picks from ParticleGAN with five from a statistical model. The statistical model alone found six. We tried this after seeing the results. Two simpler combinations also found eight. With a second ParticleGAN run, the total fell to five.

[Explore both charts](https://difflabai.github.io/osteoporosis-perturb-gan/) · [Treatment decisions](research/treatment/README.md) · [Full report](RESEARCH.md) · [Methods and models](STUDY_GUIDE.md)
