"""Read the separate mortality panel and measure restricted mean survival through 24 months."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from read_figure import trace
from score import integrate

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--read", type=Path, help="Original Figure 2 PNG (optional)")
    args = parser.parse_args()
    design = json.loads((ROOT / "design.json").read_text())
    if args.read:
        if hashlib.sha256(args.read.read_bytes()).hexdigest() != design["image_sha256"]:
            raise ValueError("Expected the same Figure 2 as the primary analysis")
        r, g, b = np.asarray(Image.open(args.read).convert("RGB"), dtype=int).transpose(
            2, 0, 1
        )
        mortality_design = dict(
            design, x_axis=[477.5, 903.5, 36], y_axis=[1022.5, 1273, 0.18]
        )
        t = np.linspace(0, 24, 65)
        frame = pd.DataFrame({"time": t})
        for name, mask in [
            ("active", (r > g + 40) & (g > b + 30)),
            ("control", (b > r + 50) & (b > g + 22)),
        ]:
            frame[name] = trace(mask, t, mortality_design, "early")
        frame.to_csv(ROOT / "mortality_curve.csv", index=False, float_format="%.9f")
    curve = pd.read_csv(ROOT / "mortality_curve.csv")
    rows = []
    for end in (12, 24):
        within = curve[curve.time <= end]
        estimates = [
            integrate(within.time, within[arm].to_numpy(), False)[0]
            * design["days_per_unit"]
            for arm in ("active", "control")
        ]
        rows.append((end, *estimates, estimates[0] - estimates[1]))
    pd.DataFrame(
        rows,
        columns=[
            "months",
            "active_days_alive",
            "control_days_alive",
            "difference_days_alive",
        ],
    ).to_csv(ROOT / "mortality.csv", index=False, float_format="%.9f")


if __name__ == "__main__":
    main()
