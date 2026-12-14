"""Reconstruct the maturation direction using the 24 saved donor-held-out nets."""

from pathlib import Path

import pandas as pd
import torch
from torch import nn

RESULTS = Path(__file__).resolve().parents[2] / "results"


@torch.inference_mode()
def references():
    archived = pd.read_csv(
        RESULTS / "inference_drug_panel/signatures.csv", index_col="gene"
    )
    folds = []
    for donor in range(1, 9):
        fits = []
        for seed in (11, 29, 47):
            path = (
                RESULTS
                / "long_training/maturation"
                / f"donor_{donor}"
                / f"tanh_{seed}.pt"
            )
            state = torch.load(path, map_location="cpu", weights_only=True)
            assert state["optimizer_steps"] == 20000
            net = nn.Sequential(nn.Linear(4, 12), nn.Tanh(), nn.Linear(12, 512))
            net.load_state_dict(state["state"])
            early, late = net.eval()(torch.eye(4)[[0, 3]])  # day 0 and day 9
            fits.append(pd.Series((late - early).numpy(), index=state["genes"]))
        folds.append(pd.concat(fits, axis=1).mean(axis=1))
    matrix = pd.concat(folds, axis=1)
    stable = matrix.loc[matrix.count(axis=1) >= 6].mean(axis=1)
    network = stable.loc[stable.index.intersection(archived.index)]
    pd.testing.assert_series_equal(
        network.sort_index(),
        archived.network.dropna().sort_index(),
        check_dtype=False,
        check_names=False,
        atol=1e-6,
    )
    return {
        "paired": archived.paired,
        "independent": archived.independent,
        "network": network,
    }, {}
