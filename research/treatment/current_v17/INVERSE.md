# Did a reverse drug search improve the shortlist?

**The reverse search could never have found the three warnings.** It could rank 31 of 79 drugs. All three that lowered the bone formation marker fell outside that list. Two have measured RNA we can still use.

![DrugReflector matched 31 of 79 drugs. None of the three warnings were in reach. Every rule scored zero on the matched set.](../../../docs/inverse.svg)

## Can we recover the missing drugs?

**Scriptaid and AGK2 appear in the public compound catalogue.** The full structure keys match. Both have RNA measurements near the reference level. Neither experimental identifier is one of the 9,597 possible model answers. The third warning, 4-iodo-SAHA, lacked a usable match. Looking up another brand name would not restore these scores.

| Missed drug | Day 14 marker relative to control | Upper reading | Metabolic warning |
| --- | ---: | ---: | --- |
| 4-iodo-SAHA | 56% | 57% | No |
| AGK2 | 63% | 64% | No |
| Scriptaid | 64% | 66% | No |

The [original screen](../wider_tests/outcomes.csv) measures alkaline phosphatase per unit of DNA. We looked for an upper reading at most 70% of control. A lower marker alone cannot show that a drug makes bones weaker or increases fractures.

**Valproic acid** ranked fourth in the combined list. The marker reading was missing and an early metabolic reading was only 55% of control. **CAY10603**, fifth, had a low metabolic reading at day 14 with a formation marker above control. We kept those two warnings separate from the missing and negative marker results. UNC0321, UNC1215 and GSKJ2 were the other picks.

**Patient outcomes.** Only odanacatib of the four [small molecules with a fracture result](EVERYDAY.md) had a matching output. One compound cannot tell us which ranking works. To find out if a treatment prevents fractures, the [direct comparisons](COMPARATORS.md) carry more weight.

## How did the three networks work together?

[ParticleGAN 0.19.0](LABELS.md) learned the tissue patterns. We used those twice. The [forward search](CONTEXT.md) combines chemical structure with Google’s [CellGemma](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) estimates for each drug. It learns to predict the lab outcome from other chemical families. The new [reverse search](https://github.com/Cellarity/drugreflector/tree/27119b7ac963b142b59894c835223c726afc5fa4) takes an RNA change and asks which drugs might produce it. We averaged the two ranks, giving them equal weight. The forward screen uses cells that break down bone. The reverse query looks for a shift away from maturation in cells that form bone. This tests a possible warning.

**Only 31 of 79 drugs had an exact parent match to a model answer.** DrugReflector has no concentration input here. Its scores rank possible matches to an RNA direction, without indicating how much drug is needed. We kept the same matched pool for every rule.

| Rule | Lab passes in five | Unclear | Metabolic warnings | First pass | RNA passes in ten |
| --- | ---: | ---: | ---: | ---: | ---: |
| Combined | 0 | 1 | 2 | — | 0 |
| Forward | 0 | 0 | 2 | — | 0 |
| Reverse | 0 | 1 | 1 | — | 0 |
| Chemistry | 0 | 0 | 2 | — | 0 |
| Three neighbors | 0 | 0 | 1 | — | 0 |
| Combined with measured tissue | 0 | 1 | 1 | — | 0 |
| Combined with compressed tissue | 0 | 1 | 1 | — | 0 |
| Blank | 0 | 1 | 1 | — | 0 |
| Opposite | 0 | 1 | 1 | — | 0 |

The last column asks a separate question about measured RNA in 95 matched blood drugs. Five slots per block. A lab pass above means the model correctly identified a low formation warning. The two metabolic flags in our list are a different outcome. Two drugs tied at the fifth slot and the full structure key settled the order. Blank uses a zero RNA vector. Opposite asks for the reverse of the requested change.

With a quarter, half and all available training families, the combined list found 0, 0, 0 passes in five. Expanding to ten choices at full training gave 0 confirmed and 1 unclear. No method change earned a new test by the [predeclared rule](INVERSE_PLAN.md). The earlier results were known. These are retrospective comparisons.

## Where does the model lose the drug information?

Give the model two unlabeled responses and two drug names. Does it assign them correctly? We used the same 2,218 pairs from different chemical families at the same concentration in the same block. Guessing averages 50%. Matching a drug does not imply a useful treatment effect.

| Source of the RNA change | Correct matches | 95% interval |
| --- | ---: | ---: |
| DrugReflector on measured changes | 80.5% | 73.8% to 86.3% |
| CellGemma on generated tissue alone | 54.1% | 46.1% to 62.0% |
| Generated tissue and assay controls | 53.7% | 45.1% to 62.4% |
| Measured tissue and assay controls | 58.0% | 50.4% to 65.7% |
| Compressed tissue and assay controls | 55.1% | 46.3% to 63.7% |
| Calibrated RNA predictions | 57.0% | 48.6% to 65.1% |
| Original forward comparison | 59.5% | 51.2% to 67.4% |
| Lab repeats | 83.8% | 77.9% to 88.7% |

The reverse model recovered 80.5% of drug pairs from measured blood RNA. With the CellGemma predictions on the generated blood profile that fell to 53.7%. One predicted response, OSI-930, had too little sign variation to reach unit variance by scaling. We kept the limiting clipped vector as planned. None of the 95 drugs passed the three-donor rule.

Rows one to six use DrugReflector to assign names. The last two use the direct [RNA comparison](CALIBRATION.md) on exactly these pairs. Intervals keep predictions fixed, reweight whole chemical families 10,000 times and account for both members of each pair. They cannot capture new donors or changed laboratory methods.

**Pipeline check.** DrugReflector correctly matched 95.5% of different-family pairs across 24 LINCS profiles, falling to 11.3% after sign reversal. These profiles may overlap its training data. We use this only to check the direction and identifier mapping. The tissue query covered 948 of 978 input genes, the assay covered 794 and the LINCS table covered 976. Missing inputs were filled with zero. The blank control cannot be scaled to unit variance.

## What about other existing drugs?

In a separate [library](../repurpose/PROTOCOL.md), the first five by the reverse score alone were **baricitinib, clonidine, nintedanib, ruxolitinib, valproic acid**. The direct and compressed patterns put the same drug first. All five missed the earlier target RNA check. Baricitinib carried no flag in the paired growth table but missed the RNA requirement. See the [complete ranking with exposure and listing checks](inverse/review.csv). A previous listing, product match or approval in any country cannot establish current local availability or a benefit in this disease. A missing exposure limit is an open question.

## How to reproduce it

21 December 2026 · [Plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/acd15e5d8aeedd11d3eb21ff4526431afa160377) · [Frozen rankings](https://github.com/difflabai/osteoporosis-perturb-gan/commit/13545472b70f09fab23d3f33b59c6340d0900d83) · [Missing scores](inverse/coverage.csv) · [Selections and grades](inverse/graded.csv.gz) · [All comparisons](inverse/results.csv) · [Paired differences](inverse/paired.csv) · [RNA matching](inverse/recognition.csv) · [LINCS check](inverse/check.csv)

Use the [research environment](../requirements.txt) on CPU. Set LUNG, BONE and NEURON to the three project roots. Set LINCS to the [frozen public metadata](https://github.com/difflabai/copd-perturb-gan/blob/b9e6574a072ba5916f9ee1dea31da56c6ad2c517/research/treatment/lincs/REPLAY.md) directory. Use the [osteoclast inputs](RELEASE.md) for SOURCE and [formation inputs](FORMATION_REPLAY.md) for CACHE. Use the [assay inputs](CALIBRATION.md) for the matching command.

Set DR to the local directory containing the three [research checkpoints](https://doi.org/10.5281/zenodo.17437512) under the [publisher’s terms](https://github.com/Cellarity/drugreflector/blob/27119b7ac963b142b59894c835223c726afc5fa4/LICENSE.txt). This is a noncommercial comparison with an independent CPU reader. It verifies all three file hashes. Against the publisher’s implementation the top answer matched on 16 of 16 numerical tests, including eight with 167 landmarks missing. The maximum absolute difference in any raw output was below 0.000013.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B inverse_rank.py "$DR" "$SOURCE" "$CACHE" --check
python -B inverse_match.py "$DR" "$BLOOD_CACHE" --check
python -B inverse_eval.py --check
python -B inverse_coverage.py "$DR" --check
python -B -m unittest test_inverse
```
