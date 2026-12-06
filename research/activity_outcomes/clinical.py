"""Describe regained basic mobility by day seven, during admission, and discharge home."""

import sys
from pathlib import Path

from analyze import write
from records import participants
from scipy.stats import fisher_exact

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from clinical_decision_transfer.clinical import difference


def summarize():
    data = participants()
    rows = []
    for label, d in [
        ("all", data),
        ("dependent at inclusion", data[data.initially_dependent]),
    ]:
        for endpoint, v in [
            ("independent_by_day7", d.event.eq(0)),
            ("independent_during_admission", d.ever_independent),
            ("discharged_home", d.home),
        ]:
            a = v[d.arm == 1]
            c = v[d.arm == 0]
            na = len(a)
            nc = len(c)
            ea = int(a.sum())
            ec = int(c.sum())
            _, lo, hi = difference(ea, na, ec, nc)
            rows.append(
                {
                    "population": label,
                    "endpoint": endpoint,
                    "active": ea,
                    "active_n": na,
                    "control": ec,
                    "control_n": nc,
                    "difference": ea / na - ec / nc,
                    "lower": lo,
                    "upper": hi,
                    "fisher_p": fisher_exact([[ea, na - ea], [ec, nc - ec]]).pvalue,
                }
            )
    write("clinical", rows)
    table = data.groupby(["arm", "destination"]).size().reset_index(name="patients")
    write("destinations", table)


if __name__ == "__main__":
    summarize()
