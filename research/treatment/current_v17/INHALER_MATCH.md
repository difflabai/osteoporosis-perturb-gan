# How much did ParticleGAN add to the inhaler comparison?

**It did not give us a more reliable bone warning.** The measured and compressed profiles picked the same drug. Which structure we entered made a bigger difference than changing the model.

**Writing the same amount two ways changed our warning.** We would drop the drug-specific flag. The hip scan result still warrants a closer look at longer follow-up. [See both entries side by side](INHALER_PLASMA.md)

[Back to our result](INHALER_BONE.md) · [Compare clinical trials](INHALER_TRIALS.md)

## Where did the ranking come from?

We asked ParticleGAN to represent bone formation and breakdown separately and [CellGemma](https://huggingface.co/google/cellgemma-e4b) to predict a drug response. We subtracted the answer for a blank and compared the two signed gene predictions with the tissue pattern. These [scores](inhaler_bone/scores.csv) have no clinical units. The models never saw a person’s outcome here. The researchers knew the published reports. The primary pick came from the usual ChEMBL structure and name at 1 µM.

| Drug | Formation | Reduced breakdown | Average, smaller gets reviewed |
| --- | ---: | ---: | ---: |
| Budesonide | −0.00228 | +0.00298 | **+0.00035** |
| Fluticasone furoate | −0.00938 | +0.02167 | +0.00615 |
| Fluticasone propionate | +0.00152 | +0.03368 | +0.01760 |

We kept the same signs as in the two earlier cell profiles. Budesonide's score rose to +0.01904 or +0.01892 when we entered one fully specified form at a time. **Both switched the review to fluticasone furoate.** The switch held at 1 nM and with the name removed. At 1 µM, averaging the scores of both forms across every independent rewrite gave budesonide only 196 of 2,401 first places. These are hypothetical model inputs. The screen does not calibrate how much density anyone lost. A “pass” in [the recorded round](../../rounds/2026-12-21-inhaler-bone/round.json) means the original choice met the hip flag by point estimate. It cannot establish a drug harm.

For the [spelling test](INHALER_TEXT_PLAN.md), each string had to encode the same structure and stereochemistry and have the same token count as its original. We also checked two distinct [forms of budesonide](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=715433dc-cb2b-43ea-b6df-c5b4177adc6c). We kept each separate from the original partly specified molecule. The frequency of a choice in these [fixed comparisons](inhaler_text/frequency.csv) describes the model’s sensitivity. It tells us nothing about how often patients benefit or experience a fracture.

### Are these realistic amounts?

A 1 µM input is roughly **680 to 41,000 times** the reported or modeled total plasma peaks. The [exposure table](inhaler_bone/exposure.csv) converts [budesonide](https://www.fda.gov/media/197260/download#page=32) 631 pg/mL to 1.47 nM, [furoate](https://pdf.hres.ca/dpd_pm/00047899.PDF#page=29) 13.2 pg/mL to 0.0245 nM and [propionate](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2014/021077Orig1s051.pdf#page=39) 53 or 84 pg/mL to 0.106 or 0.168 nM. These come from different COPD studies. The budesonide value was measured on triple therapy, the furoate one estimated on triple therapy and the propionate values measured with the steroid alone. The two principal [budesonide metabolites](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=715433dc-cb2b-43ea-b6df-c5b4177adc6c) have much lower corticosteroid activity. The furoate and propionate reports above also describe less active metabolites. We used the parent drugs. Plasma peaks are not free drug levels in bone or airways. A [follow-up test](INHALER_PLASMA_PLAN.md) checks how the model reads these numbers.

## Check the work

[Plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/6bae5a7a3fe0345cee441d79e17ac393b3f4e389) · [Ranking code](https://github.com/difflabai/osteoporosis-perturb-gan/commit/d3280df3c53592a02635f531a7b6cd674582f222) · [Frozen choices](https://github.com/difflabai/osteoporosis-perturb-gan/commit/3be118234a29b5cf87b1e554ab39e8ece3152cf6) · [Clinical comparison](https://github.com/difflabai/osteoporosis-perturb-gan/commit/b33b9730ba917ea383908a3f799b898ceecf5a6a) · [Spelling results](https://github.com/difflabai/osteoporosis-perturb-gan/commit/4570368150490db8b555398badcccbaa6c095f51)

* We used the [ParticleGAN 0.19.1 replay](RELEASE.md) of the original profiles. For each of two bone cell types we evaluated 20 drug prompts and a blank in four contexts. The spelling check added 35 drug prompts and a blank per generated profile, including the original descriptions. Each prompt ran twice. [Study inputs](inhaler_bone/panel.csv) · [Model results](inhaler_bone/ranking.csv) · [Controls](inhaler_bone/sensitivity.csv) · [Changes one at a time](inhaler_text/changing_one.csv).
* [Trial flow and incomplete follow-up](inhaler_bone/safety.csv) · [Patient counts](inhaler_bone/people.csv) · [Differences per 100](inhaler_bone/risks.csv). We calculated descriptive 95% intervals for raw proportions with the Newcombe method using two Wilson intervals. These ignore differences in follow-up and multiple testing. Use the published analyses for rates and time to death. A risk difference can change with missing outcomes.
* Use the [project environment](RELEASE.md) in this directory. Keep `LUNG` pointing to the COPD checkout and `BONE` to this checkout. These checks use saved data without loading model weights.

```sh
export PYTHONPATH=..:../trial_effects
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for stage in bone_panel bone_infer bone_rank bone_trial bone_eval text_infer text_eval
do
    python -B "inhaler_$stage.py" --check || exit 1
done
python -B -m unittest test_inhaler_bone
```

For a full replay, save the [19 public records](inhaler_sources.json) under the specified names in `DATA`. We pin the retrieved bytes and use Poppler to read PDFs. Newer registry snapshots can differ. Use the pinned CellGemma snapshot in `GEMMA` and ParticleGAN wheel in `W`.

```sh
python -B inhaler_bone_trial.py "$DATA" --check
python -B inhaler_bone_infer.py "$GEMMA" --wheel "$W" --check
python -B inhaler_text_infer.py "$GEMMA" --wheel "$W" --check
```
