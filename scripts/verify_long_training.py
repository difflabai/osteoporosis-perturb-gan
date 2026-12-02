"""Verify network update counts, training replays, donor splits and reported predictions."""
import json

import numpy as np
import pandas as pd
import torch
from scipy.special import expit
from torch import nn

from cohorts import RESULTS, SEEDS, bmd_cohort, osteoclast
from long_generators import FAMILIES, GROUPS, OUT, STEPS, checkpoint_dir, load_run
from score_long import profiles
from train import day_inputs


def check_generators():
    cfg = json.loads((OUT / "transform.json").read_text())
    data = profiles(cfg)
    scores = pd.read_csv(OUT / "energy_by_person.csv")
    assert len(scores) == 2 * 3 * (7*(64+16) + 26)
    for family in FAMILIES:
        for group in GROUPS:
            split = cfg["groups"][group]
            assert len(split["train"]) == 32 and len(split["dev"]) == 8
            assert set(split["train"]).isdisjoint(split["dev"])
            old = torch.load(RESULTS / "generators" / f"{group}_11.pt", weights_only=False)
            assert split["train"] == old["train_ids"] and split["dev"] == old["test_ids"]
            assert old["panel"] == cfg["panel"]
            np.testing.assert_allclose(cfg["center"], old["center"])
            np.testing.assert_allclose(cfg["sd"], old["sd"])
            for seed in (11, 29):
                assert {int(p.stem) for p in checkpoint_dir(family, group, seed).glob("*.pt")} == set(STEPS)
                final = scores.query("family == @family and group == @group and seed == @seed and step == 40000")
                for cohort in ("train", "dev", "external"):
                    assert set(final[final.cohort.eq(cohort)]["sample"]) == set(data[cohort, group].index)
        # Test that a saved fit can continue training, including its training data and latent RNGs.
        run = load_run(family, "high", 11, 300)
        train = torch.tensor(data["train", "high"].to_numpy(), dtype=torch.float32)
        for _ in range(700):
            run.update(train)
        expected = load_run(family, "high", 11, 1000).sample()
        np.testing.assert_allclose(run.sample(), expected, rtol=1e-5, atol=1e-6)
        print(f"Verified {family} donor split, checkpoints and 700-update training replay.")


def check_supervised():
    expr, meta = osteoclast()
    for donor in range(1, 9):
        directory = OUT / "maturation" / f"donor_{donor}"
        rows = pd.read_csv(directory / "scores.csv")
        test = meta[meta.donor.eq(donor)]
        for arch in ["linear", "tanh"]:
            for seed in SEEDS:
                fit = torch.load(directory / f"{arch}_{seed}.pt", weights_only=True)
                assert fit["optimizer_steps"] == 20000
                assert set(fit["training_ids"]) == set(meta.index) - set(test.index)
                model = (nn.Sequential(nn.Linear(4, 12), nn.Tanh(), nn.Linear(12, 512)) if arch == "tanh"
                         else nn.Linear(4, 512))
                model.load_state_dict(fit["state"])
                pred = (model(day_inputs(test.day)) + fit["center"]).detach().numpy()
                mse = ((expr.loc[test.index, fit["genes"]].to_numpy()-pred)**2).mean(1)
                actual = rows.query("family == @arch and seed == @seed and step == 20000").set_index("sample")
                np.testing.assert_allclose(mse, actual.loc[test.index, "dev_mse"], atol=1e-7)
    folder = OUT / "bmd_classification"
    df = pd.read_csv(folder / "predictions.csv")
    previous = pd.read_csv(RESULTS / "bmd_predictions.csv", index_col="sample")
    shallow = df.query("family == 'tanh8'").groupby("sample").probability.mean()
    np.testing.assert_allclose(previous.mlp_ensemble, shallow.loc[previous.index], atol=1e-10)
    ext, _ = bmd_cohort("GSE7158")
    probes = np.load(RESULTS / "models/bmd_rank_universe.npz")["probes"]
    x = ext.loc[probes].rank(pct=True).T
    for family, depth in [("tanh8", 1), ("tanh16x8", 2)]:
        for seed in SEEDS:
            fit = np.load(folder / f"{family}_{seed}.npz")
            h = (x[fit["features"]].to_numpy()-fit["mean"])/fit["sd"]
            for layer in range(depth):
                h = np.tanh(h @ fit[f"w{layer}"] + fit[f"b{layer}"])
            p = expit(h @ fit[f"w{depth}"] + fit[f"b{depth}"]).ravel()
            actual = df.query("family == @family and seed == @seed and cohort == 'external'").set_index("sample")
            np.testing.assert_allclose(actual.loc[x.index, "probability"], p, atol=1e-10)
    print("Verified 48 maturation fits and both BMD classifiers against their archived predictions.")


if __name__ == "__main__":
    torch.set_num_threads(1)
    check_generators()
    check_supervised()
