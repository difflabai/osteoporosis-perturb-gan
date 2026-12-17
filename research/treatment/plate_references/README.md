# Can we compare osteoporosis drugs tested separately?

**Separate tests gave us a clue at high drug levels.** They got the order right 77% of the time. That dropped to 57% among 30 medicines that fit our blood estimates and growth checks.

![Separate readings got 77% right at the high level, 59% at lower levels and 57% within blood estimates and growth checks. Chance averages 50%.](../../../docs/plate-references.svg)

We can use the high-level pattern to plan a check in a new lab. Keep the missing lower tests. A change in leukemia cells cannot tell us whether a drug prevents fractures.

## How do we know?

We hid a test where two drugs were measured together on a lab plate. Using a separate plate for each medicine, we guessed which drug moved gene activity further in the desired direction in leukemia cells. Then we checked the hidden result. Even the higher score can miss both treatment requirements.

| Separate readings | Drugs | Distinct pairs | Hidden plates | Correct | 95% range |
|---|---:|---:|---:|---:|---:|
| High level | 131 | 782 | 17 | 76.6% | 67–85% |
| Lower levels | 92 | 743 | 18 | 59.0% | 54–65% |
| Within blood estimates | 58 | 265 | 9 | 56.9% | 47–65% |
| Blood and growth checks | 30 | 86 | 8 | 56.6% | 41–71% |

Each drug gets the same weight. Ranges show how the result varies when we give different amounts of weight to whole chemical families. The high level was 10 µM. A pair can appear at several levels and in several rows. The last two rows require that both lab concentrations fit our estimates of the available drug in blood. The last row also requires [growth of at least 80%](../individual_wells/tables.py) in nearby tests. The groups differ, so a lower percentage cannot tell us what changing the dose alone would do.

**How many gaps could this cover?** We found 37 pairs we could try to compare this way, involving 17 medicines. At the levels that fit both checks we could test the shortcut on only eight shared plates. The result could be luck. We left these pairs unscored. Even a correct order can’t supply a missing concentration, prove safety or tell us whether either treatment works.

## Did the extra information help?

At the high level both ParticleGAN runs got about 76% right. Using other drugs as reference points gave the same result. Only 15 medicines changed positions between the separate and shared tests. A repeated position can make tests look more alike.

| Method | High | Lower | In range | Also growth |
|---|---:|---:|---:|---:|
| Separate readings | 76.6% | 59.0% | 56.9% | 56.6% |
| Adjust for drug-free samples | 75.9% | 59.1% | 59.6% | 58.9% |
| Adjust for common drugs | 76.0% | 59.2% | 57.4% | 56.6% |
| Both adjustments | 75.2% | 59.3% | 56.8% | 57.1% |
| Regression with all signals | 75.7% | 58.7% | 57.5% | 58.9% |
| Regression without generated patterns | 75.7% | 58.7% | 57.2% | 58.1% |
| CellGemma with measured pattern | 56.2% | 49.8% | 44.5% | 43.2% |
| CellGemma with generated pattern | 55.8% | 49.5% | 43.7% | 41.6% |
| Other cell types | 56.2% | 49.3% | 47.4% | 44.0% |
| ParticleGAN 1 | 75.4% | 59.5% | 56.9% | 56.3% |
| ParticleGAN 2 | 75.7% | 59.9% | 58.4% | 58.6% |

A drug that appears on both plates can reveal how far one plate tends to read above the other. We tried this with many common drugs at once. We also trained ParticleGAN to combine those corrections with other data, including CellGemma predictions. Neither run consistently beat simply comparing the two readings or correcting them using drug-free samples.

Both source positions changed for just 35 of 782 high-level comparisons. Those covered 15 drugs and six shared plates. In the blood and growth group only two comparisons had a single shared plate. They cover four medicines. That gives us little evidence about genuinely separate plates.

[See the 12 main methods](comparison.csv) · [All 46 methods and checks](agreement.csv) · [Uncertainty](ranges.csv) · [Coverage](reach.csv) · [Plan](PLAN.md) · [Reproduce](REPLAY.md)
