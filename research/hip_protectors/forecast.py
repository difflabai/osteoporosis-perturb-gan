"""Generate out-of-home and Hamburg forecasts using only held-out resident-use measurements."""

import argparse
import hashlib

import numpy as np
import pandas as pd

from source import HERE, csv_file

CUTS = (0.4, 0.5, 0.6)
STEPS = (750, 1500, 3000)


def train_rows(homes, fold):
    return homes if fold == "all" else homes[(homes.home - 1) % 4 != int(fold)]


def forecasts():
    homes = pd.read_csv(HERE / "homes.csv")
    rows = []
    for fold in ("0", "1", "2", "3", "all"):
        train = train_rows(homes, fold)
        if fold == "all":
            # Meyer et al. Table 4. Pooled faller proportions and unweighted cluster averages.
            targets = {
                "hamburg_offer": 158 / 237,
                "hamburg_control": 40 / 274,
                "hamburg_offer_cluster_mean": 0.68,
                "hamburg_control_cluster_mean": 0.15,
            }
        else:
            held = homes[~homes.home.isin(train.home)]
            targets = dict(zip(held.home.astype(str), held.ever_worn))
        raw = train[["ever_worn", "fall_coverage"]].to_numpy()
        x, y = raw.T
        b, a = np.polyfit(x, y, 1)
        residual = y - (a + b * x)

        def save(
            target,
            z,
            method,
            pred,
            probabilities=None,
            variant="",
            seed="",
            step=0,
            mass=0,
        ):
            row = dict(
                fold=fold,
                target=target,
                ever_worn=z,
                method=method,
                variant=variant,
                seed=seed,
                step=step,
                mass=mass,
                estimate=pred,
            )
            for k, cut in enumerate(CUTS):
                row[f"p_below_{int(100 * cut)}"] = (
                    np.nan if probabilities is None else probabilities[k]
                )
            rows.append(row)

        for target, z in targets.items():
            save(target, z, "proxy", z)
            save(target, z, "mean", y.mean(), [(y < c).mean() for c in CUTS])
            distance = abs(x - z)
            edge = np.partition(distance, 2)[2]
            tied = np.isclose(distance, edge, rtol=0, atol=1e-12)
            nearer = (distance < edge) & ~tied
            weights = (nearer + (3 - nearer.sum()) * tied / tied.sum()) / 3
            save(
                target,
                z,
                "three_nearest",
                weights @ y,
                [weights @ (y < c) for c in CUTS],
            )
            point = a + b * z
            save(
                target,
                z,
                "linear",
                np.clip(point, 0, 1),
                [(np.clip(point + residual, 0, 1) < c).mean() for c in CUTS],
            )
        for variant in ("primary", "challenger"):
            draws = {}
            for seed in (22, 251):
                with np.load(
                    HERE / "weights" / f"{fold}-{variant}-{seed}.npz"
                ) as archive:
                    np.testing.assert_array_equal(archive["train_ids"], train.home)
                    assert (
                        archive["input_sha256"].item()
                        == hashlib.sha256(
                            train.to_csv(index=False).encode()
                        ).hexdigest()
                    )
                    np.testing.assert_allclose(archive["mean"], raw.mean(axis=0))
                    np.testing.assert_allclose(archive["sd"], raw.std(axis=0))
                    for step in STEPS:
                        draws[seed, step] = (
                            archive[f"draws_{step}"].astype(float) * archive["sd"]
                            + archive["mean"]
                        )
            for step in STEPS:
                masses = (
                    (0.05, 0.01, 0.20)
                    if variant == "primary" and step == 3000
                    else (0.05,)
                )
                for target, z in targets.items():
                    for mass in masses:
                        pool = []
                        for seed in (22, 251):
                            pair = draws[seed, step]
                            idx = np.argsort(abs(pair[:, 0] - z), kind="stable")[
                                : round(len(pair) * mass)
                            ]
                            sample = np.clip(pair[idx, 1], 0, 1)
                            pool.append(sample)
                            save(
                                target,
                                z,
                                "particlegan",
                                sample.mean(),
                                [(sample < c).mean() for c in CUTS],
                                variant,
                                str(seed),
                                step,
                                mass,
                            )
                        sample = np.concatenate(pool)
                        save(
                            target,
                            z,
                            "particlegan",
                            sample.mean(),
                            [(sample < c).mean() for c in CUTS],
                            variant,
                            "both",
                            step,
                            mass,
                        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    csv_file(forecasts(), "forecasts.csv", p.parse_args().write)
