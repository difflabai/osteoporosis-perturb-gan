# Does truncation drive the drug scores?

**12 December 2026.** This sensitivity analysis follows the original drug ranking and a one-batch pilot. It does not provide new biological validation. Use the same profile, prompts, order, model revision, tokenizer, sampling parameters and seeds. Increase the cap from 320 to 8,192 generated tokens following [the model card](https://huggingface.co/google/cellgemma-e4b). Record which texts preserve the entire original prefix. Do not call capped outputs complete responses.

Repeat the six lower-exposure batches with the matched losartan, EXP3174 and control doses. Retain the original six-of-six and four-of-six rule and require both functional controls. The first day 9, seed 61 pilot increased all three median-direction scores for 1 nM EXP3174. Seven of eight sequences in that batch still stopped at the new cap. We cannot use this check to override the density result.

Apply the same decoder, references, two-blank subtraction and identity check. Record the fraction of signed genes in each direction, actual distinct genes, preserved signs and rank association within each matched batch. The six or nine batches contain repeated prompts, not additional donors. Do not choose a cap to optimize agreement with the desired drug ordering.
