# Did ParticleGAN find more of the missing gene signals?

**No. It found zero and one in ten picks.** Looking at the three closest chemical neighbors found three. All three are weak treatment leads. Only linezolid fit the earlier blood estimates and every lower reading went the wrong way.

## The same ten places for everyone

Of 143 drugs missing the original 10 µM test, 135 had a structure match. **100 of those 135** had saved model inputs. We ranked all 100 before seeing the new results. Seven matched the lab target, 70 missed and 23 were unknown.

By coincidence **100 of the same 135** also had enough genes for a lab result. Only **77** had both inputs and a result. Another 23 had a result without the features, including two matches. The remaining 12 lacked both. This is why the main report counts nine gene matches and the model comparison counts seven.

| How we chose ten | Matches | Misses | Unknown | Matches within earlier blood estimate |
| --- | ---: | ---: | ---: | ---: |
| Three chemical neighbors | 3 | 5 | 2 | 1 |
| Earlier assay networks | 2 | 8 | 0 | 1 |
| CellGemma with the drug | 1 | 8 | 1 | 0 |
| CellGemma with measured cells | 1 | 5 | 4 | 0 |
| CellGemma with generated cells | 2 | 4 | 4 | 0 |
| Combined, measured cells | 3 | 4 | 3 | 0 |
| Combined, also using generated cells | 3 | 3 | 4 | 0 |
| ParticleGAN 22, retry | 0 | 8 | 2 | 0 |
| ParticleGAN 251 | 1 | 6 | 3 | 0 |

[Every pick](results_per_pick.csv) · [All methods](methods.csv) · [Full rankings](scores.csv.gz) · [What missing results could change](differences.csv)

## How could we decide with missing outcomes?

Count a shared unknown the same way on both lists. Give every other unknown to the model that needs it most. **Neither ParticleGAN list could beat three neighbors on these ten picks.** Seed 22 could trail by one to five matches. Seed 251 could tie or trail by up to three. The latter shared three picks with the neighbors, including palbociclib, which lacked enough genes. These are exact limits for the saved lists. They do not establish which model would win on new drugs.

The 95% ranges for the observed differences from resampling chemical families were −7 to 0 and −5 to 0. These describe how the observed contributions change as families get more or less weight. We did not award hits for unknowns, refit the rules or refill the lists in that check. The development split, the search over many methods and uncertainty about new donors limit generalization. No method met the advancement rule.

## What did the networks add?

The generated version of the disease pattern changed **one of 402** decisions across the wider panel, tryptophan. It changed none of the 221 bone-list decisions. For each fitted proposal rule we also replaced the three generated-state inputs with the matching measured versions. The same ten survived in five of six comparisons. In the remaining one, seed 251 on the missing group, bexarotene took the place of enzalutamide. Bexarotene missed and enzalutamide was unknown.

We used the actual [ParticleGAN 0.18.1 trainer](../repurpose/release.py) and Alzheimer's Unified v17 to propose 16 weights from 24 successful examples. The original seed 22 run stopped at step 7. [Reversing example order](NUMERICS.md) completed the run. This retry cannot meet our reliability requirement. The 24 final proposals produced only two distinct top tens over all 467 ranked drugs in that run and one in seed 251. Centering the proposals and adding them to the 24 starting examples gave 24 different lists in each run. Each found one new-group match, just as the unchanged examples did.

Using 25%, 50%, 75% and all eligible training families, the neighbor model found 2, 2, 2 and 3 matches. The combined measured model found three each time, with 4, 3, 2 and 3 unknowns respectively. [Learning curves](learning.csv) · [Proposal diversity](search.csv) · [Weights](weights.csv)

## Did the earlier models hold up?

We replayed all 33 [earlier rules](../repurpose/rankings.csv) plus the old target-cell measurement as a direct comparator. The earlier ParticleGAN tens had one new-lab match each, with four and five unknowns. Requiring a structure match before choosing ten among the original 172 still gave one each. Choosing the ten strongest old measurements gave three matches, all three that could be scored. The remaining seven were unknown.

The wider panel included 467 exact matches with features, 348 with usable effects, 27 matches and 299 chemical families among those measured. The highest observed count was three of ten. Earlier assay networks reached three with all ten results available. No high-level signal turned into a pair of gene matches within the earlier lower blood estimates.

[Study plan](PLAN.md) · [Replay](REPLAY.md) · [Back to the nine drugs](README.md)
