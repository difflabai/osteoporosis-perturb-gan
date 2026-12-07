"""Reconcile VAPOUR's regional endpoints and vary the case mix explicitly."""

import argparse
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from care_setting.evaluate import wilson
from clinical_events.evaluate import arms, read, rendered, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    write = parser.parse_args().write
    raw = read(HERE / "region.csv")
    counts = {
        r["region"]: [
            int(r[col])
            for col in (
                "active_events",
                "active_total",
                "control_events",
                "control_total",
            )
        ]
        for r in raw
    }
    junction, other, overall = (
        counts[k] for k in ("T11-L2", "other levels", "all observed")
    )
    mixed = [z - x - y for x, y, z in zip(junction, other, overall, strict=True)]
    checked = []
    for source, source_counts, target_counts in (
        ("thoracolumbar", junction, other),
        ("other_levels", other, junction),
    ):
        dev = arms(HERE / source / "development.csv")
        observed = [int(r[k]) for r in dev for k in ("events", "total")]
        (target,) = read(HERE / source / "evaluation.csv")
        target_values = [
            int(target[a + "_" + k])
            for a in ("active", "control")
            for k in ("events", "total")
        ]
        if observed != source_counts or target_values != target_counts:
            raise ValueError("Fit and subgroup counts differ")
    for name, (x, n, y, m) in zip(
        ["T11-L2", "other levels", "mixed levels", "all observed"],
        [junction, other, mixed, overall],
        strict=True,
    ):
        checked.append([name, x, n, y, m, *rendered([x / n - y / m])])
    table(
        HERE / "observed.csv",
        [
            "region",
            "active_events",
            "active_n",
            "control_events",
            "control_n",
            "difference",
        ],
        checked,
        write,
    )
    # Wilson-based MOVER for the additive contrast of four independent arm risks.
    terms = []
    active_j, n_active_j, control_j, n_control_j = junction
    active_o, n_active_o, control_o, n_control_o = other
    for sign, x, n in (
        (1, active_j, n_active_j),
        (-1, control_j, n_control_j),
        (-1, active_o, n_active_o),
        (1, control_o, n_control_o),
    ):
        lower, upper = wilson(x, n)
        estimate = sign * x / n
        lo, hi = sorted((sign * lower, sign * upper))
        terms.append((estimate, (estimate - lo) ** 2, (hi - estimate) ** 2))
    contrast = sum(t[0] for t in terms)
    lower = contrast - math.sqrt(sum(t[1] for t in terms))
    upper = contrast + math.sqrt(sum(t[2] for t in terms))
    table(
        HERE / "interaction.csv",
        ["difference_of_differences", "lower95_approx", "upper95_approx"],
        [rendered([contrast, lower, upper])],
        write,
    )

    def difference(row):
        x, n, y, m = row
        return x / n - y / m

    mix = [
        [
            share,
            *rendered([share * difference(junction) + (1 - share) * difference(other)]),
        ]
        for share in (0, 0.25, 0.5, 0.75, 1)
    ]
    table(HERE / "case_mix.csv", ["share_T11_L2", "modeled_difference"], mix, write)


if __name__ == "__main__":
    main()
