"""Compare frozen scan priorities at equal capacity in the independent cohort."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score
from source import HERE, table


def select(score, k):
    """Fractional places at the boundary give tied scores equal priority."""
    score = np.asarray(score)
    boundary = np.partition(score, -k)[-k]
    above, tied = score > boundary, score == boundary
    return above.astype(float) + tied * (k - above.sum()) / tied.sum()


def endpoints(pred):
    swiss = pd.read_csv(HERE / "swiss_outcomes.csv")
    full = pd.read_csv(HERE / "roc_order.csv")
    full["record"] = 2 * (105 - full.descending_ctx_position) - 1
    # A monochrome stretch of the ROC could contain multiple identical CTX values.
    # For sensitivity collapse every such consecutive stretch to one midrank.
    group = full.spine_loss.ne(full.spine_loss.shift()).cumsum()
    full["tied_record"] = full.groupby(group).record.transform("mean").astype(int)
    for cohort in ["visible", "circles"]:
        scores = pred[pred.cohort == cohort].merge(swiss, validate="many_to_one")
        for cut in [0.15, 0.2, 0.25]:
            yield (
                cohort,
                cut,
                scores.assign(loss=(scores.spine_tscore_change <= -cut).astype(int)),
            )
    grid = pred[pred.cohort == "roc_grid"]
    for key, cohort in [("record", "full"), ("tied_record", "homogeneous_runs_tied")]:
        ranked = full[[key, "spine_loss", "descending_ctx_position"]].rename(
            columns={key: "record", "spine_loss": "loss"}
        )
        yield (
            cohort,
            0.2,
            ranked.merge(grid, on="record").sort_values("descending_ctx_position"),
        )


def evaluate(write):
    pred = pd.read_csv(HERE / "forecasts.csv", dtype={"seed": str})
    rows, intervals = [], []
    for cohort, cut, data in endpoints(pred):
        for (method, seed, step), g in data.groupby(["method", "seed", "updates"]):
            if cohort.startswith("homogeneous") or cohort == "full":
                g = g.sort_values("descending_ctx_position")
            else:
                g = g.sort_values("record")
            score, loss = g.score.to_numpy(), g.loss.to_numpy()
            n = len(loss)
            auc = roc_auc_score(loss, score)
            for fraction in [0.25, 0.5]:
                k = int(n * fraction)
                cap = select(score, k) @ loss
                rows.append(
                    (
                        cohort,
                        cut,
                        method,
                        seed,
                        step,
                        n,
                        fraction,
                        k,
                        int(loss.sum()),
                        cap,
                        loss.sum() - cap,
                        cap / k,
                        cap / loss.sum(),
                        auc,
                    )
                )
            if seed != "ensemble" or step != 3000 or method != "primary" or cut != 0.2:
                continue
            order = g["rank"].to_numpy()
            rng = np.random.default_rng(1853)
            k = n // 4
            delta = []
            for _ in range(5000):
                idx = rng.integers(n, size=n)
                delta.append(
                    (select(score[idx], k) - select(order[idx], k)) @ loss[idx]
                )
            intervals.append(
                (
                    cohort,
                    k,
                    (select(score, k) - select(order, k)) @ loss,
                    *np.quantile(delta, [0.025, 0.975]),
                )
            )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "cohort",
                "loss_cutoff",
                "method",
                "seed",
                "updates",
                "n",
                "capacity",
                "slots",
                "losses",
                "captured",
                "missed",
                "precision",
                "sensitivity",
                "auc",
            ],
        ),
        "scores.csv",
        write,
    )
    table(
        pd.DataFrame(
            intervals,
            columns=["cohort", "slots", "incremental_captured", "lower", "upper"],
        ),
        "intervals.csv",
        write,
    )
    # Repeat visible-point ranking after independent one-pixel uncertainties in each
    # direction. Use the already frozen lookup for every possible CTX rank.
    pixels = pd.read_csv(HERE / "swiss_pixels.csv").sort_values(["x", "y"])
    grid = (
        pred.query(
            "cohort=='visible_grid' and method=='primary' and updates==3000 and seed=='ensemble'"
        )
        .set_index("record")
        .score
    )
    rng = np.random.default_rng(701)
    trials = []
    n = len(pixels)
    for _ in range(2000):
        idx = 2 * rankdata(pixels.x.to_numpy() + rng.uniform(-1, 1, n)).astype(int) - 1
        y = (173.3 - pixels.y.to_numpy() - rng.uniform(-1, 1, n)) * 2 / 255 <= -0.2
        trials.append(
            [y.sum(), select(grid.loc[idx], n // 4) @ y, select(idx, n // 4) @ y]
        )
    table(
        pd.DataFrame(
            np.quantile(trials, [0, 0.025, 0.5, 0.975, 1], axis=0),
            columns=["losses", "model_captured", "highest_ctx_captured"],
        ).assign(quantile=[0, 0.025, 0.5, 0.975, 1]),
        "coordinate_sensitivity.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    evaluate(p.parse_args().write)
