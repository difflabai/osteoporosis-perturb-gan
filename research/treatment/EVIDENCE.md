# Full evidence and replay

[Current treatment decisions](README.md) · [Earlier research PRs](previous.csv)

**[Seek replication in a consecutive cohort](pharmacogenetics/share.md).** In [201 women treated with bisphosphonates](pharmacogenetics/README.md), a six-variant model ranked loss above gain in 78% of pairs in Belarus and 80% in Lithuania, with training in the other country. Smaller changes were absent. Predicted loss fractions missed by about 15 percentage points each way. The primary model including clinical features missed its prespecified cutoff. Osteoclast weights made it worse. Keep [these two questions for study teams](pharmacogenetics/clarification.md) separate from the replication request.

**Use [the trial-level hip change comparison](fractures/README.md) to judge fracture forecasts.** When both drugs were excluded from training, the density model got vertebral fracture effects in the right order about 82% of the time. It beat a constant on average error, but resampling and refitting all models widened the interval to include a tie. This cannot predict fractures in an individual from a spine scan. [Figure and discussion note](fractures/share.md)

**First [clarify the TUG-891 concentration](ffar4/clarification.md).** In five paired human cell samples, all five showed less erosion with treatment. The average fractional reduction was 39.2%. The labels, caption and methods give concentrations spanning a factor of 10,000. The [donor analysis](ffar4/README.md) cannot separate receptor activity from cell loss. [TUG-1197 and TUG-905](ffar4/ligands/README.md) could help distinguish FFAR4 from FFAR1. No new selective substitute was confirmed among 72 compounds with both assays.

**Use the [TPPU figure](ephx2/README.md) to check whether RNA is enough.** At 0.1 µM the median of eight RNA markers was 66% lower, with only about 5% fewer TRAP-positive cells in a mouse study. The longer CellGemma response got seven signs right when averaged over human profiles. A simple predicted decrease did better. [Ask the investigators](ephx2/share.md) about the suppression denominator and resorption.

**Distinguish the [genistein trial from the urine biomarker](genistein/README.md).** A randomized trial found higher bone density and more gastrointestinal problems. We found no prediction gain from adding urinary genistein to either model in 748 women across three survey cycles. The survey cannot test a particular treatment. The [genistein concentration check](genistein/model/README.md) also failed the short-run control tests across all three disease panels.

**Keep both formation and cell measurements.** [Eight compounds](morphology/README.md) exceeded control for ALP per DNA despite a low metabolic reading. All five compounds missing from the ALP chart had low MTS at least once. The model missed both mapped marker warnings. [Question for the investigators](morphology/share.md)

**Check sequencing depth before inferring [bisphosphonate response](bp_response/README.md).** In blood from 12 treated women, the osteoclast score ranked 31 of 35 pairs correctly. Median counts per cell ranked all 35. After matching cell quality, the score averaged 55%. This is a reason to [check processing with the investigators](bp_response/share.md). Sample quality can also reflect biology.

**Drop the generator score as a proxy for erosion.** In eight held-out donor predictions, the [separate fits](current_v17/SEPARATE.md) recovered the maturation contrast but made larger errors than the training mean. The [shared report](../../RESEARCH.md) now includes the fixed choices in two GPR35 and three FFAR4 comparisons. [Replay those tables](export_rounds.py) with `python -B research/treatment/export_rounds.py` from the project root. Across [19,482 genes](current_v17/FULL_RNA.md), separate fits also missed the best simple baseline on held maturation differences.

**Use native GIP to study how long a change in bone turnover lasts.** [Randomized crossover studies](gip/README.md) found a short-lived change in a marker of resorption. One study measured an intact hormone peak roughly 180 times below the nominal exposure used in cultured osteoclasts. Any proposed substitute must retain function at plausible exposure while preserving viable cells and bone formation. Among 14 small-molecule predictions, no RNA rule recovered enough controls to nominate a substitute. Fracture prevention remains untested.

**Deprioritize losartan and EXP3174.** The active metabolite lost its 1 nM RNA signal under the full [8,192-token allowance](length/README.md). The same rule missed two functional controls. In a [prespecified comparison in people](bone_exposure/README.md), the adjusted difference in femoral-neck density for losartan versus lisinopril was −0.011 g/cm² (95% interval −0.029 to +0.007). That misses the +0.020 research threshold. The survey cannot establish benefit, harm or a change in fracture risk.

## What changed after inference

A [separate Src screen](https://github.com/difflabai/alz-perturb-gan/tree/6b0d4e5/research/treatment/kinases) ranked dasatinib first. In a [randomized trial of dasatinib plus quercetin](senolytics/README.md), high p16 improved predictions of radius density change. It did worse at the hip, spine and for resorption at 20 weeks. The radius signal depends partly on values that differ between public figures. We reproduced the reported high-p16 median difference and drafted [three questions about the data](senolytics/clarification.md). This is a replication question. It does not justify choosing patients for the combination.

In [a matched 100 nM drug test](bisphosphonate/README.md), CellGemma ranked alendronate second and risedronate seventh of 14 for their own measured responses. Neither beat zero change on squared error. An apparent similarity between the two measured responses disappeared when they used separate untreated arrays. These contrasts are too unstable to nominate a substitute.

[Longer CellGemma responses](length/README.md) preserved the original 320-token prefixes, but 1 nM EXP3174 cleared the noise threshold only three times out of six. The original table below uses 320 tokens. No exposure met the full rule after extension.

We checked [GPR35 and an independent set of drug measurements](gpr35/README.md) for another route to reducing resorption. The receptor transcript was present in all 16 mature samples across the first two datasets. The five model-selected agonists in a potency study belonged to one chemical cluster. A similarity rule tied the model and both missed the two high single-point signals in a wider library. Published human osteoclast changes also involved cell loss. No compound clears the exposure and viability requirements.

The [new Unified v17 fits](current_v17/README.md) captured at most one ten-thousandth of the measured difference between the two maturation stages. We tested the original RNA rule again with two alternative references. Neither recovered the resorption controls. Exact dose retrieval was 0/6 for EXP3174 at 1 nM and 6/6 for both controls. Drug recognition gave little guidance on functional effects.

We ran Google CellGemma on two mature osteoclast profiles, then compared the decoded changes with two measured maturation contrasts and the direction learned by 24 saved networks. Losartan and EXP3174 looked strongest at nominal 1 µM. After seeing that panel we [specified an exposure check](exposure/design.md) using the same scoring rule across doses and positive controls. We required six of six positive batches on all three references and at least four exceeding the blank gap. A miss on either functional control disqualifies the score for allocating an assay.

| Exposure | Positive on all three | Above all three blank gaps | Interpretation |
| --- | ---: | ---: | --- |
| Losartan, 1 µM | 6/6 | 4/6 | Original signal |
| EXP3174, 1 µM | 6/6 | 4/6 | Original signal |
| Losartan, 7 nM | 4/6 | 3/6 | Miss |
| EXP3174, 1 nM | 6/6 | 4/6 | RNA criterion met |
| Losartan, 1 nM | 4/6 | 3/6 | Dose comparison |
| EXP3174, 7 nM | 5/6 | 3/6 | Dose comparison |
| Raloxifene, 29 nM | 3/6 | 1/6 | Missed control |
| Zoledronic acid, 173 nM | 2/6 | 2/6 | Missed control |

**The model did not resolve the metabolite dose.** In five of six matches the closest response to 1 nM EXP3174 was its 7 nM response, and the sixth was losartan. The correct exposure matched in 25/36 active predictions on the initial panel and 19/36 in the follow-up. All 96 generations, including 24 blanks, hit the token cap. These are partial RNA predictions. [Initial panel including telmisartan and pravastatin](summary.csv) · [Follow-up](exposure/summary.csv) · [Exposure matches](exposure/matches.csv) · [Raw follow-up](exposure/draws/)

## Why these concentrations

The [losartan label, section 12.3](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=9f1c20aa-2028-412d-e053-2995a90a1368) reports adult mean peak plasma concentrations after seven days at 50 mg daily. Multiplying 224 and 212 ng/mL by plasma free fractions of 1.3% and 0.2%, then converting with the respective parent and metabolite molar masses of 422.9 and 436.9 g/mol, gives about 6.9 and 0.97 nM. These peaks need not coincide. Free concentration in bone, duration of exposure and binding in culture remain unknown. A prompt at a nominal concentration cannot establish any of them.

The positive controls are anchored to mean concentrations that halved resorbed bone area in one human osteoclast assay. The study reported three independent dose-response curves without establishing three different biological donors. Blocking mature-cell resorption and reversing an RNA maturation profile are different effects. [Functional assay, Fig. 5](https://doi.org/10.1186/1479-5876-2-6) · [Prior transfer test](https://github.com/difflabai/osteoporosis-perturb-gan/pull/2)

## Criteria for reconsidering the angiotensin receptor blockers

Keep **direct resorbed area** as the deciding endpoint. First establish the response to vehicle and both functional controls across independent human donors. The [FFAR4 comparison](ffar4/README.md) has priority. Reconsider EXP3174, its parent and telmisartan only with verified free exposure and direct functional measurements. Require a reproducible reduction in area without loss of viable mature cells or impaired bone formation. Drop a finding confined to excessive exposure or explained by cell loss. The [earlier losartan rank reversal](../../STATUS.md#drug-selection) and [randomized telmisartan safety counts](https://github.com/difflabai/osteoporosis-perturb-gan/pull/23) give no basis for a fracture-prevention claim.

## Inputs

We used the mean of eight day-9 samples in [GSE246769](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE246769) and eight OC-like samples in [GSE225974](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE225974). These supply the mature sides of the two measured [reference contrasts](../../results/inference_drug_panel/signatures.csv). They are not independent validations of drug response. For the learned contrast we reloaded the [24 maturation checkpoints](../../results/long_training/maturation/), eight leave-one-donor-out fits with three seeds each, at 20,000 steps. We predicted day 9 minus day 0, averaged seeds within fold and retained genes covered in at least six folds. The code checks agreement with the archived 483-gene network contrast. The optional exporter takes the directory of the two prepared GEO studies as its argument.

## How to read the scores

This was a retrospective check of specific compounds. Existing results influenced panel selection. There were no new biological observations. The earlier [study protocol](../PROTOCOL.md) still governs a future test on unseen outcomes.

* Run [Google CellGemma E4B](https://huggingface.co/google/cellgemma-e4b/tree/6212145e0131d3744171739ea5232afc6aaa7c76) in bfloat16 with its Tahoe drug prompt and expression decoder. Each input is an average expression profile outside the model's original perturbation setting. Rank the top 1,000 expressed genes in the source and in the source shifted by the Tahoe mean. Supply the name, SMILES and nominal µM in [the panel](panel.json). Chemical identifiers refer to the structures submitted. A parent structure does not reproduce a formulation, tissue distribution or metabolism.
* Each batch uses one profile and one sampling seed (61, 127 or 293), rotating positions. Two identical synthetic blanks specify “none”, empty SMILES and zero concentration. They estimate how much the model varies when asked the same question twice. They are not biological vehicle controls. Truncate at 320 generated tokens, discarding the last word if it could be incomplete. Capping changes both gene coverage and the length features used by the decoder. Treat capped sequences as prefixes.
* Decode the signed genes into expression residuals relative to the shared mean. Project onto the negative of each reference vector scaled to unit length on available genes. Subtract the two blanks’ mean projection within that batch. Positive means movement opposite the reference relative to these prompts. The **blank gap** is the absolute difference between the two blank projections. Count a batch only when the change exceeds that gap on every reference. This is a descriptive noise check with two blanks. It gives neither a significance test nor a probability of benefit.
* Separately ask whether a response identifies its exposure. Center each active panel by subtracting its across-exposure mean vector. Match each centered response to the closest mean response from the other two seeds for that profile by cosine similarity, counting ties as misses. Similarity can reflect compound names, structure, concentration and generation artifacts. It does not establish accuracy.
* [Raw generations](draws/) · [Decoder projections](scores.csv) · [Paired changes](paired.csv) · [Medians and counts](summary.csv) · [Exposure matches](matches.csv) · [Disease model code](targets.py)

## Replay

From this directory, use Python 3.11 in a separate environment. The CPU check needs only the pinned Tahoe decoder files from Hugging Face and the files in this repository. It rebuilds the prompt digests, runs the saved local models, decodes the cached generations and compares all numerical tables. The recorded run used PyTorch 2.14.1+cu130 and RTX A6000 GPUs. Hugging Face access to the model is needed on a cold cache.

```sh
python -m pip install -r requirements.txt
python -B score.py --check
python -B score.py --panel exposure --check
```

To generate again, work in a copy of this directory with the relevant `draws/` directory moved aside. Run `python -B generate.py . exposure` on a suitable GPU and repeat scoring without `--check`. Existing batches are reused after checking their configuration. Exact sampled strings can vary with the software and GPU. The [profile exporter](profiles.py) is optional. The input profiles are included.

## Earlier attempts

The [index of 119 earlier research PRs](previous.csv) links to the report at each archived head commit as well as the original review. The branch snapshot is from 11 December 2026. This PR starts from `main`. Its inputs include earlier data, findings and hypotheses. Use the number of participants, trials or independent measurements as appropriate. Each can appear in multiple reports.

### Where the evidence overlaps

| Current question | Earlier reports | What overlaps |
|---|---|---|
| [Density and vertebral fracture forecasts](fractures/README.md) | [#7](https://github.com/difflabai/osteoporosis-perturb-gan/pull/7) [#21](https://github.com/difflabai/osteoporosis-perturb-gan/pull/21) [#71](https://github.com/difflabai/osteoporosis-perturb-gan/pull/71) | The earlier reports used ARCH, FRAME or ACTIVE. Trial extensions and new endpoints cannot replicate their randomized groups. |
| [Smaller trial checks](fractures/TRIALS.md) | [#19](https://github.com/difflabai/osteoporosis-perturb-gan/pull/19) | The clodronate program has been examined before. The follow-up table separates trial, endpoint, effect measure and any approximation. |
| [Erosion in human osteoclasts](ffar4/README.md) | [#2](https://github.com/difflabai/osteoporosis-perturb-gan/pull/2) [#47](https://github.com/difflabai/osteoporosis-perturb-gan/pull/47) | The earlier experiments used measured pit areas or the Price study. PR 47 already discussed the same four-probe source used in the [10 µM comparison](ffar4/model/README.md). Its results were available during development. Treat this ranking as retrospective. |

This is a guide to the main overlaps. A shared citation can supply background only. Different citations can also describe the same participants. Use the study methods and source identifiers before combining evidence.
