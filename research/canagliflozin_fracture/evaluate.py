"""Measure the external fracture curves and score locked unconditional and anchored forecasts."""

import argparse
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

from source import CANVAS_SHA, GRAPH, fetch, image, read, save

CRED_FIG = "9998891.f1.jpg"
CRED_SHA = "b90ae444dc5d404d930eac8141770da049a5cf3c9a2920b9d7e733b9493b587a"
PDF_SHA = "18e0f562cd7e0b66d5c146acebd24daf7cb0b1fdd3f41e30cdec000fe22674c7"


def red_pair(panel, x, divider, y0, height, radius=1):
    # Both CANVAS-R curves are red. The dotted placebo curve stays above the
    # solid active curve at the five readings. Bound each neighbourhood separately.
    r, g, b = panel[:, x - radius : x + radius + 1].transpose(2, 0, 1)
    m = (r - g > 35) & (r - b > 22) & (g < 180)
    positions = np.where(m)[0]
    high = positions[(positions > y0 - height * 0.4) & (positions < divider)]
    low = positions[(positions >= divider) & (positions < y0)]
    assert len(high) and len(low)
    return [(y0 - float(np.median(y))) * 0.12 / height for y in (high, low)]


def renal_pair(panel, x):
    r, g, b = panel[420:479, x - 2 : x + 3].transpose(2, 0, 1)
    masks = [
        (r - g > 18) & (r - b > 8) & (g < 170),
        (b - r > 14) & (b > g + 6) & (r < 180),
    ]
    shared = np.where(
        (np.maximum.reduce([r, g, b]) - np.minimum.reduce([r, g, b]) > 14) & (g < 170)
    )[0]
    out = []
    covered = []
    for m in masks:
        y = np.where(m)[0]
        covered.append(not len(y))
        if not len(y):
            y = shared
        assert len(y)
        out.append((476 - (420 + float(np.median(y)))) * 0.25 / 276)
    return out, covered


def observations(cache):
    c = image(fetch("PMC6731200.1/" + GRAPH, CANVAS_SHA, cache))[540:1110]
    renal = image(fetch("PMC9168808.1/" + CRED_FIG, CRED_SHA, cache))
    rows = []
    for i, (xc, divider, xr) in enumerate(
        zip(
            [150, 191, 232, 274, 315],
            [294, 277, 265, 247, 236],
            [507, 563, 619, 675, 728],
            strict=True,
        )
    ):
        actual = red_pair(c, xc, divider, 313, 307)
        for j, v in enumerate(actual):
            rows.append(
                {
                    "trial": "CANVAS-R",
                    "year": (i + 1) / 2,
                    "arm": ("placebo", "active")[j],
                    "risk": v,
                    "shared_stroke": False,
                    "local_x": xc,
                    "plot_y": 313 - v * 307 / 0.12,
                }
            )
        actual, covered = renal_pair(renal, xr)
        for j, v in enumerate(actual):
            rows.append(
                {
                    "trial": "CREDENCE",
                    "year": (i + 1) / 2,
                    "arm": ("placebo", "active")[j],
                    "risk": v,
                    "shared_stroke": covered[j],
                    "local_x": xr,
                    "plot_y": 476 - v * 276 / 0.25,
                }
            )
    return rows


def pdf_check(data, target):
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "study.pdf"
        pdf.write_bytes(data)
        base = Path(tmp) / "figure"
        subprocess.run(
            ["pdfimages", "-f", "8", "-l", "8", "-png", str(pdf), str(base)], check=True
        )
        external = np.array(Image.open(str(base) + "-001.png").convert("RGB")).astype(
            int
        )
        source = np.array(Image.open(str(base) + "-002.png").convert("RGB")).astype(int)
    assert external.shape == (742, 841, 3) and source.shape == (597, 837, 3)
    out = []
    for j, (x, divider) in enumerate(
        zip([87, 148, 210, 272, 335], [440, 417, 401, 374, 355], strict=True)
    ):
        # Use dots after the vertical step at 130 weeks, also report the sensitivity to a week earlier.
        for arm, at, early in zip(
            ("placebo", "active"),
            red_pair(external, x, divider, 472, 462),
            red_pair(external, x - 2, divider, 472, 462),
            strict=True,
        ):
            r = next(
                r
                for r in target
                if r["trial"] == "CANVAS-R"
                and r["year"] == (j + 1) / 2
                and r["arm"] == arm
            )
            out.append(
                {
                    "trial": "CANVAS-R",
                    "arm": arm,
                    "year": (j + 1) / 2,
                    "main_risk": r["risk"],
                    "pdf_risk": at,
                    "earlier_risk": early,
                }
            )
    red, green, blue = np.moveaxis(source, -1, 0)
    masks = [
        (blue > red + 8) & (abs(red - green) < 20) & (green < 205),
        (red > green + 45) & (red > blue + 28) & (green < 180),
        (blue > green + 20) & (red > green + 12) & (blue > red + 4) & (green < 180),
    ]
    for r in read("development.csv"):
        arm = r["arm"]
        half = int(r["half_year"])
        x = round(22 + (825 - 22) * half / 13)
        mask = masks[("placebo", "100mg", "300mg").index(arm)]
        y, _ = np.where(mask[40:470, x - 2 : x + 3])
        assert len(y)
        v = (470 - (float(np.median(y)) + 40)) * 0.12 / 461
        out.append(
            {
                "trial": "CANVAS",
                "arm": arm,
                "year": half / 2,
                "main_risk": float(r["risk"]),
                "pdf_risk": v,
                "earlier_risk": "",
            }
        )
    return out


def scores(target):
    lookup = {(r["trial"], r["year"], r["arm"]): r["risk"] for r in target}
    results = []
    for trial, policy in [("CREDENCE", "100mg"), ("CANVAS-R", "mixed")]:
        groups = defaultdict(list)
        for f in read("locked_forecasts.csv"):
            yr = float(f["year"])
            p, a = (lookup[trial, yr, k] for k in ("placebo", "active"))
            v, w = float(f["placebo"]), float(f["active"])
            anchored = -np.expm1(float(f["active_over_placebo_hazard"]) * np.log1p(-p))
            key = tuple(
                f[k] for k in ("method", "updates", "seed", "repeat", "strategy")
            )
            groups[key].append(
                (
                    (abs(p - v) + abs(a - w)) / 2,
                    abs((w - v) - (a - p)),
                    abs(anchored - a),
                )
            )
        for (method, step, seed, repeat, strategy), errors in groups.items():
            assert len(errors) == 5
            err = np.mean(errors, axis=0) * 1000
            results.append(
                {
                    "trial": trial,
                    "matched_strategies": strategy == policy,
                    "method": method,
                    "updates": step,
                    "seed": seed,
                    "repeat": repeat,
                    "strategy": strategy,
                    "arm_error_per_1000": err[0],
                    "excess_error_per_1000": err[1],
                    "anchored_error_per_1000": err[2],
                }
            )
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    target = observations(args.cache)
    if args.cache:
        data = (args.cache / "canvas-paper.pdf").read_bytes()
    else:
        data = fetch("PMC6731200.1/PMC6731200.1.pdf", PDF_SHA)
    import hashlib

    assert hashlib.sha256(data).hexdigest() == PDF_SHA
    for name, rows in [
        ("external_curves", target),
        ("forecast_errors", scores(target)),
        ("pdf_check", pdf_check(data, target)),
    ]:
        save(name + ".csv", rows, args.write)
