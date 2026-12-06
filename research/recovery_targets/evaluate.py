"""Count return home and documented independence in the same hospitalization."""

import sys

from common import ROOT, overlap, participants, validation, write
from known import priority_scores

sys.path.insert(0, str(ROOT.parent))
from activity_outcomes.analyze import allocation
from clinical_decision_transfer.clinical import difference

SHA = "53116ae2b39a0405386a48d8ac97f3a0e491a60d115c92ffc2e2794e614d6496"


def main():
    d = participants()
    if d.destination.isna().any() or d.loc[d.home, "discharge_day"].isna().any():
        raise ValueError("Incomplete information on returning home")
    d["success"] = d.ever_independent & d.home
    d["event"] = (~d.success).astype(int)
    rows = []
    for group, part in [
        ("all", d),
        ("dependent at inclusion", d.loc[d.initially_dependent]),
    ]:
        for name, endpoint in [
            (
                "discharged home and independent by day 7",
                part.success & part.discharge_day.le(7),
            ),
            (
                "discharged home and independent by day 14",
                part.success & part.discharge_day.le(14),
            ),
            ("independent and discharged home", part.success),
            ("ever independent", part.ever_independent),
            ("discharged home", part.home),
            ("died in hospital", part.destination.eq(5)),
        ]:
            a, c = (endpoint[part.arm == arm] for arm in (1, 0))
            diff, low, high = difference(int(a.sum()), len(a), int(c.sum()), len(c))
            rows.append(
                {
                    "group": group,
                    "endpoint": name,
                    "active": int(a.sum()),
                    "active_n": len(a),
                    "control": int(c.sum()),
                    "control_n": len(c),
                    "difference": diff,
                    "lower": low,
                    "upper": high,
                }
            )
    write("recovery", rows)
    write("priority", priority_scores(d, SHA))
    write(
        "allocation",
        [dict(method=name, **allocation(group)) for name, group in validation(d, SHA)],
    )

    overlap(d, SHA)


if __name__ == "__main__":
    main()
