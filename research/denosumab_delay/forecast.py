"""Freeze source estimates for transfer to a clinic with a known baseline delay rate."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def save(name, obj, write):
    content = json.dumps(obj, indent=2, allow_nan=False) + "\n"
    path = ROOT / name
    if write:
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"Output differs at {name}")


def estimates():
    with (ROOT / "source.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    sources = {"empirical": [int(r["late"]) / int(r["intervals"]) for r in rows]}
    for variant in ("primary", "challenger"):
        for step in (750, 1500, 3000):
            ps = []
            for seed in (22, 251):
                with np.load(ROOT / "weights" / f"{variant}-{seed}.npz") as z:
                    ps.append(z[f"hard_{step}"])
                    if step == 3000:
                        np.testing.assert_array_equal(
                            ps[-1], (z["draws"] > 0).mean(axis=(1, 2))
                        )
            pair = np.mean(ps, axis=0)
            # Correct only degenerate Monte Carlo proportions using half a draw.
            n_draws = 2 * 4096
            pair = np.where(
                (pair == 0) | (pair == 1), (pair * n_draws + 0.5) / (n_draws + 1), pair
            )
            sources[f"{variant}_{step}"] = pair.tolist()
    out = {}
    for name, (pre, post) in sources.items():
        out[name] = {
            "pre": pre,
            "post": post,
            "risk_ratio": post / pre,
            "risk_difference": post - pre,
            "odds_ratio": (post / (1 - post)) / (pre / (1 - pre)),
        }
    return out


def transfer(source, baseline):
    odds = baseline / (1 - baseline) * source["odds_ratio"]
    return {
        "risk_ratio": float(np.clip(baseline * source["risk_ratio"], 0, 1)),
        "odds_ratio": odds / (1 + odds),
        "risk_difference": float(np.clip(baseline + source["risk_difference"], 0, 1)),
        "raw": source["post"],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    save("forecasts.json", estimates(), args.write)
