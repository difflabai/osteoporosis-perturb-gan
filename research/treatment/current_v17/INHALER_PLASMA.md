# Does the way we write a number change which inhaler we pick?

**Writing the same amount two ways changed our warning.** We would drop the drug-specific flag. The hip scan result still warrants a closer look at longer follow-up.

We kept the three medicines, their chemical structures, the tissue, the units and the concentration exactly the same. We wrote one thousandth as a decimal, then as a power of ten. Both entries mean **one nanomolar**.

| What we typed | Which drug was flagged for a bone check? |
| --- | --- |
| `0.001 uM` | Budesonide |
| `1e-3 uM` | Fluticasone furoate |

The [scores](inhaler_plasma/fixed.csv) for two of the three drugs changed sign. We ranked the lowest average of the bone formation and breakdown scores first for review. Every prediction repeated exactly. We can reproduce the error. This is a flag our research code assigned. It says nothing about whether a regulator is reviewing the medicine.

Using more precise arithmetic [didn’t fix the dose comparison](PRECISION.md). The same drug still changed rank.

## Would using measured blood levels help?

**No.** We used [reported total blood peaks](inhaler_bone/exposure.csv), rounded to three significant digits. They came from different studies. They give us a realistic range of numbers to test. They cannot tell us the active concentration inside bone. We kept each blood value fixed while changing its notation.

| Inhaler input | Peak in nM | Decimal in µM | Scientific in µM |
| --- | ---: | ---: | ---: |
| Budesonide | 1.47 | 0.00147 | 1.47e-3 |
| Fluticasone furoate | 0.0245 | 0.0000245 | 2.45e-5 |
| Fluticasone propionate, 250 µg | 0.106 | 0.000106 | 1.06e-4 |
| Fluticasone propionate, 500 µg | 0.168 | 0.000168 | 1.68e-4 |

We compared one strength of fluticasone propionate at a time. Seven equivalent chemical strings per drug give 7 × 7 × 7 = 343 ways to enter the same three medicines. Within each comparison we changed only the way the numbers were written.

| Propionate strength | Pick changed | Same pick |
| --- | ---: | ---: |
| 250 µg | 226 of 343 | 117 |
| 500 µg | 227 of 343 | 116 |

With the original chemical descriptions, both strengths switched from **budesonide to fluticasone furoate**. Averaging scores over the seven descriptions put fluticasone furoate first for review both ways. The individual predictions still moved. [All choices](inhaler_plasma/frequency.csv) · [Matched switches](inhaler_plasma/winner_changes.csv)

The [paired check](inhaler_plasma/paired.csv) includes seven strings each for the three budesonide specifications, one furoate strength and two propionate strengths. We reused the total budesonide peak for each form as a sensitivity test. The individual concentrations are unknown. In 19 of 42 cases, entering the same blood level differently moved the score more than moving from 1 µM to the blood level in decimal notation. In 12 cases the sign changed. These are repeated tests on three drugs. They add no patients. [Summary](inhaler_plasma/variation.csv)

## What failed?

The [ParticleGAN tissue profile](RELEASE.md) stayed fixed while the input to [CellGemma](https://huggingface.co/google/cellgemma-e4b) changed. That isolates sensitivity in how we turn the text into a prediction and a rank. It does not establish which part of the model or scoring code causes it. Enforcing one format would make runs consistent without demonstrating that the predictions track exposure.

[What happened in people](INHALER_BONE.md) · [How the scores work](INHALER_MATCH.md) · [Plan](https://github.com/difflabai/osteoporosis-perturb-gan/commit/788f36a3f512d63a3009091003fd8cbe8af39359) · [Locked results](https://github.com/difflabai/osteoporosis-perturb-gan/commit/50d47d77332ccaa37fc2f6c3773e3e73c235bb6a)

## Check our work

Use the environment in [the release audit](RELEASE.md) and the same model snapshot from [the spelling test](INHALER_TEXT_PLAN.md). From this directory, check the saved run with these commands.

```sh
python inhaler_plasma_infer.py --check
python inhaler_plasma_eval.py --check
python -m unittest -q test_inhaler_plasma
```

For fresh inference, run `python inhaler_plasma_infer.py "$MODEL" --wheel "$WHEEL" --check` with a local model snapshot and the locked ParticleGAN 0.19.1 wheel. Compare [inputs](inhaler_plasma/panel.csv), [run checksums](inhaler_plasma/predictions.json) and [scores](inhaler_plasma/values.csv).
