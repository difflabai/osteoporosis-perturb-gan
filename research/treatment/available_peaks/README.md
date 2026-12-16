# Can we reuse lab results filed under a different name?

**We kept four comparisons and set aside three extra readings for ranitidine.** That leaves 13 medicines with two levels in the separate recheck. No medicine met the gene target twice there. The main results are unchanged. Of 329 medicines, 160 fell short, 168 need data and the growth tests disagree for azacitidine.

The files we downloaded lost some marks that describe a molecule’s shape. We recovered the original notation for **15 medicines** in older records. That let us keep 118 lab profiles, including the evidence for 4 complete comparisons above.

[Look up a medicine](https://difflabai.github.io/osteoporosis-perturb-gan/#medicines) · [Decisions now](current.csv) · [Before and after](adjustments.csv) · [Reproduce](REPLAY.md)

## What changed for osteoporosis?

Ranitidine had one published level in range and three additional concentrations in the individual samples. We set all four aside. There are now **34 extra readings for 15 medicines**, including 13 with a pair. The other change is that 40 medicines, down from 41, have a reading that rules out adding just a lower one under the original rule.

[The E form](https://pubchem.ncbi.nlm.nih.gov/compound/3001055) and [the Z form](https://pubchem.ncbi.nlm.nih.gov/compound/657345) of ranitidine have distinct structure codes. [Measurements in solution](https://doi.org/10.1002/mrc.1260250305) show that they can interconvert. The mismatch is in the records. It cannot establish that different chemicals reached cells. We have no direct measurement tying the exact preparation in those experiments to the blood reference. The [earlier decisions](../exposure_gaps/current.csv) show what happens if we accept the old match.

## What would a shortcut add?

| How we match records | Extra levels | Within the lower blood estimate | New pairs in range |
| --- | ---: | ---: | ---: |
| Same name | 24 | 7 | 0 |
| Any name, synonym or similar structure | 43 | 12 | 0 |
| Verified new matches | 0 | 0 | 0 |

None of the extra readings would give us a new pair in range, even under the looser rules. A pair means two measurements at least twofold apart for the same medicine in the same test. A pair can still miss the gene target. [Every apparent gain](false_coverage.csv) · [Which IDs conflicted](identity_checks.csv)

## Why check the clinical trials too?

A catalogue listed bicalutamide as another name for talazoparib. [They are distinct drugs](https://www.cancer.gov/about-cancer/treatment/drugs/prostate). We blocked aliases that also name another parent drug in the catalogue. That affected 56 search matches in this project. Searching again removed 41 links and found a separate name for the other 15. **The same 211 study–medicine links reached review.** No outcome or safety comparison changed. [Names we held out](collisions.csv) · [Search before and after](after_names.csv)

The models still have the same frozen scores. This audit changes which observations we can count as comparable. It adds no new participants and shows no treatment benefit.
