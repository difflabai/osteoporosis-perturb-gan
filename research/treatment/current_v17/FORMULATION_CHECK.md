# Would the new search have kept zoledronic acid?

**No. Zoledronic acid fell from third to fourth for two places.** The new ranking kept neither drug with a favorable result on the selected fracture test. Picking the two biggest trials found both, including one drug with a serious harm concern.

![Zoledronic acid ranked 4 of 4 with ParticleGAN v17 and 3 with v21. Of the five main methods, only trial size picked it.](../../../docs/formulation-check.svg)

**What we’d do.** Keep zoledronic acid in the comparison. [Three trials at two years](MATCHED_EVIDENCE.md) matched on treatment and spine imaging are more useful than either gene ranking. Check fractures that cause pain or limit activity, hip fractures and serious harms separately.

## What did the two picks show?

Phylloquinone had no clear result. Risedronate missed the test in [the selected trial](https://clinicaltrials.gov/study/NCT00619957?tab=results). [Another result](PREFERENCES.md) favored it. Our old list included odanacatib, which passed the fracture test but [raised a stroke concern](RANK_TRANSFER.md).

The original four-drug panel had only one usable comparison within a drug family and one across families. One change can flip the entire result. The additional trials matched on timing are a separate check and do not increase that count.

## Did matching the Alzheimer’s settings help?

We used [ParticleGAN 0.19.1](RELEASE.md) for both runs. **v17 and v21 are settings inside the same release.** ParticleGAN estimated the gene pattern in tissue. We asked Google’s [CellGemma](SECOND_GENE.md) how each drug might change it. We ranked drugs higher when the prediction pointed away from the disease pattern. This could also reward undoing a useful response to damage.

For the first two controls we used the observed tissue directly or after reducing it to fewer dimensions. Both still use CellGemma. The last row uses only the size of the selected trial. That rule favors medicines that are already well studied. It cannot find a drug without a trial.

| Starting point | Picks in order | Favorable | Missed test | Unclear | Flagged |
| --- | --- | ---: | ---: | ---: | ---: |
| ParticleGAN v17 | phylloquinone, risedronate | 0 | 1 | 1 | 0 |
| ParticleGAN v21 | phylloquinone, odanacatib | 1 | 0 | 1 | 1 |
| Measured tissue | odanacatib, phylloquinone | 1 | 0 | 1 | 1 |
| Compressed tissue | phylloquinone, odanacatib | 1 | 0 | 1 | 1 |
| Trial size | odanacatib, zoledronic acid | 2 | 0 | 0 | 1 |

We used [one result per medicine](preferences/parents.csv) from its largest eligible trial, with the updated checks. A miss means the selected result did not clear our test. **Flagged** means we found a concern to check, including more people leaving because of adverse events. A flag can overlap a favorable result. We assigned these flags ourselves. They say nothing about a regulator’s review status.

**Changing the question and the score separately.** Changing the question alone replaced odanacatib with risedronate. Changing only the profile used for scoring kept the old list. Using the first gene alone left zoledronic acid fourth. Subtracting the response in reference tissue moved it to second. We already knew the outcomes, so we kept the original scoring rule.

**Blood pressure medicines.** Two of 15 choices switched. The comparison of chlorthalidone with lisinopril still favors lisinopril. Amlodipine still beat valsartan and hydrochlorothiazide on the model score. The measured differences in hip density went the other way. Whether fewer people had fractures remains unclear. We kept the [original prediction and patient comparison](BLOOD_PRESSURE.md) in place.

## How strong is the comparison?

These trials were already known. We saved the [plan](https://github.com/difflabai/osteoporosis-perturb-gan/tree/50c3d028ad2bfa6784c6868c3216de9dd1af3173/research/treatment/current_v17/FORMULATION_CHECK_PLAN.md) before training and the [predictions](https://github.com/difflabai/osteoporosis-perturb-gan/tree/95a93fefd9a501d8b169068fd98d7bf260284925/research/treatment/current_v17/formulation_check) before joining outcomes. No result passed the [decision rule](FORMULATION_CHECK_PLAN.md) for a distinct advantage over both the measured data and the simpler choices.

| Input | Favorable originally | After checks | Favorable in two or more trials | Correct across families | Within a family |
| --- | ---: | ---: | ---: | ---: | ---: |
| ParticleGAN v17 | 0 | 0 | 0 | 0/1 | 0/1 |
| ParticleGAN v21 | 1 | 1 | 0 | 1/1 | 1/1 |
| Measured tissue | 1 | 1 | 0 | 1/1 | 1/1 |
| Compressed tissue | 1 | 1 | 0 | 1/1 | 0/1 |
| Trial size | 2 | 2 | 0 | 1/1 | 1/1 |
| Only the question changed | 0 | 0 | 0 | 0/1 | 0/1 |
| Only the scoring changed | 1 | 1 | 0 | 1/1 | 1/1 |

Each of the first three result columns counts drugs among 2 picks. The last two columns compare all pairs where one drug passed and one missed the selected test. They share drugs and trials. Only one of the three checks leaving a family out still had an informative comparison across families.

[All rankings](formulation_check/ranks.csv) · [All shortlists](formulation_check/summary.csv) · [Family checks](formulation_check/drop_family.csv) · [Blood pressure choices](formulation_check/choices.csv)

## Did the tissue estimates improve?

We refit six models of bone breakdown for the drug screen. In the two 1,000-gene lists, 9 genes changed membership in each and 919 and 921 positions changed. For the blood pressure study we also fit ten models of bone formation. We averaged the opposing scores from formation and breakdown using their shared genes. The corresponding membership changes were 6 and 5 in formation and 9 and 13 in breakdown. All 19 new questions, including blanks, gave the same recorded predictions on repeat. These questions used drug names and structures at a nominal 1 µM. We subtracted the blank, used the first two prediction positions and balanced increases and decreases. A prompt concentration is no evidence of exposure in people.

| Tissue | Setting | 750 steps | 1,500 | 3,000 | Measured average |
| --- | --- | ---: | ---: | ---: | ---: |
| Breakdown | v17 | 3.540 | 3.532 | 3.533 | 3.296 |
| Breakdown | v21 | 3.470 | 3.440 | 3.475 | 3.296 |
| Formation | v17 | 0.794 | 0.781 | 0.788 | 0.666 |
| Formation | v21 | 0.811 | 0.799 | 0.818 | 0.666 |

Lower means closer to the difference observed in the held-out donors. We averaged predictions from two starts before measuring distance, then averaged distances over held groups. Only compare errors for the same tissue. **The training donors’ average was closer than either model at 3,000 steps.** Extra runs do not add people.

[Donors and distances](formulation_check/held.csv) · [Training curves](formulation_check/curve.csv) · [Question changes](formulation_check/prompts.csv) · [Repeat checks](formulation_check/diagnostics.csv)

## Repeat the checks

Use the [release environment](RELEASE.md) from this directory. Replay the saved predictions offline.

```sh
python -B formulation_infer.py --saved
python -B formulation_rank.py --check
python -B formulation_eval.py --check
python -B -m unittest test_formulation_check
```

To verify the saved fits and rerun CellGemma use the original bone data and formation cache as `$SOURCE` and `$CACHE`, a local copy of [the same CellGemma weights](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) as `$GEMMA` and the released 0.19.1 wheel as `$WHEEL`. Retain the original training partitions. Access to the model and source data is separate from the public aggregate results.

```sh
python -B formulation_profiles.py "$SOURCE" "$CACHE" --wheel "$WHEEL" --check
python -B formulation_infer.py "$GEMMA" --wheel "$WHEEL" --prepare --check
python -B formulation_infer.py "$GEMMA" --wheel "$WHEEL" --check
```
