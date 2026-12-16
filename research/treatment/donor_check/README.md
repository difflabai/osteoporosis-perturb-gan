# Which bone results repeated across three donors?

**Azacitidine cleared the gene target in only one of three donors.** Two other medicines on our list cleared it in all three. The lab used roughly 100 times our estimates of free drug in blood. A wider search also flagged pitavastatin at a still higher multiple.

![Azacitidine passed in one of three donors. Colchicine, midostaurin and pitavastatin passed in three of three, at high concentrations.](../../../docs/donors.svg)

*Lab concentration divided by an estimated peak of free drug in blood. Azacitidine was within four of eight study estimates. Pitavastatin came from a wider search. These were blood cells. We didn’t measure bone strength.

[Check each level](levels.csv) · [Results by donor group](profiles.csv) · [Controls](controls.csv) · [Original decisions](../parent_levels/README.md) · [Reproduce](REPLAY.md)

## What changed?

Of 37 medicines with a matching parent structure in [OP3](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE279945), 35 had enough myeloid cells from all three donors. Twenty of those lacked data for our original question. Bosutinib and vorinostat each had only two eligible donors. The cells came from blood. They are related to the cells that break down bone, but these measurements cannot show bone loss, stronger bones or fewer fractures.

| At 1 µM | Donor 1 | Donor 2 | Donor 3 | Earlier comparison near 1 µM |
| --- | ---: | ---: | ---: | --- |
| Azacitidine | **0.123** | 0.035 | −0.060 | Missed at 1.11 |
| Colchicine | **0.123** | **0.106** | **0.181** | Passed, growth warning |
| Midostaurin | **0.211** | **0.142** | **0.153** | Missed, growth warning |
| Pitavastatin calcium, wider search | **0.165** | **0.222** | **0.167** | Ambiguous chemical record |

Scores in bold cleared 0.07635. A higher score means gene activity moved further away from the pattern of cells maturing to break down bone. Six medicines had measurements within our earlier lower blood estimates. Azacitidine and belinostat cleared the cutoff in one donor each. Lamivudine, pomalidomide, hydroxyurea and isoniazid cleared it in none. Other blood studies support 1 µM for azacitidine in only four of eight groups and call the pomalidomide estimate into question. [Blood checks](../source_check/README.md)

Colchicine and midostaurin passed in all three people with the direct and ParticleGAN directions and with a different control. **Colchicine alone** also passed the earlier nearby test among 33 comparisons with three donors. The lab level was 104 times its blood estimate. [Colchicine accumulates inside white blood cells](https://pmc.ncbi.nlm.nih.gov/articles/PMC10772056/), but a total inside a cell is different from the free concentration outside it. [Effects on bone formation](https://pubmed.ncbi.nlm.nih.gov/11521938/) also need attention. Midostaurin was more than 97 times even our upper estimate. One donor had relatively few myeloid cells left. Requiring 50 cells removed that donor. Neither result resolves the growth warnings.

### What was left out of the original list?

**Pitavastatin merits a closer look in existing clinical records.** We checked 31 registry reports. Only three of ten direct randomized comparisons with another statin listed serious fracture terms, one affected person per study. The largest placebo comparison combines fractures and dislocations. [Why a fracture benefit is still uncertain](FRACTURES.md)

We looked across all 141 non-control compounds tested at 1 µM after seeing the first results. Of 121 with enough cells for three donors, five passed in all three. In addition to the three consistent results above, GSK256066 passed in myeloid cells and missed in all three T-cell samples. At nearby levels in the [earlier THP1 panel](../extended/concentrations.csv.gz) it missed at both 0.77 and 1.11 µM. Proscillaridin A also passed but the myeloid share fell below 80% of the vehicle share in every donor. Only one donor retained 50 cells. [All five comparisons](other_summary.csv)

The same drug sat in the same position on each donor’s plate. The five signals still cleared the cutoff after subtracting the typical change in the other test wells on each plate. They exceeded the median for their row and column in every donor. There is no layout swap to separate position from treatment. **11 of 48** vehicle wells also cleared the direct cutoff against the other vehicles on their plate. This checks background variation and does not estimate a probability of benefit.

None of the 12 [planned pairs](../missing_levels/README.md) had even one nearby level here within a factor of two. The older [growth disagreement](../growth_panels/README.md) remains unresolved.

## Did ParticleGAN help choose medicines?

Among the 30 medicines all models could rank, ParticleGAN’s first ten missed both high-level hits. Regression found one. No top ten contained a medicine that cleared the target in every donor within the earlier lower blood estimate. We found no reliable advantage here.

We used the [existing ParticleGAN 0.18.1 and CellGemma rankings](../repurpose/PROTOCOL.md). One use of ParticleGAN makes a second gene pattern from the original data. Another proposes combinations of model scores. The table tests rankings against what the outside lab actually measured. No generated sample counts as a donor.

All methods ranked the same 30 medicines at the lowest positive level offered, selected before checking the result. Of 37 medicines, two lacked a third donor and five lacked a complete ranking. Removing the two positive controls left 28. Regression still found one hit and ParticleGAN found none. A hit here means clearing the gene threshold in all eligible donors at the tested level, even if it is too high. The overlap column counts picks shared with regression. Higher rank agreement is better. A difference interval spanning zero leaves the order uncertain.

| Method | Hits in first 10 | Overlap | Rank agreement | 95% range for difference vs regression |
| --- | ---: | ---: | ---: | ---: |
| ParticleGAN | 0 | 5 | 0.07 | -0.74 to +0.15 |
| ParticleGAN repeat | 0 | 6 | 0.07 | -0.66 to +0.03 |
| Regression | 1 | 10 | 0.38 | +0.00 to +0.00 |
| Regression without ParticleGAN | 1 | 10 | 0.39 | -0.02 to +0.05 |
| Other cells | 0 | 4 | 0.01 | -0.81 to +0.11 |
| CellGemma drug | 1 | 2 | 0.02 | -0.88 to +0.21 |
| CellGemma measured | 1 | 2 | -0.01 | -0.89 to +0.12 |
| CellGemma generated | 1 | 2 | -0.02 | -0.90 to +0.10 |
| Fingerprint | 0 | 4 | -0.12 | -0.95 to -0.04 |

Spearman correlation uses the median direct score. Each of 2,000 paired resamples drew whole chemical families with replacement. These small panels test agreement in a different setting. They do not estimate the chance of clinical success. The second bone run used a different row order after the initial fit failed. It is a diagnostic check. [Results and intervals](models.csv) · [Members and omissions](comparison_set.csv) · [All rankings](order.csv.gz)

## What counted?

We [fixed the rules](PLAN.md) and [sealed the rankings](PREDICTIONS.sha256) before scoring the new profiles. These are secondary analyses of existing public data. We kept the old cutoff and compared only measured genes shared by the experiments. The score is the negative correlation of the drug change with the earlier gene pattern. Cell loss, stress, cell composition and assay differences can all change it. The original two concentrations, cell type, 24-hour duration, growth check and exposure requirements still apply to the [main search](../../../README.md).

* [GSE119291](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE119291) used name links, including a check after removing a final salt label. We could not verify the chemical structure from those names. We omitted nominal zeros. Each treated well is compared with its own batch’s vehicle. A549 is one line. The neural analysis required at least eight control lines. Repeated phases count once per line. [Plate checks](positions.csv) were exploratory.
* [OP3](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE279945) used full recorded parent structures. We summed raw counts by well within each donor. The comparison used the same library’s vehicle and at least 20 cells in each well. We also checked other cell labels, T cells, 50 cells per well and pooled controls. Each donor counts once. [All test compounds](layout.csv) are an exploratory comparison after seeing the planned results.
* [Original lab comparisons](levels.csv) use a measured concentration within a factor of two. The comparison with [planned levels](proposed.csv) allows 1.25-fold and twofold windows and requires distinct readings. No complete pair emerged. We never combined a reading from a different hour, tissue or donor group with the original test.

[Design details](DETAILS.md) · [Coverage](coverage.csv) · [Recorded drugs and exclusions](screened.csv.gz) · [Controls by batch](paired_controls.csv.gz) · [Methods and replay](REPLAY.md)
