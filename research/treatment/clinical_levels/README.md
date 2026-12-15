# What is still missing for osteoporosis?

**Earlier report.** See the [comparison at the same drug levels](../common_levels/README.md). The new review supports planning a second measurement for secnidazole too, bringing the total with growth data to 23.

**Eight more drugs could be compared. All eight fell short on gene activity.** Of 329 medicines, 157 fell short, 171 need more data and [azacitidine](../coverage/README.md) still depends on which study we use.

[Look up a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Every result](current.csv) · [New comparisons](updates.csv) · [Study sources](sources.csv)

**Lacosamide and secnidazole** now have a usable blood estimate. Each has only one gene reading in this search. In the lung search both had enough data to compare. The same drug can have different gaps in different cells.

## What would help most?

| Why we can’t judge a medicine | Count |
| --- | ---: |
| The lowest gene test was above every blood estimate | 84 |
| Only one reading was in range | 40 |
| The two readings were too close together | 2 |
| The blood estimates leave us unsure which readings count | 2 |
| No usable blood estimate | 43 |
| **Still open** | **171** |

Each medicine appears once. Open the [lookup](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) and choose a reason under **What’s missing?** The separate **Growth data for follow-up** filter finds 22 medicines where a new gene comparison could use growth measurements already on file. This describes which experiments could answer a question, without predicting which would succeed.

**Bortezomib needs one more reliable reading.** It is the only one of the 22 that can clear the lab checks with one new result. Its first reading came from leukemia cells. See [the evidence and harms](../bounds/README.md). The decision that matters is whether bone breakdown slows while bone formation is preserved. Fracture prevention is untested here.

## What changed?

We matched human blood records to 11 medicines. The [study table](sources.csv) lists the active ingredient, route, population or product, units and binding source. We could place two gene readings in range for 8. Every one fell short under every included formulation and study estimate. Widening each range to half its low end and twice its high end left these conclusions unchanged. The frozen ParticleGAN 0.18.1 comparison gave the same answers. No model supplied a missing reading.

For the 43 medicines still missing a blood estimate, the [earlier review](../bounds/README.md) tested every possible peak. No available pair would pass both checks. More blood data can settle some comparisons, but a positive result would require other measurements.

## Reproduce the review

The [analysis plan](PLAN.md) and [pinned inputs](https://github.com/difflabai/osteoporosis-perturb-gan/commit/b263e2cb156e147a465b00d59ac04d24dd4200b5) come before the calculation. The underlying measurements were public and already inspected. This is a retrospective review. The estimates do not describe a treatment schedule or prove safety.

Run these checks from this folder with Python 3.11 and Pandoc for the last two commands.

```sh
python3 -B review.py --check
python3 -B test_review.py
python3 -B ../../build.py --check
python3 -B ../../test_charts.py
```

The optional `--chemistry` flag on `review.py` checks each full InChIKey and parent mass with RDKit. Add `--archive /path/to/growth.csv.gz` to check the exact extract from the [original growth data](../bounds/REPLAY.md). [Ranges](ranges.csv) lists each selected pair by source ID. Active rows are the published study intervals. Inactive rows widen them for sensitivity. [New growth checks](opportunities.csv) extend the [previous plans](../bounds/opportunities.csv) for newly fixed peaks only. A header alone means no additional fixed peak required a plan.

[Older report](../bounds/README.md) · [Other cell types](../paired_cells/README.md) · [Lower-level predictions](../levels/README.md)
