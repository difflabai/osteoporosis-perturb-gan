"""Extract safety and risk-score outcomes from the label, figure and published JATS table."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

import numpy as np
from data import CONDITIONS, ROOT, record
from PIL import Image

FILES = {
    "label.pdf": "8ac2b0941445d4f04274df118f1098045d72648784e15d5291013a2826c70045",
    "course.pdf": "981d96d51e1393cec42f6961fbd7045ee4f6e8547cc0eab17ae0e76b6bc1af22",
    "risk.xml": "0341950185a626198603deacd9cda7585c8f55fc08bf870ca0cc9208141c1977",
}


def proactive(path):
    text = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "6", "-l", "6", str(path), "-"], text=True
    )
    text = " ".join(text.split())
    arms = re.search(r"ACTOS \(N=(\d+)\).*?placebo \(N=(\d+)\)", text)
    women = re.search(
        r"\((\d+)/(\d+)\) for ACTOS versus [\d.]+% \((\d+)/(\d+)\) for placebo", text
    )
    men = re.search(
        r"in men treated with ACTOS \(([\d.]+)%\) versus placebo \(([\d.]+)%\)", text
    )
    if not (arms and women and men and "mean follow-up of 34.5 months" in text):
        raise ValueError("PROactive label fields changed")
    n_drug, n_placebo = map(int, arms.groups())
    wd, nd, wp, np_ = map(int, women.groups())
    dr, pr = map(float, men.groups())
    totals = [n_placebo - np_, n_drug - nd, np_, nd]
    counts = [
        [k for k in range(n + 1) if pct - 0.05 <= 100 * k / n < pct + 0.05]
        for n, pct in zip(totals[:2], [pr, dr], strict=True)
    ]
    return {
        "study": "proactive",
        "conditions": CONDITIONS,
        "label_sha256": FILES["label.pdf"],
        "arm_sizes": totals,
        "possible_counts": [*counts, [wp], [wd]],
        "risk": [pr / 100, dr / 100, wp / np_, wd / nd],
    }


def trace(image, calibration, months):
    x0, x5, y0, y25 = calibration
    red, green, blue = image.astype(int).transpose(2, 0, 1)
    masks = [
        (red > green + 50) & (red > blue + 50),
        (blue > red + 50) & (green > red + 10) & (blue > green + 15),
    ]
    target = x0 + (x5 - x0) * months / 60
    result = []
    for mask in masks:
        xs, centers = [], []
        for x in range(x0, x5 + 1):
            colored = np.flatnonzero(mask[y0 - 2 : y25, x]) + y0 - 2
            # Omit tall confidence bars and jumps. Interpolate across the narrow gap.
            if colored.size and np.ptp(colored) <= 6:
                xs.append(x)
                centers.append(float(np.median(colored)))
        max_gap = 12 if months == 60 else 8
        if min(abs(target - x) for x in xs) > max_gap:
            raise ValueError("Curve unreadable near the landmark")
        ys = np.interp([target - 3, target, target + 3], xs, centers)
        scale = 0.25 / (y25 - y0)
        result.append(
            [
                max(0, (min(ys) - 2 - y0) * scale),
                (ys[1] - y0) * scale,
                (max(ys) + 2 - y0) * scale,
            ]
        )
    return result


def iris(path):
    months = (30, 34.5, 36, 60)
    land = {str(m): [] for m in months}
    with TemporaryDirectory() as tmp:
        stem = Path(tmp) / "panel"
        subprocess.run(
            ["pdfimages", "-f", "41", "-l", "41", "-png", str(path), str(stem)],
            check=True,
        )
        # Embedded image order differs from display order. B = men, C = women.
        for filename, size, axes in [
            ("panel-001.png", (683, 667), (116, 643, 64, 510)),
            ("panel-000.png", (678, 671), (120, 649, 68, 513)),
        ]:
            with Image.open(Path(tmp) / filename) as im:
                if im.size != size:
                    raise ValueError("Unexpected figure panel")
                data = np.asarray(im.convert("RGB"))
            for m in months:
                land[str(m)].extend(trace(data, axes, m))
    return {
        "study": "iris",
        "conditions": CONDITIONS,
        "figure_sha256": FILES["course.pdf"],
        "landmarks_months_low_central_high": land,
        "risk": [v[1] for v in land["34.5"]],
    }


def numbers(text):
    return [
        float(s)
        for s in re.findall(r"-?\d+(?:\.\d+)?", text.replace("−", "-").replace(" ", ""))
    ]


def risk_score(path):
    table = ElementTree.parse(path).find(".//table-wrap[@id='T3']/table")
    headers = " ".join("".join(table.find("thead").itertext()).split())
    if len(re.findall(r"680|1214|667|1227", headers)) != 4 or headers.index(
        "Pioglitazone"
    ) >= headers.index("Placebo"):
        raise ValueError("Unexpected subgroup header")
    results = {"low": {}, "high": {}}
    for row in table.findall("tbody/tr"):
        cells = ["".join(c.itertext()).strip() for c in row]
        if len(cells) == 1:
            endpoint = cells[0]
        elif endpoint in (
            "Fracture",
            "Serious fracture",
            "Stroke or MI",
            "Heart Failure",
            "Death",
        ):
            group = {"1": "low", "2": "high"}[cells[0][0]]
            if len(cells) != 11:
                raise ValueError("Unexpected number of outcome cells")
            results[group][endpoint] = {
                "drug_events": int(cells[1]),
                "drug_percent": numbers(cells[2])[0],
                "placebo_events": int(cells[3]),
                "placebo_percent": numbers(cells[4])[0],
                "difference_points": numbers(cells[5])[0],
                "difference_ci95_points": numbers(cells[6]),
            }
    if any(len(group) != 5 for group in results.values()):
        raise ValueError("Missing benefit or harm outcome")
    return {"jats_sha256": FILES["risk.xml"], "strata": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, expected in FILES.items():
        if hashlib.sha256((args.input_dir / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Source hash differs for {name}")
    for name, func, infile in [
        ("proactive", proactive, "label.pdf"),
        ("iris", iris, "course.pdf"),
        ("risk_score", risk_score, "risk.xml"),
    ]:
        record(
            ROOT / "sources" / f"{name}.json", func(args.input_dir / infile), args.write
        )
