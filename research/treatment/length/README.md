# Extending the predictions removed the remaining losartan signal

**No exposure qualified.** All 48 CellGemma sequences preserved their original prefixes when allowed up to 8,192 tokens. The rule required six of six positive batches across the three references, four of six exceeding each blank gap, and successful recognition of both functional controls by the same rule. At 1 nM the losartan metabolite EXP3174 went from four qualifying gaps to three. Both controls still failed.

| Exposure | Positive at 320 tokens | Positive at 8,192 | Above all gaps at 320 | Above all gaps at 8,192 | Matched correct drug and concentration at 8,192 |
| --- | ---: | ---: | ---: | ---: | ---: |
| EXP3174, 1 nM | 6 | 6 | 4 | 3 | 3 |
| EXP3174, 7 nM | 5 | 4 | 3 | 2 | 3 |
| Losartan, 1 nM | 4 | 5 | 3 | 3 | 5 |
| Losartan, 7 nM | 4 | 4 | 3 | 3 | 1 |
| Raloxifene, 29 nM | 3 | 2 | 1 | 1 | 0 |
| Zoledronic acid, 173 nM | 2 | 2 | 2 | 0 | 4 |

Each column is out of six prompt and seed combinations. They add no biological donors. Replacing the original network with either the direct training contrast or the current Unified v17 models left both controls below threshold. With v17, 1 nM EXP3174 was positive in five batches and above all gaps in two. [All three rules](../current_v17/long_decision.csv)

The active sequences had a median of 2,032 distinct recognized genes. Of 91,768 recognized active gene mentions, 13,724 (15.0%) had a minus sign. Twenty of 36 active outputs and all 12 blanks still reached the cap. Across active predictions the median within-batch rank correlations between short and long outputs were 0.83, 0.77 and 0.63 for paired, independent and network directions. Correct drug and dose retrieval fell from 19/36 to 16/36. The extended text changes some individual choices without fixing either the functional calibration or the [comparison of bone density in people](../bone_exposure/README.md).

[Registered analysis](PROTOCOL.md) · [Short results](../exposure/summary.csv) · [Long results](summary.csv) · [Pairwise changes](paired.csv) · [Identity](matches.csv) · [Stability](stability.csv) · [Token counts](scores.csv) · [Draws](draws/)

## Replay

With the [parent environment](../requirements.txt) and pinned [CellGemma model files](https://huggingface.co/google/cellgemma-e4b), run the following from this directory.

```sh
python -B length.py
cd ../current_v17
python -B drugs.py --long
```

For fresh generations use a separate checkout with the length draws moved aside and run `python -B length.py --generate --device cuda:0 --write`. The fixed original 320-token files are required to compare prefixes. Hardware and library changes can change sampled text.
