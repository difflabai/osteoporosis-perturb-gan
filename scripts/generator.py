"""Train and sample low- and high-BMD monocyte profile generators."""
import argparse
import json

import numpy as np
import pandas as pd
import torch
from particlegan import get_recipe
from particlegan.training import GANTrainer
from scipy.spatial.distance import cdist
from sklearn.model_selection import train_test_split
from torch import nn

from cohorts import RESULTS, bmd_cohort

STEPS = 300
OUT = RESULTS / "generators"


def build(seed, steps=STEPS):
    torch.manual_seed(seed)
    recipe = get_recipe("gan", trainer="empf", total_steps=steps, z_dim=4,
                        num_particles=32, batch_size=16)
    generator = nn.Sequential(nn.Linear(4, 32), nn.Tanh(), nn.Linear(32, 32))
    critic = nn.Sequential(nn.Linear(32, 32), nn.Tanh(), nn.Linear(32, 1), nn.Flatten(0))
    return GANTrainer(recipe, generator, critic, seed=seed)


def energy(y, distribution):
    return cdist(y, distribution).mean(1) - 0.5 * cdist(distribution, distribution).mean()


def train():
    OUT.mkdir(exist_ok=True, parents=True)
    probes, meta = bmd_cohort("GSE56815")
    rank = probes.loc[~probes.index.str.startswith("AFFX-")].rank(axis=0, pct=True).T
    a, b = train_test_split(meta.index, test_size=16, random_state=419,
                            stratify=meta.low.astype(str) + meta.state)
    panel = rank.loc[a].var().nlargest(32).index
    x = rank[panel]
    center, sd = x.loc[a].mean(), x.loc[a].std()
    z = (x - center) / sd
    results = []
    for label, group in [(0, "high"), (1, "low")]:
        train_ids = a[meta.loc[a, "low"] == label]
        test_ids = b[meta.loc[b, "low"] == label]
        real = torch.from_numpy(z.loc[train_ids].to_numpy(np.float32))
        for seed in (11, 29):
            trainer = build(seed)
            rng = torch.Generator().manual_seed(seed + 3)
            def batch():
                return real[torch.randint(len(real), (16,), generator=rng)]
            for _ in range(STEPS):
                trainer.step(batch(), generator_real=batch)
            pred = trainer.sample(512, generator=torch.Generator().manual_seed(3000)).detach().numpy()
            truth = z.loc[test_ids].to_numpy()
            scores = energy(truth, pred)
            ref = energy(truth, real.numpy())
            if not np.isfinite(scores).all():
                raise ValueError("Non-finite generated profile")
            for ident, f, e in zip(test_ids, scores, ref):
                results.append(dict(sample=ident, bmd=group, seed=seed, generator=f, empirical=e))
            torch.save(dict(trainer=trainer.state_dict(), center=center.tolist(), sd=sd.tolist(),
                            panel=panel.tolist(), train_ids=train_ids.tolist(), test_ids=test_ids.tolist()),
                       OUT / f"{group}_{seed}.pt")
    df = pd.DataFrame(results)
    df.to_csv(OUT / "held_out.csv", index=False)
    summary = df.groupby(["bmd", "seed"])[["generator", "empirical"]].mean()
    (OUT / "summary.json").write_text(json.dumps(summary.reset_index().to_dict("records"), indent=2) + "\n")
    print(summary)


def sample(group, seed, n, sample_seed):
    fit = torch.load(OUT / f"{group}_{seed}.pt", weights_only=False, map_location="cpu")
    trainer = build(seed)
    trainer.load_state_dict(fit["trainer"])
    rank = trainer.sample(n, generator=torch.Generator().manual_seed(sample_seed)).detach().numpy()
    rank = rank * np.array(fit["sd"]) + np.array(fit["center"])
    print(pd.DataFrame(rank, columns=fit["panel"]).to_csv(index=False), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["train", "sample"])
    parser.add_argument("--bmd", choices=["high", "low"], default="low")
    parser.add_argument("--seed", type=int, choices=[11, 29], default=11)
    parser.add_argument("--n", type=int, default=4)
    parser.add_argument("--sample-seed", type=int, default=1981)
    args = parser.parse_args()
    if args.n <= 0:
        parser.error("--n must be positive")
    torch.set_num_threads(1)
    if args.action == "train":
        train()
    else:
        sample(args.bmd, args.seed, args.n, args.sample_seed)
