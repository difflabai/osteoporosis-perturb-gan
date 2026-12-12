"""Read Price et al. 2025, Fig. 1A,C,E, doi:10.1530/JME-24-0143, CC BY 4.0."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.ndimage import find_objects, label

from imaging import images, reduction
from probes import HERE, save

PANELS = [
    ("1A", 5, (244, 613), 62, 81, "HEK293", 72, 4),
    ("1C", 3, (244, 606), 62, 82, "osteoclast", 4, 3),
    ("1E", 0, (242, 642), 57, 76, "osteoclast", 72, 3),
]
COLUMNS = {"vehicle": 0, "4-CMTB": 1, "TUG-891": 2, "zaprinast": 4, "DL-175": 5}
# Native pixels in the 72 h osteoclast assay. These are separate from the
# erosion measurements. Never estimate erosion per surviving cell from them.
POSITIONS = {
    "vehicle": [(46, 118), (58, 118), (69, 118)],
    "4-CMTB": [(128, 143), (133, 121), (140, 131)],
    "TUG-891": [(204, 203), (209, 146), (215, 198)],
    "zaprinast": [(349, 151), (361, 164), (372, 156)],
    "DL-175": [(436, 90), (436, 107), (436, 140)],
}


def extract(a, center, step, cutoff):
    ticks = (a[:, :7].max(2) < 125).sum(1) >= 4
    t = np.array([(s.stop + s.start - 1) / 2 for (s,) in find_objects(label(ticks)[0])])
    assert len(t) == 5 and np.ptp(np.diff(t)) < 3
    z = np.flatnonzero((a.max(2) < 100).sum(1) > a.shape[1] * 0.8).mean()
    assert abs(z - t[-1]) <= 1
    r, g, b = a.transpose(2, 0, 1)
    blue = (b - r > cutoff) & (b > 150) & (g > 85)
    out = []
    for col in COLUMNS.values():
        x = center + col * step
        y = np.where(blue[:, x - 30 : x + 31])[0]
        if len(y) < 45 or np.ptp(y) > 7:
            raise ValueError("Unreadable blue line")
        out.append(y.mean())
    assert abs(out[0] - t[2]) < 1.5
    return np.array([z, t[0], *out])


def run(pdf, write=False):
    panels = images(pdf, 5, [0, 3, 5])
    data = []
    dots = []
    for p, i, shape, c, step, cell, h, n in PANELS:
        a = panels[i]
        assert a.shape == (*shape, 3)
        readings = extract(a, c, step, 80)
        for k in [55, 95]:
            np.testing.assert_allclose(extract(a, c, step, k), readings, atol=0.7)
        z, top, vehicle, *drugs = readings
        for name, y in zip(list(COLUMNS)[1:], drugs, strict=True):
            effect, lo, hi = reduction(z, vehicle, y)
            data.append(
                {
                    "panel": p,
                    "image": i,
                    "cell": cell,
                    "hours": h,
                    "visible_per_group": n,
                    "name": name,
                    "zero_y": z,
                    "top_y": top,
                    "vehicle_y": vehicle,
                    "agonist_y": y,
                    "relative_pct": 100 - effect,
                    "low": 100 - hi,
                    "high": 100 - lo,
                }
            )
        if p == "1E":
            for name, anchors in POSITIONS.items():
                for x, y in anchors:
                    assert (a[y - 6 : y + 7, x - 6 : x + 7].max(2) < 130).sum() > 8
                    dots.append(
                        {
                            "panel": p,
                            "name": name,
                            "x": x,
                            "y": y,
                            "relative_pct": 100 * (z - y) / (z - vehicle),
                        }
                    )
                assert (
                    abs(
                        np.mean(np.array(anchors)[:, 1])
                        - readings[2 + list(COLUMNS).index(name)]
                    )
                    < 1.5
                )
    df = pd.DataFrame(data)
    save(HERE, "viability.csv", df, write)
    save(HERE, "viability_points.csv", pd.DataFrame(dots), write)
    print(
        df[["panel", "name", "relative_pct", "low", "high"]]
        .round(1)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.pdf, args.write)
