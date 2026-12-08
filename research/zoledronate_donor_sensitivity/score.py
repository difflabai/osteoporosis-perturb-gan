"""Evaluate concentration-range decisions and compare with full calibration for all donors."""

import argparse

import pandas as pd
from scipy.stats import beta

from forecast import HERE, table


def metrics(group):
    high = group.ic50_um > group.ceiling_um
    omit = group.p_above <= 0.1
    err = group.predicted_log10_ic50 - group.log10_ic50
    return {
        "donors": len(group),
        "mean_abs_log10_error": abs(err).mean(),
        "brier": ((group.p_above - high.astype(float)) ** 2).mean(),
        "high_ic50": int(high.sum()),
        "omit": int(omit.sum()),
        "miss": int((omit & high).sum()),
        "max_abs_log10_error": abs(err).max(),
    }


def score(write):
    d = pd.read_csv(HERE / "points.csv")
    forecast = pd.read_csv(HERE / "forecasts.csv")
    merged = forecast.merge(
        d[["point", "fold", "log10_ic50", "ic50_um", "markers_in_blob"]],
        on=["point", "fold"],
        validate="many_to_one",
    )
    assert set(merged.point) == set(d.point)
    groups = ["method", "updates", "ceiling_um"]
    rows = []
    for (method, step, c), g in merged.groupby(groups):
        assert len(g) == 46 and g.point.is_unique
        rows.append(dict(zip(groups, [method, step, c]), **metrics(g)))
    results = pd.DataFrame(rows)
    table(results, "scores.csv", write)
    primary = results.query("ceiling_um==1 and updates in (0,3000)").copy()
    simple = primary[primary.updates == 0]
    primary["meets_gate"] = (
        (primary.omit >= 0.2 * primary.donors)
        & (primary.miss == 0)
        & (primary.brier < simple.brier.min())
        & (primary.mean_abs_log10_error < simple.mean_abs_log10_error.min())
    )
    table(primary, "decision.csv", write)
    main = merged.query("ceiling_um==1 and updates in (0,3000)").copy()
    main["omit"] = main.p_above <= 0.1
    main["miss"] = main.omit & (main.ic50_um > 1)
    table(main.sort_values(["point", "method"]), "donor_decisions.csv", write)
    extra = []
    for item, sel in [
        ("isolated_markers", main.markers_in_blob == 1),
        ("away_from_cutoff", ~main.ic50_um.between(0.9, 1.1)),
    ]:
        for method, g in main[sel].groupby("method"):
            extra.append({"subset": item, "method": method, **metrics(g)})
    table(pd.DataFrame(extra), "extraction_sensitivity.csv", write)
    grid = []
    for ceiling in (0.9, 1, 1.1, 3, 10, 50):
        miss = int((d.ic50_um > ceiling).sum())
        n = len(d)
        # One-sided exact 95% upper bound under independent sampling of donors.
        upper = beta.ppf(0.95, miss + 1, n - miss) if miss < n else 1
        grid.append((ceiling, n, n - miss, miss, upper))
    table(
        pd.DataFrame(
            grid,
            columns=[
                "ceiling_um",
                "donors",
                "midpoint_at_or_below",
                "above_ceiling",
                "upper_95_fraction_above",
            ],
        ),
        "fixed_ranges.csv",
        write,
    )
    print(primary.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    score(p.parse_args().write)
