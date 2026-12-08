"""Check uncertainty in curve readings and all ten reported CREDENCE interactions."""

import argparse
from collections import defaultdict

import numpy as np
from lxml import etree

from source import fetch, read, save


def curve_errors():
    forecasts = read("locked_forecasts.csv")
    outcomes = {
        (r["trial"], float(r["year"]), r["arm"]): float(r["risk"])
        for r in read("external_curves.csv")
    }
    pdf = {
        (float(r["year"]), r["arm"]): r
        for r in read("pdf_check.csv")
        if r["trial"] == "CANVAS-R"
    }
    out = []
    for trial, strategy in [("CANVAS-R", "mixed"), ("CREDENCE", "100mg")]:
        rows = [
            r
            for r in forecasts
            if r["method"] == "primary"
            and r["updates"] == "3000"
            and r["repeat"] == "0"
            and r["seed"] == "mean"
            and r["strategy"] == strategy
        ]
        bounds = []
        for r in rows:
            y = float(r["year"])
            pred = float(r["active"]) - float(r["placebo"])
            lo = {}
            hi = {}
            for arm in ("placebo", "active"):
                x = outcomes[trial, y, arm]
                if trial == "CANVAS-R":
                    vals = [x] + [
                        float(pdf[y, arm][k]) for k in ("pdf_risk", "earlier_risk")
                    ]
                    lo[arm] = min(vals) - 0.12 / 307
                    hi[arm] = max(vals) + 0.12 / 307
                else:
                    lo[arm] = x - 2 * 0.25 / 276
                    hi[arm] = x + 2 * 0.25 / 276
            low, high = lo["active"] - hi["placebo"], hi["active"] - lo["placebo"]
            q = np.clip([low, high, 0, pred], low, high)
            gap = np.abs(pred - q) - np.abs(q)
            bounds.append((min(gap), max(gap)))
        l, u = np.mean(bounds, axis=0) * 1000
        out.append(
            {
                "trial": trial,
                "min_excess_error_over_no_excess_per_1000": l,
                "max_excess_error_over_no_excess_per_1000": u,
            }
        )
    return out


def subgroup_checks(cache):
    # Pin the image underlying the independent manual transcription.
    fetch(
        "PMC9168808.1/9998891.f2.jpg",
        "5fab1cadce7f57690ab9e17d257ba811550ba2b1e2e7879d1195898b8e94c38d",
        cache,
    )
    groups = defaultdict(list)
    for r in read("renal_subgroups.csv"):
        groups[r["factor"]].append(r)
    assert len(groups) == 10
    pvals = {}
    for factor, rows in groups.items():
        assert sum(int(r["first_fractures"]) for r in rows) == 135
        (p,) = {float(r["interaction_p"]) for r in rows}
        pvals[factor] = p
    adj = 0
    out = []
    for j, (factor, p) in enumerate(sorted(pvals.items(), key=lambda item: item[1])):
        adj = max(adj, min(1, p * (len(groups) - j)))
        out.append(
            {"factor": factor, "printed_interaction_p": p, "holm_from_printed_p": adj}
        )
    return out


def tables(cache):
    data = fetch(
        "PMC6731200.1/PMC6731200.1.xml",
        "fea70dddfd3f43c0ad3690898f257c12f8d4655c0a28e6bc19c3a06387228d5f",
        cache,
    )
    out = []
    for table in etree.fromstring(data).xpath("//table-wrap")[2:4]:
        for row in table.xpath(".//tbody/tr"):
            cells = [" ".join("".join(c.itertext()).split()) for c in row]
            if len(cells) == 7 or len(cells) == 8:
                assert len(cells) == 8
                out.append(
                    dict(
                        zip(
                            (
                                "measure",
                                "program",
                                "canvas",
                                "canvas_r",
                                "interaction",
                                "100mg",
                                "300mg",
                                "dose_p",
                            ),
                            cells,
                            strict=True,
                        )
                    )
                )
    assert len(out) > 20
    return out


if __name__ == "__main__":
    from pathlib import Path

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for name, data in [
        ("curve_sensitivity", curve_errors()),
        ("interactions", subgroup_checks(args.cache)),
        ("canvas_outcomes", tables(args.cache)),
    ]:
        save(name + ".csv", data, args.write)
