# Can a second lab help find bone-related gene changes?

**It helped us find six signals instead of three.** All six needed more drug than the estimated free levels in blood. Four had growth warnings. We found no new drug to advance on this evidence.

![Matches in ten picks without and with extra data. Original test 3 and 6. Repeat check 2 and 4. Other families 1 and 2.](../../../docs/borrow-cells.svg)

[See the drug results](outcomes.csv) · [Compare the methods](MODELS.md) · [What we fixed in advance](PLAN.md) · [Reproduce](REPLAY.md)

## How did we check?

We hid results we already knew. We asked a model to choose ten drugs expected to shift gene activity in the intended direction in leukemia cells. We then gave it extra data from [another lab](https://perturbseqr.maayanlab.cloud/download) and asked again. The extra lab used the same leukemia cell line and a different way of measuring gene changes. We could use its measurements for 121 of 186 drugs.

| Test | Drugs checked | Matched in the full group | Without extra data | With extra data |
| --- | ---: | ---: | ---: | ---: |
| [Original gene test](../repurpose/PROTOCOL.md) | 186 | 22 | 3 of 10 | 6 of 10 |
| [Repeat check](../shared_tests/PLAN.md) | 158 | 11 | 2 of 10 | 4 of 10 |
| [Other drug families](HISTORY.md) | 88 | 4 | 1 of 10 | 2 of 10 |

Each row gives every method the same drugs and ten choices. The repeat check goes back to the original samples. It requires a match on the first plate and again across the remaining plates. The last row uses different drugs with a record of prior approval. Their current availability is uncertain.

## Did this change what to test?

The new list gained colchicine, tirbanibulin, idelalisib and duvelisib, and lost azacitidine. Each gain was in a different recorded chemical family. The 95% range for the net gain ran from one fewer to eight more hits. The result could still be chance.

Of 88 additional drugs, the model found two matches instead of one. The extra hit, dasatinib, cleared the high repeat check. It missed the lower test, slowed cell growth at the high level and exceeded the blood estimate. The result did not meet our minimum gain of two.

**Dabrafenib still needs two gene tests at much lower levels. The new lab had too few genes to score it. The amount used there was 4,096 times the higher level we need.** These cells stand in for a process that breaks down bone. A drug would still have to slow bone loss without harming bone formation and ultimately prevent fractures.

[What still needs measuring](plans.csv) · [Read the osteoporosis report](https://difflabai.github.io/osteoporosis-perturb-gan/#borrow-cells)
