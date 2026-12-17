# Did the same drug look promising for more than one reason?

**No new treatment lead for osteoporosis.** Nine of 158 drugs matched the bone pattern on both readings. Three kept the match at a lower level. All three raised growth warnings there. Eight were above our blood estimate. We lacked one estimate.

ParticleGAN found the only two matches without a growth warning, alpelisib and azacitidine. A simple average found both too. Neither matched at the next lower level. Our separate two-level result for azacitidine still depends on which blood study we use.

![14 repeat changes in 158 medicines. 9 were closer to the intended pattern. 7 growth warnings, 2 clear and 0 unknown. 3 of 8 matched at both levels.](../../../docs/three-patterns.svg)

[All 158 medicines](drugs.csv) · [Compare the models](methods.csv) · [Back to the drug search](https://difflabai.github.io/osteoporosis-perturb-gan/#three-patterns)

## Which high-level matches held up?

We checked the same drug sample against patterns from lung, bone and brain studies. We wanted a strong shift away from the **bone cell maturation pattern** that was also stronger than the shift away from either alternative. We required both the first reading and the average of the remaining readings to pass. The readings came from THP1 leukemia cells.

| Drug | Growth | Lab level vs blood estimate | Matched at lower level? | Passed earlier rule? |
| --- | --- | --- | --- | --- |
| Adapalene | Low | Above | No | Yes |
| Alpelisib | Clear | Above | No | Yes |
| Azacitidine | Clear | Above | No | Yes |
| Bosutinib | Low | Above | No | Yes |
| Colchicine | Low | Above | Yes | Yes |
| Midostaurin | Low | Above | No | Yes |
| Pralatrexate | Low | Above | Yes | Yes |
| Tirbanibulin | Low | Above | Yes | Yes |
| Valrubicin | Low | Missing | Missing | Yes |

Growth comes from a separate test near the same level. Low means below 80% of control. A clear growth check cannot establish safety. The blood estimate is the lower estimate of the peak free concentration. It does not measure what reached the cells. The high lab level was 10 µM. We used the next lower level with repeat readings for each drug where available.

Of 155 medicines with a lower test, three matched at both levels. For colchicine, pralatrexate and tirbanibulin, median growth in a separate test near the lower level was only 15%, 21% and 17% of control, respectively. Pralatrexate alone was within the blood estimate there. All eight matches with enough solvent measurements survived that adjustment.

## Why the totals differ from the earlier chart

The [earlier test](../shared_tests/README.md) used all available genes for osteoporosis and a single cutoff. We used the 872 genes shared by all three projects and recalculated thresholds for each pattern and reading. Nine of the 11 earlier signals also matched the bone pattern more closely. Duvelisib and sunitinib matched another pattern more closely on at least one reading.

The same 46 drugs had repeat data in all three studies. Of those, **3 matched here**. The full screen covers 498 different medicines across the three studies. A medicine may appear in several studies. Other patterns can reflect real shared biology. A closer match cannot establish a disease-specific effect.

## Did ParticleGAN improve the next ten picks?

**Each new ParticleGAN list found two matches. A model using PC3 cell responses found four, three with growth warnings. ParticleGAN and the simple average both found alpelisib and azacitidine.** We gave 51 rankings the same 158 drugs and ten places each. The comparison rule was fixed before opening these results. The data had been analyzed for other questions.

| How we picked ten | Matches in ten |
| --- | ---: |
| PC3 cell model | 4 |
| Original ParticleGAN runs | 1 and 1 |
| Average of good examples, new objective | 2 and 2 |
| New ParticleGAN runs | 2 and 2 |
| Same weights with measured inputs instead | 2 and 2 |

Exchanging the generated cell inputs for measured ones left **all ten choices unchanged in both new runs**. The measured and generated patterns selected the same nine matches. These are different checks. One changes the model inputs. The other changes the reference used to score a drug.

These measurements concern normal cell maturation. To prioritize a treatment we would need evidence that it reduces bone loss while preserving formation and cell health. No fracture outcome was measured here.

[All matches](matches.csv) · [First and remaining readings](listed.csv.gz) · [Earlier decisions](../parent_levels/current.csv) · [All ten-place lists](picks.csv) · [Paired differences and intervals](comparisons.csv) · [How to reproduce the test](REPLAY.md)
