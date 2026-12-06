"""Estimate trial completion by year and check the untreated participants."""

import numpy as np
import pandas as pd
from analyze import ARMS, ROOT, contrast, save


def main():
    raw = pd.read_csv(ROOT / "yearly_flow.csv").set_index("arm").loc[list(ARMS)]
    trial = (
        pd.read_csv(ROOT / "target.csv")
        .query('study=="replication"')
        .set_index("arm")
        .loc[list(ARMS)]
    )
    n, y1, y2, ae2 = raw.to_numpy().T
    if (
        not np.array_equal(trial.total, n)
        or not np.array_equal(trial.completed, y2)
        or np.any((y1 < y2) | (n < y1) | (ae2 > y1 - y2))
    ):
        raise ValueError("Year-specific completion differs from trial flow")
    rows = []

    def add(label, events, total):
        diff, low, high = contrast(events, total)
        rows.append(
            {
                "outcome": label,
                "simpler_count": events[0],
                "simpler_total": total[0],
                "reference_count": events[1],
                "reference_total": total[1],
                "difference": diff,
                "lower95": low,
                "upper95": high,
            }
        )

    add("year 1 noncompletion", n - y1, n)
    add("year 2 exit among year 1 completers", y1 - y2, y1)
    add("year 2 adverse exit among year 1 completers", ae2, y1)
    for unexposed in range(3):
        # Two additional randomized participants withdrew before first treatment.
        all_randomized = n + np.array([unexposed, 2 - unexposed])
        add(
            f"all randomized with {unexposed} unexposed assigned monthly",
            all_randomized - y2,
            all_randomized,
        )
    save("disposition_effects", rows)


if __name__ == "__main__":
    main()
