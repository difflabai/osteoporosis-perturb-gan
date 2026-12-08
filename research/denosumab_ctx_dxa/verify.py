"""Independently check ROC increments and scan-slot yield from the archived draws."""

import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import label
from source import HERE


def verify(cache):
    # Each non-loss advances one column. Its height gives the number of loss
    # cases preceding it, without tracing the connected ROC from its origin.
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "pdfimages",
                "-f",
                "9",
                "-l",
                "9",
                "-j",
                str(cache / "swiss.pdf"),
                str(Path(tmp) / "chart"),
            ],
            check=True,
        )
        im = np.asarray(Image.open(Path(tmp) / "chart-000.jpg").convert("L"))
    # Keep the connected staircase, excluding the printed AUC label inside the axes.
    components, _ = label(im < 100, structure=np.ones((3, 3)))
    staircase = components == components[672, 154]
    assert staircase[42, 967] and components[672, 154] != 0
    order = pd.read_csv(HERE / "roc_order.csv")
    ys = [round(672 - v * (672 - 42.5) / 52) for v in range(53)]
    for j, expected in enumerate(order.loc[order.spine_loss == 0, "cumulative_losses"]):
        xs = [
            round(152 + (j + t) * (969 - 152) / 52) for t in np.linspace(0.18, 0.82, 9)
        ]
        possible = [
            v
            for v, y in enumerate(ys)
            if staircase[y - 1 : y + 2, xs].any(axis=0).all()
        ]
        assert possible == [expected], (j, expected, possible)
    # Independently estimate final probabilities and changes from each seed.
    # Use partition and an original-index tie break at the distance boundary.
    frozen = pd.read_csv(HERE / "forecasts.csv", dtype={"seed": str})
    midpoint = (104.5 - order.descending_ctx_position.to_numpy()) / 104
    predictions = []
    for seed in [22, 251]:
        estimate = []
        with (
            np.load(HERE / "weights" / f"primary-{seed}.npz") as a,
            np.load(HERE / "weights" / f"challenger-{seed}.npz") as b,
        ):
            assert set(a.files) == set(b.files) and all(
                np.array_equal(a[k], b[k]) for k in a.files
            )
            raw = a["draws_3000"].astype(float) * a["sd"] + a["mean"]
            for q in midpoint:
                dist = abs(raw[:, 0] - q)
                pivot = np.partition(dist, 1023)[1023]
                idx = np.r_[
                    np.flatnonzero(dist < pivot),
                    np.flatnonzero(dist == pivot)[: 1024 - (dist < pivot).sum()],
                ]
                estimate.append(-raw[idx, 1].mean())
        stored = frozen.query(
            "cohort=='roc_grid' and method=='primary' and updates==3000 and seed==@seed_str",
            local_dict={"seed_str": str(seed)},
        ).set_index("record")
        np.testing.assert_allclose(
            estimate,
            stored.loc[(midpoint * 208).round().astype(int), "score"],
            atol=1e-8,
            rtol=0,
        )
        predictions.append(estimate)
    y = order.spine_loss.to_numpy()
    forecast = np.mean(predictions, axis=0)
    # The 26 highest ranks fall in the one tied block. Average over every
    # member that may receive a place. Rounding here removes sum-order noise.
    top = np.isclose(forecast, forecast.max(), atol=1e-10, rtol=0)
    assert top.sum() == 39 and y[top].sum() == 26 and y[:26].sum() == 18
    assert (np.cumsum(y) >= 47).argmax() + 1 == 80
    print(
        "Verified 52 horizontal crossings, both seeds, 104 rank forecasts, and scan counts."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    verify(p.parse_args().cache)
