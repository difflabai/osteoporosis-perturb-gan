"""Lock absolute and placebo-anchored fracture predictions from CANVAS alone."""

import argparse

import numpy as np

from source import ARMS, ROOT, read, save


def forecast():
    data = read("development.csv")
    risk = np.array([[float(r["risk"]) for r in data if r["arm"] == a] for a in ARMS])
    h = -np.log1p(-risk)
    clock = np.arange(1, 6)
    methods = {
        ("pointwise", 0, "base", 0): h[:, :5],
        ("constant", 0, "base", 0): h[:, [-1]] * clock / 8,
        ("no_excess", 0, "base", 0): np.tile(h[[0], :5], (3, 1)),
    }
    for variant in ("primary", "challenger"):
        for step in (750, 1500, 3000):
            for repeat in (0, 1):
                curves = []
                for seed in (22, 251):
                    with np.load(ROOT / "weights" / f"{variant}-{seed}.npz") as f:
                        hazards = (
                            f[f"increment_{step}_{repeat}"][:, None] * clock / 1000
                        )
                    curves.append(hazards)
                    methods[(variant, step, str(seed), repeat)] = hazards
                methods[(variant, step, "mean", repeat)] = np.mean(curves, axis=0)
    out = []
    for (method, step, seed, repeat), hazards in methods.items():
        strategies = {
            "100mg": hazards[1],
            "300mg": hazards[2],
            "mixed": hazards[1:].mean(axis=0),
        }
        for strategy, active in strategies.items():
            for i, t in enumerate(clock):
                p, a = hazards[0, i], active[i]
                out.append(
                    {
                        "method": method,
                        "updates": step,
                        "seed": seed,
                        "repeat": repeat,
                        "strategy": strategy,
                        "year": t / 2,
                        "placebo": -np.expm1(-p),
                        "active": -np.expm1(-a),
                        "active_over_placebo_hazard": a / p,
                    }
                )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save("locked_forecasts.csv", forecast(), p.parse_args().write)
