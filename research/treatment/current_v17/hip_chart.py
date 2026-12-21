"""Display the error change for each drug, calculated from the saved forecasts."""

import csv
import gzip
from collections import defaultdict
from math import isclose
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

P = Path(__file__).parent / "hip_forecast"
OTHER = "hip_joint_generated"
BASE = "hip_change"


def render():
    points = defaultdict(dict)
    with gzip.open(P / "treatments.csv.gz", "rt", encoding="utf-8") as r:
        for x in csv.DictReader(r):
            if x["endpoint"] == "vertebral" and x["model"] in (BASE, OTHER):
                u = points[x["drug"]]
                if x["model"] in u:
                    raise ValueError("Duplicate error")
                u[x["model"]] = float(x["error"])
    if len(points) != 9 or any(set(u) != {BASE, OTHER} for u in points.values()):
        raise ValueError("Missing drug")
    rows = sorted(
        [(u[OTHER] - u[BASE], d, u[BASE], u[OTHER]) for d, u in points.items()],
        reverse=True,
    )
    avg = sum(v for x, d, v, w in rows) / 9
    current = sum(w for x, d, v, w in rows) / 9
    if sum(x > 0 for x, *_ in rows) != 8 or not isclose(
        current / avg, 1.1, abs_tol=0.0001
    ):
        raise ValueError("Update the model comparison")
    title = "Adding the cell model raised error for 8 of 9 drugs"
    c = Canvas(
        618,
        title,
        "Spine fracture forecasts. A shorter bar means a smaller increase in error. Only alendronate improved, by less than 0.001. The two largest increases in error were for risedronate and lasofoxifene.",
    )
    c.text(20, 35, "Did the cell model improve the forecast?", 25, 700)
    c.text(20, 66, "Spine fractures on scans", 21, 700, TEAL)
    c.text(
        20, 99, "We tested each drug after training on the other eight.", 19, 400, GRAY
    )
    c.text(20, 128, "Change in error from adding the model", 20, 700)
    c.text(20, 155, "Drug", 19, 700, GRAY)
    c.text(247, 155, "More error →", 18, 700, OCHRE)
    c.rule(168)
    for i, (x, d, v, w) in enumerate(rows):
        y = 196 + i * 37
        label = d.replace("ic acid", "ate").capitalize()
        color = OCHRE if x > 0 else TEAL
        c.text(20, y, label, 20, 400, INK)
        width = abs(x) * 4230
        if width > 200:
            raise ValueError("Update scale")
        pos = 231 if x > 0 else 231 - width
        c.parts.append(
            f'<rect x="{pos:.2f}" y="{y - 15}" width="{width:.2f}" height="16" rx="2" fill="{color}"/>'
        )
        change = ("+" if x > 0 else "−") + f"{abs(x):.4f}"
        c.text(445, y, change, 19, 700, color)
    c.parts.append('<path d="M230 169V507" stroke="#415a6c" stroke-width="1.5"/>')
    c.rule(516)
    c.text(20, 546, "Average error rose 10% with the model", 23, 700, OCHRE)
    c.text(
        20,
        576,
        f"Density alone {avg:.3f}   ·   With the model {current:.3f}",
        20,
        700,
        INK,
    )
    c.text(20, 604, "Mean absolute difference in log odds ratios.", 19, 400, GRAY)
    return c.finish()
