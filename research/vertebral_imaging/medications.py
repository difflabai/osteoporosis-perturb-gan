"""Check the public 30-day named prescription inventory for established bone therapies."""

import argparse
from pathlib import Path

import pandas as pd
from inputs import HERE, male_target, readings, release, save

NAMES = (
    "ALENDRONATE",
    "IBANDRONATE",
    "RISEDRONATE",
    "ZOLEDRONIC ACID",
    "ETIDRONATE",
    "PAMIDRONATE",
    "TILUDRONATE",
    "DENOSUMAB",
    "TERIPARATIDE",
    "RALOXIFENE",
    "CALCITONIN",
    "BAZEDOXIFENE",
)


def audit(cache, write):
    d = release(cache, "RXQ_RX_H")
    names = d.RXDDRUG.fillna(b"").str.decode("ascii").str.upper()
    women = pd.read_csv(HERE / "confirmed_findings.csv").set_index("SEQN")
    low = pd.read_csv(HERE / "other_sites.csv").set_index("SEQN")
    men = readings(cache, male_target(cache).index)
    groups = {
        "women_confirmed": women.index,
        "women_above_neck_below_frax": low.index,
        "women_above_all_three_sites_below_frax": low.index[
            low.hologic.eq("both_other_sites_above")
        ],
        "men_confirmed": men.index[men.positive],
    }
    rows = []
    for group, ids in groups.items():
        part = d[d.index.isin(ids)]
        assert set(ids) == set(part.index)
        status = part.groupby(level=0).RXDUSE.first()
        matching = names[
            names.index.isin(ids) & names.str.contains("|".join(NAMES), regex=True)
        ]
        rows.append(
            {
                "group": group,
                "n": len(ids),
                "any_prescription_yes": status.eq(1).sum(),
                "any_prescription_no": status.eq(2).sum(),
                "any_prescription_unknown": (~status.isin([1, 2])).sum(),
                "named_bone_therapy_participants": matching.index.nunique(),
                "named_bone_therapies": ", ".join(sorted(matching.unique())),
            }
        )
    save(pd.DataFrame(rows), "named_prescriptions.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    audit(a.cache, a.write)
