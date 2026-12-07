"""Separate case-management reach from adherence among medication starters."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from care_setting.evaluate import wilson
from clinical_events.evaluate import ARMS, effect, forecasts, read, rendered, table


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    results = []
    rows = read(HERE / "followup.csv")
    for months in ("12", "24"):
        arms = {r["arm"]: r for r in rows if r["months"] == months}
        for denominator in ("assessed_starters", "randomized"):
            (x, n), (y, m) = [
                (int(arms[arm]["documented_adherent"]), int(arms[arm][denominator]))
                for arm in ARMS
            ]
            results.append(
                [
                    months,
                    denominator,
                    x,
                    n,
                    y,
                    m,
                    *rendered((x / n - y / m, *effect(x, n, y, m))),
                ]
            )
    table(
        HERE / "comparisons.csv",
        [
            "months",
            "denominator",
            "case_manager_events",
            "case_manager_n",
            "outreach_events",
            "outreach_n",
            "difference",
            "lower95",
            "upper95",
        ],
        results,
        write,
    )
    (target,) = read(HERE / "coaching.csv")
    e, n = int(target["adherent_12mo"]), int(target["started"])
    risk = e / n
    lower, upper = wilson(e, n)
    scores = []
    for method, (p, _) in forecasts(HERE).items():
        loss = risk * (1 - p) ** 2 + (1 - risk) * p**2
        scores.append(
            [method, e, n, *rendered((risk, lower, upper, p, p - risk, loss))]
        )
    table(
        HERE / "coaching_scores.csv",
        [
            "method",
            "adherent",
            "starters",
            "observed",
            "wilson_lower",
            "wilson_upper",
            "prediction",
            "error",
            "brier",
        ],
        scores,
        write,
    )


if __name__ == "__main__":
    main()
