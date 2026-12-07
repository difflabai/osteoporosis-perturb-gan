"""Audit subgroup risk differences and evaluate treatment forecasts with each stratum held out."""

import argparse
import math
import sys
from collections import defaultdict
from functools import cache
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import arms, effect, read, table
from regimen_decisions.evaluate import anchored, fmt, forecasts, odds_ratio

Z = 1.959963984540054


def counts(row):
    data = tuple(
        int(row[k])
        for k in ("active_events", "active_n", "control_events", "control_n")
    )
    a, n, c, m = data
    if not (0 < a < n and 0 < c < m):
        raise ValueError(
            "The subgroup analysis requires both event states in every arm"
        )
    return data


@cache
def source(folder):
    rows = arms(folder / "development.csv")
    rates = [int(r["events"]) / int(r["total"]) for r in rows]
    return forecasts(rates, folder)


def common_odds(others):
    r = s = pr = mixed = qs = 0.0
    for row in others:
        a, n, c, m = counts(row)
        b, d = n - a, m - c
        total = n + m
        ri, si = a * d / total, b * c / total
        pi, qi = (a + d) / total, (b + c) / total
        r += ri
        s += si
        pr += pi * ri
        mixed += pi * si + qi * ri
        qs += qi * si
    ratio = r / s
    se = math.sqrt((pr / r**2 + mixed / (r * s) + qs / s**2) / 2)
    return ratio, ratio * math.exp(-Z * se), ratio * math.exp(Z * se)


def differences(rows):
    values = []
    for row in rows:
        a, n, c, m = counts(row)
        p, q = a / n, c / m
        lo, hi = effect(a, n, c, m)
        values.append((p - q, lo, hi, p * (1 - p) / n + q * (1 - q) / m))
    return values


def heterogeneity(values):
    center = sum(d / v for d, _, _, v in values) / sum(1 / v for _, _, _, v in values)
    q = sum((d - center) ** 2 / v for d, _, _, v in values)
    first, fl, fu, _ = values[0]
    last, ll, lu, _ = values[-1]
    delta = last - first
    # Each series has three disjoint strata. For df=2 the chi-square survival function is exp(-Q/2).
    return [
        q,
        math.exp(-q / 2),
        delta,
        delta - math.hypot(last - ll, fu - first),
        delta + math.hypot(lu - last, first - fl),
    ]


def check_flex_counts(write):
    """Recover arm denominators from the published one-decimal percentages and stratum totals."""
    output = []
    for row in read(HERE / "published_flex.csv"):
        total = int(row["total"])
        a, c = int(row["active_events"]), int(row["control_events"])
        # Compare against rounding intervals in tenths of a percentage point using integers.
        pa = int(row["active_pct"].replace(".", ""))
        pc = int(row["control_pct"].replace(".", ""))
        eligible = [
            n
            for n in range(1, total)
            if (2 * pa - 1) * n <= 2000 * a < (2 * pa + 1) * n
            and (2 * pc - 1) * (total - n) <= 2000 * c < (2 * pc + 1) * (total - n)
        ]
        if len(eligible) != 1:
            raise ValueError(
                f"Arm denominators are ambiguous in {row['series']}, {row['marker']}"
            )
        n = eligible[0]
        output.append(
            [
                row["series"],
                row["marker"],
                "continuation",
                "regimen pair",
                a,
                n,
                c,
                total - n,
            ]
        )
    table(
        HERE / "observed.csv",
        [
            "series",
            "marker",
            "source_folder",
            "source_role",
            "active_events",
            "active_n",
            "control_events",
            "control_n",
        ],
        output,
        write,
    )


def compare_histories(by_series, write):
    # Compare the extreme T-score interactions directly across disjoint fracture-history strata.
    without = differences(by_series["No prevalent vertebral fracture"])
    with_prior = differences(by_series["Prevalent vertebral fracture"])

    def extremes(v):
        return v[-1][0] - v[0][0], v[-1][3] + v[0][3]

    no_prior, var0 = extremes(without)
    prior, var1 = extremes(with_prior)
    change = prior - no_prior
    radius = Z * math.sqrt(var0 + var1)
    table(
        HERE / "history_interaction.csv",
        ["prior_minus_no_prior_extreme_interaction", "wald_lower95", "wald_upper95"],
        [[fmt(change), fmt(change - radius), fmt(change + radius)]],
        write,
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    check_flex_counts(write)
    by_series = defaultdict(list)
    for row in read(HERE / "observed.csv"):
        by_series[row["series"]].append(row)
    direct, conditional, effects, interactions, learned, scores = (
        [],
        [],
        [],
        [],
        [],
        defaultdict(list),
    )
    compare_histories(by_series, write)
    for series, rows in by_series.items():
        if len(rows) != 3 or len({r["marker"] for r in rows}) != 3:
            raise ValueError(
                "Expected exactly three distinct, ordered groups per series"
            )
        diff = differences(rows)
        interactions.append([series, *map(fmt, heterogeneity(diff))])
        for i, row in enumerate(rows):
            a, n, c, m = counts(row)
            key = [series, row["marker"]]
            d, lo, hi, _ = diff[i]
            effects.append([*key, *map(fmt, [a / n, c / m, d, lo, hi])])
            ratio, lower, upper = common_odds(rows[:i] + rows[i + 1 :])
            learned.append([*key, *map(fmt, [ratio, lower, upper])])
            predictions = {
                "equal odds + observed comparator": c / m,
                "other strata OR + observed comparator": anchored(ratio, c / m),
            }
            for method, (p, q) in source(
                (HERE / row["source_folder"]).resolve()
            ).items():
                if row["source_role"] == "standard arm":
                    # Historical active treatment was the standard regimen in the new trial.
                    targets = [("standard", p, c / m)]
                    predictions["other strata OR + " + method + " standard"] = anchored(
                        ratio, p
                    )
                elif row["source_role"] == "regimen pair":
                    targets = [("active", p, a / n), ("comparator", q, c / m)]
                    z = odds_ratio(p, q)
                    if z is not None:
                        predictions[method + " OR + observed comparator"] = anchored(
                            z, c / m
                        )
                else:
                    raise ValueError("Unknown source comparison")
                for arm, pred, actual in targets:
                    direct.append(
                        [
                            *key,
                            method,
                            arm,
                            *map(
                                fmt, [pred, actual, pred - actual, abs(pred - actual)]
                            ),
                        ]
                    )
            for method, pred in predictions.items():
                error = pred - a / n
                conditional.append(
                    [*key, method, *map(fmt, [pred, a / n, error, abs(error)])]
                )
                scores[series, method].append((n, abs(error)))
    table(
        HERE / "effects.csv",
        [
            "series",
            "marker",
            "active_risk",
            "control_risk",
            "difference",
            "lower95",
            "upper95",
        ],
        effects,
        write,
    )
    table(
        HERE / "interactions.csv",
        ["series", "Q", "p_2df", "last_minus_first", "lower95", "upper95"],
        interactions,
        write,
    )
    table(
        HERE / "other_strata.csv",
        ["series", "held_out", "mh_odds_ratio", "lower95", "upper95"],
        learned,
        write,
    )
    table(
        HERE / "external.csv",
        [
            "series",
            "marker",
            "method",
            "arm",
            "predicted",
            "observed",
            "error",
            "absolute_error",
        ],
        direct,
        write,
    )
    table(
        HERE / "predictions.csv",
        [
            "series",
            "held_out",
            "method",
            "predicted_active",
            "observed_active",
            "error",
            "absolute_error",
        ],
        conditional,
        write,
    )
    table(
        HERE / "scores.csv",
        [
            "series",
            "method",
            "group_mean_absolute_error",
            "active_participant_weighted_absolute_error",
        ],
        [
            [
                s,
                m,
                fmt(mean(v for _, v in values)),
                fmt(sum(n * v for n, v in values) / sum(n for n, _ in values)),
            ]
            for (s, m), values in scores.items()
        ],
        write,
    )


if __name__ == "__main__":
    main()
