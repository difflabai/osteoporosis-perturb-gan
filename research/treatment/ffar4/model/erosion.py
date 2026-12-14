"""Read the fixed red summaries and audit individual plotted points.

Adapted data from Price et al. 2025, doi:10.1530/JME-24-0143, CC BY 4.0.
"""

import argparse
from itertools import permutations, product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import find_objects, label

import allocation
from imaging import PANELS, images, read_lines, reduction
from points import EROSION, NUCLEAR, TRAP
from probes import ASSAY, HERE, save

COL = {"4-CMTB": 1, "TUG-891": 3, "zaprinast": 8, "DL-175": 10}
# Page 11, by rendered position. pdfimages ordering is not reading order.
ENZYME = {
    "4-CMTB": ("6B", 3, 258, 316, 5),
    "TUG-891": ("6C", 2, 256, 330, 7),
    "zaprinast": ("6E", 0, 266, 320, 6),
    "DL-175": ("6F", 5, 265, 330, 5),
}
GROUP = ("vehicle", "agonist", "combination")


def read_plot(a, n, nticks, cutoff):
    base = np.flatnonzero((a.max(2) < 80).sum(1) > 0.65 * a.shape[1])
    assert 1 <= len(base) <= 4 and np.ptp(base) <= 3
    red = (a[:, :, 0] - a[:, :, 1:].max(2) > cutoff) & (a[:, :, 0] > 95)
    rows = []
    for (s,) in find_objects(label(red.any(0))[0]):
        if s.stop - s.start < 40:
            continue
        y = np.where(red[:, s])[0]
        assert np.ptp(y) <= 6 and len(y) > 110
        rows.append(y.mean())
    if len(rows) != n:
        raise ValueError("Unexpected summary count")
    ticks = (a[:, :7].max(2) < 115).sum(1) >= 5
    scale = [(s.start + s.stop - 1) / 2 for (s,) in find_objects(label(ticks)[0])]
    assert len(scale) == nticks and np.ptp(np.diff(scale)) < 3
    assert abs(scale[-1] - base.mean()) <= 1
    return np.array([base.mean(), scale[0], *rows])


def axes(a, n, nticks):
    ref = read_plot(a, n, nticks, 65)
    for c in (50, 80):
        np.testing.assert_allclose(read_plot(a, n, nticks, c), ref, atol=0.7)
    return ref


def panels(pdf):
    a = images(pdf, 10, [0])[0]
    assert a.shape == (1715, 2075, 3)
    zero, top, *rows = axes(a[1260:1585, 890:2030], 12, 5) + 1260
    for k in ASSAY:
        ids = (0, COL[k], COL[k] + 1)
        yield (
            "erosion",
            k,
            "5 D/E",
            a,
            0,
            zero,
            top,
            8,
            [rows[i] for i in ids],
            [EROSION[i] for i in ids],
        )
    for kind, page, spec in (("trap", 11, ENZYME), ("nuclear", 9, PANELS)):
        sheets = images(pdf, page, [v[1 if page == 11 else 2] for v in spec.values()])
        for k in ASSAY:
            p, *v = spec[k]
            i, h, w, dots = v[-4:]
            a = sheets[i]
            assert a.shape == (h, w, 3)
            if page == 11:
                zero, top, *rows = axes(a, 3, 6)
                points = TRAP[k]
                maximum = 2.5
            else:
                zero, top, rows = read_lines(a)
                points = NUCLEAR[k]
                maximum = 2
            assert all(len(t) == dots for t in points)
            yield (kind, k, p, a, i, zero, top, maximum, rows, points)


def classify(low, high, limit):
    return "pass" if low >= limit else "fail" if high < limit else "unknown"


def bound(z, y, err):
    # y contains a common reference, one treatment, then the combination.
    for j, prefix in [(1, "agonist"), (2, "combination")]:
        _, lo, hi = reduction(z, y[0], y[j])
        v = [
            100 * (1 - (z + dz - y[j] - dj) / (z + dz - y[0] - dv))
            for dz, dv, dj in product([-2, 2], [-err[0], err[0]], [-err[j], err[j]])
        ]
        assert min(v) <= lo + 1e-7 and max(v) >= hi - 1e-7
        yield prefix + "_low", min(v)
        yield prefix + "_high", max(v)
        yield prefix + "_drop_pct", 100 * (1 - (z - y[j]) / (z - y[0]))


def pairs(points, errors, i, j):
    """Bounds including all bijections, without asserting donor linkage."""
    a, b = [np.array(points[t])[:, 1] for t in (i, j)]
    e, f = [np.array(errors[t]) for t in (i, j)]
    if len(a) != len(b):
        raise ValueError("Cannot pair unequal groups")
    counts = []
    for perm in permutations(range(len(a))):
        u = np.array(perm)
        counts.append(
            [np.sum(b[u] - f[u] > a + e), np.sum(b[u] > a), np.sum(b[u] + f[u] > a - e)]
        )
    return [
        min(r[0] for r in counts),
        min(r[1] for r in counts),
        max(r[1] for r in counts),
        max(r[2] for r in counts),
    ]


def measurements(pdf):
    data, dots, audits, links = [], [], [], []
    seen = set()
    for kind, k, p, a, i, z, top, m, red, points in panels(pdf):
        unit = m / (z - top)
        errors = []
        for j, cloud in enumerate(points):
            tag = "shared" if kind == "erosion" and j == 0 else k
            es = []
            key = (kind, tag, GROUP[j])
            skip = key in seen
            for x, y in cloud:
                r = 4 if kind == "erosion" and j == 0 and x in {965, 974} else 2
                es.append(r)
                # Confirm dark rim or solid fill near each hand reading.
                d = 8 if kind == "erosion" else 6
                patch = a[y - d : y + d + 1, x - d : x + d + 1]
                ink = patch.max(2) < 130
                assert ink.sum() > 8, (kind, k, j, x, y)
                if not skip:
                    dots.append(
                        {
                            "measure": kind,
                            "name": tag,
                            "group": GROUP[j],
                            "image": i,
                            "x": x,
                            "y": y,
                            "radius_y": r,
                            "estimated": (z - y) * unit,
                        }
                    )
            errors.append(es)
            if not skip:
                seen.add(key)
                yy = np.array(cloud)[:, 1]
                audit = {
                    "measure": kind,
                    "name": tag,
                    "group": GROUP[j],
                    "image": i,
                    "n": len(yy),
                    "red_y": red[j],
                }
                for stat, fun in [("mean", np.mean), ("median", np.median)]:
                    audit[stat + "_y"] = fun(yy)
                    audit[stat + "_gap_px"] = abs(fun(yy) - red[j])
                    audit[stat + "_compatible"] = (
                        fun(yy - es) <= red[j] + 2 and fun(yy + es) >= red[j] - 2
                    )
                audits.append(audit)
        for j1, j2, question in (
            (0, 1, "agonist_lower"),
            (0, 2, "combination_lower"),
            (2, 1, "agonist_lower_than_combination"),
        ):
            links.append(
                dict(
                    measure=kind,
                    name=k,
                    query=question,
                    n=len(points[0]),
                    **dict(
                        zip(
                            [
                                "minimum_with_error",
                                "minimum",
                                "maximum",
                                "maximum_with_error",
                            ],
                            pairs(points, errors, j1, j2),
                            strict=True,
                        )
                    ),
                )
            )
        for source, stat in (
            ("red", None),
            ("points_median", np.median),
            ("points_mean", np.mean),
        ):
            if stat is None:
                ys = red
                err = [2] * 3
            else:
                ys = [stat(np.array(cloud)[:, 1]) for cloud in points]
                err = [max(e) for e in errors]
            row = dict(
                measure=kind,
                name=k,
                panel=p,
                per_group=len(points[0]),
                source=source,
                zero_y=z,
                top_y=top,
                axis_max=m,
                **dict(bound(z, ys, err)),
            )
            for g, y in zip(GROUP, ys, strict=True):
                row[g + "_y"] = y
                row[g] = (z - y) * unit
            if kind == "erosion":
                for limit in [10, 20, 30]:
                    row["screen_" + str(limit)] = classify(
                        row["agonist_low"], row["agonist_high"], limit
                    )
            data.append(row)
    # Between-agonist directions are a secondary sensitivity check.
    for u, v in permutations(ASSAY, 2):
        pts = [EROSION[COL[t]] for t in (v, u)]
        links.append(
            dict(
                measure="erosion",
                name=u,
                query="lower_than_" + v,
                n=5,
                **dict(
                    zip(
                        [
                            "minimum_with_error",
                            "minimum",
                            "maximum",
                            "maximum_with_error",
                        ],
                        pairs(pts, [[2] * 5] * 2, 0, 1),
                        strict=True,
                    )
                ),
            )
        )
    return tuple(map(pd.DataFrame, [data, dots, audits, links]))


def concordance(x, y):
    a, b = np.triu_indices(len(x), 1)
    diff = np.sign(x[a] - x[b]) * np.sign(y[a] - y[b])
    return np.sum((diff + 1) / 2, axis=-1)


def ordering(forecasts, measurements):
    output = []
    comparisons = []
    for source in ["red", "points_median", "points_mean"]:
        d = (
            measurements.query('source==@source and measure=="erosion"')
            .set_index("name")
            .loc[ASSAY]
        )
        # Only compare a fixed ordering if even the marginal ranges separate.
        sorted_d = d.sort_values("agonist_drop_pct", ascending=False)
        assert (
            sorted_d.agonist_low.values[:-1] > sorted_d.agonist_high.values[1:]
        ).all()
        truth = d.agonist_drop_pct.to_numpy()
        full = {}
        for (rule, check), rows in forecasts.groupby(["rule", "check"]):
            m = rows.set_index("name").loc[ASSAY]
            lead = rows[rows.picked].iloc[0]
            predicted = m.score.to_numpy()
            correct = concordance(predicted, truth)
            scores = np.array(
                [concordance(predicted, np.array(p)) for p in permutations(truth)]
            )
            if check == "full":
                full[rule] = (scores, correct)
            output.append(
                {
                    "source": source,
                    "rule": rule,
                    "method": lead.method,
                    "check": check,
                    "selected": lead["name"],
                    "hit": d.loc[lead["name"], "screen_20"],
                    "effect": d.loc[lead["name"], "agonist_drop_pct"],
                    "unique_best": bool(
                        lead.unique_lead and lead["name"] == sorted_d.index[0]
                    ),
                    "correct": correct,
                    "permutations_ge": int((scores >= correct).sum()),
                    "exact_fraction": (scores >= correct).mean(),
                }
            )
        for rule, other in permutations(sorted(full), 2):
            a, c = full[rule]
            b, t = full[other]
            comparisons.append(
                {
                    "source": source,
                    "rule": rule,
                    "other": other,
                    "gain": c - t,
                    "permutations_ge": int(((a - b) >= (c - t)).sum()),
                    "exact_fraction": ((a - b) >= (c - t)).mean(),
                }
            )
    return pd.DataFrame(output), pd.DataFrame(comparisons)


def run(pdf, write=False):
    forecasts = allocation.run(False)
    data, dots, audit, links = measurements(pdf)
    scores, comparisons = ordering(forecasts, data)
    for name, rows in [
        ("assays", data),
        ("digitized", dots),
        ("summaries", audit),
        ("permutations", links),
        ("order", scores),
        ("gains", comparisons),
    ]:
        save(HERE, name + ".csv", rows, write)
    selected = forecasts.query("picked and check=='full'").id.unique()
    outcome = data.query("source=='red' and measure=='erosion'").copy()
    outcome["id"] = outcome.name.map(allocation.identities())
    outcome = outcome[outcome.id.isin(selected)].sort_values("id")
    assert len(outcome) == len(selected)
    save(
        allocation.ROUND,
        "outcomes.csv",
        outcome[["id", "screen_20"]].rename(columns={"screen_20": "outcome"}),
        write,
    )
    print(
        scores.query('source=="red" and check=="full"')[
            ["method", "selected", "correct", "unique_best", "permutations_ge"]
        ].to_string(index=False)
    )
    print(
        data.query('measure=="erosion"')[
            [
                "name",
                "source",
                "vehicle",
                "agonist",
                "agonist_drop_pct",
                "agonist_low",
                "agonist_high",
                "combination_drop_pct",
                "screen_30",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.pdf, args.write)
