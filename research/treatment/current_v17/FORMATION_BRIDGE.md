# We found a warning that the combined model missed

**AGK2 came first out of 37 when we compared drugs directly with cells that form bone.** It had been 34th when we used cells that break down bone. The result points to a lab check worth keeping. It gives us no reason to use AGK2 to treat osteoporosis.

Our main test changed which cells Google’s CellGemma saw. **It still missed both warnings in five picks.** Measured cells and a simple compression each found the same AGK2 result as ParticleGAN in the direct comparison.

![AGK2 went from 34th to first with formation. Adding CellGemma placed it 12th. The main test placed it 28th and Scriptaid 33rd.](../../../docs/bridge.svg)

## What happened in the cells?

We asked which drugs to check for interference with bone formation before spending more time on them. In a [published human cell study](https://doi.org/10.1038/s41598-018-34511-7), we looked for low activity of alkaline phosphatase (ALP) per unit of DNA after 14 days. We counted an alert only if the upper reading from the figure was at most 70% of control. We checked cell metabolism separately at the start and day 14. Neither measure tells us whether a patient’s bones get stronger or fracture less often.

| Compound | Test concentration | Formation marker | Metabolic reading at day 14 | Drug RNA used at first |
| --- | ---: | ---: | ---: | --- |
| AGK2 | 3.5 µM | 63% | 137% | 23 cell lines at about 3.33 µM |
| Scriptaid | 7 µM | 64% | 101% | 2 lines at about 3.33 µM |
| 4-iodo-SAHA | 1 µM | 56% | 131% | No matching profile |

Values are percentages of control estimated from [figures in the supplement](https://pmc-oa-opendata.s3.amazonaws.com/PMC6215020.1/41598_2018_34511_MOESM1_ESM.pdf#page=8). Experimental concentrations are separate from human exposure. We have no matching product exposure for these three. The first two came from different chemical families. The third warning is part of the larger 79-drug comparison.

## Where the signal disappeared

* **Change only the cell input to CellGemma.** We kept the original tissue score based on denosumab. Using formation instead of breakdown gave the same five drugs on the shared gene panel. Pyroxamide, 5-azacytidine, bromosporine, GSK-J4 and UNC0321 all missed the low-formation test. **Bromosporine had a separate warning** with metabolic activity at 65% on day 14. None of the three training sizes found a formation warning even in ten picks. The original 37-drug pool had two warnings, two uncertain readings and six metabolic flags. [Choices](formation_bridge/choices.csv) · [What changed](formation_bridge/overlap.csv)
* **Compare drug RNA directly against formation.** We looked for an RNA change in the opposite direction across 947 genes. This put AGK2 first and Scriptaid 32nd. Averaging this ranking with the CellGemma and chemistry ranking moved them to 12th and 28th. Using just two formation markers also missed both in five. The [older four-gene score](../wider_tests/README.md) caught both, then lost both when we removed CTSK.
* **Include drugs without a matching RNA profile.** With formation as the input to CellGemma, the chemistry and model ranking put 4-iodo-SAHA 29th, Scriptaid 30th and AGK2 70th of 79. Five readings in this larger study remained unresolved. [Every warning rank](formation_bridge/warnings.csv)

We trained on 18, 36 and 72 drugs from the [other lab](https://doi.org/10.1186/s13287-018-1068-x), excluding relatives of test drugs. We also kept stricter identity checks. With all training drugs the main rule scored 0.049 in average precision, chemistry 0.047. The paired 95% interval for the difference ran from −0.019 to +0.024 across 8,728 informative draws out of 10,000. The two known warnings cannot meet our minimum of five for a decision. [Results](formation_bridge/results.csv) · [Paired intervals](formation_bridge/intervals.csv) · [Decision](formation_bridge/decision.csv)

## Is AGK2 a reliable warning?

**Across genes, yes in this data. Across individual cell lines, no.** We made these extra checks after seeing the result.

* AGK2 stayed first across all 947 single-gene omissions. Dropping each of 23 cell lines in turn kept it in the first three. Only three lines put it in the first five on their own against the remaining drug averages. [Gene checks](formation_bridge/checks/genes.csv.gz) · [Cell checks](formation_bridge/checks/lines.csv.gz)
* The original comparison used a 3 µM reference from the training study. We recovered [actual concentrations](../cell_checks/doses.csv) for 18 of 79 test drugs. Only seven had RNA within twofold and four within a factor of 1.25. Of the main five picks, only UNC0321 had a reported level here. Its nearest RNA measurement was about 111 times the experimental level. Missing levels stay unknown. [All 79 drugs](formation_bridge/checks/levels.csv)
* When we matched each drug to its own level and held the other 36 scores fixed, AGK2 moved to third. Six lines switched from records labeled 3.33 to 3.33333 µM. Treating those labels as equivalent and recomputing the comparison put it first. Scriptaid remained outside the first five using eight lines at 10 µM.
* Only two lines covered both warnings and at least five drugs. With all drugs compared within the **same** line, AGK2 ranked third of 22 in MCF10A. In A549 it ranked seventh of 26 or 16th when we grouped the nearly equal amounts. Scriptaid missed in both. These are reference cells. Their number adds no independent bone donors. [Compare like with like](formation_bridge/checks/precision.csv)

We would keep AGK2 as a check on a future ranking. To guide a drug choice we need a repeated functional signal in independent human bone-forming cells with measured drug exposure and cell health, followed by evidence on fractures, mobility and harms.

## Verify the results

[Plan](FORMATION_BRIDGE_PLAN.md) · [Fixed rankings before grading](https://github.com/difflabai/osteoporosis-perturb-gan/commit/2b86bf46a6b93973c14256e78f90b281b1b7fe3d) · [Extra checks](FORMATION_BRIDGE_CHECKS.md) · [Source studies](../morphology/INPUTS.md)

We used the [formation models](FORMATION_REPLAY.md) trained on 20 donors across five overlapping splits, the measured changes and an eight-coordinate reconstruction. ParticleGAN 0.19.0 supplied two seeds per split at 3,000 steps. On a common set of 13,241 genes we sent the [same 151 drugs and a blank](formation_bridge/prompts.csv.gz) through four inputs per cell type. We verified the original blank and all 152 drug prefixes. The formation prompt shared 979 of 1,000 genes with the measured version and 433 with the breakdown version. Among the 79 test drugs the median similarity between the two CellGemma responses using ParticleGAN was near zero. The change in model input was substantial even though the main five picks stayed the same. [Gene overlap](formation_bridge/input_genes.csv) · [Model features](formation_bridge/features.csv.gz)

Use the [project environment](README.md), `RAW` from [the formation study](FORMATION_REPLAY.md), `WIDE` from [the RNA extraction](../wider_tests/REPLAY.md) and the pinned [Google model](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) in `GEMMA`. Run from this directory.

```sh
export PYTHONPATH=..:../trial_effects
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
python -B formation_bridge.py "$GEMMA" --root "$RAW" --check
python -B formation_bridge_rank.py --check
python -B formation_bridge_eval.py --check
python -B formation_bridge_checks.py "$WIDE" --check
python -B formation_bridge_precision.py "$WIDE" --check
python -B -m unittest test_formation_bridge
```

To rerun predictions on the recorded GPU, add `--cache` followed by a fresh directory to the first command. An interrupted run can reuse its cache. The other checks use saved predictions.
